"""Monitor de canais (decidido pelo dono em 04/12/2026): replica em tempo real as ofertas de canais escolhidos.

Uma conta própria do Telegram (número só para isso, com verificação em duas etapas) fica "ouvindo" os canais de
`monitor_canais.json`. Post novo com link de Shopee/Mercado Livre/Amazon -> o mesmo conversor das encaminhadas
(`ofertas/encaminhar.py`, modo automático): troca o link pelo nosso, confere o preço e posta no canal; só manda SIM/NÃO
ao dono quando a loja mostra outro preço. Sem repetir produto, com filtro de desconto e limite por hora.

Roda como uma thread dentro do servidor.py (reinicia junto quando o código atualiza). Fica DESLIGADO enquanto faltar:
TG_API_ID/TG_API_HASH no ~/.suzuki.env, o login feito com `entrar_monitor.py`, a lista de canais e a biblioteca telethon.
Só lê os canais: não posta nada com essa conta, não baixa mídia e não guarda o texto dos posts.
"""
import asyncio
import os
import re
import threading
import time
from pathlib import Path

from ofertas import cupons, encaminhar, imagem_post
from ofertas.cupons import codigos_esgotados
from ofertas.links import links_de_loja

# Os canais costumam editar o post logo depois de publicar (preço, cupom). Esperar um pouco e reler evita copiar a versão errada
# (decidido pelo dono em 06/12/2026; se ainda houver edição depois da espera, fazer o esquema de editar o nosso post).
FEITOS: dict = {}   # (canal, id do post) já tratados
RECUPERAR_S = float(os.environ.get("MONITOR_RECUPERAR_S", "120"))
ESPERA_S = float(os.environ.get("MONITOR_ESPERA_S", "45"))

JANELA_ESGOTADO_S = float(os.environ.get("MONITOR_JANELA_ESGOTADO_S", "30"))   # avisos de cupom esgotado que chegam juntos viram UM post (dono, 06/12/2026)

SESSAO = Path(os.environ.get("MONITOR_SESSAO", str(Path.home() / ".suzuki-monitor")))   # o telethon acrescenta .session


def carregar_env(arq: Path = Path.home() / ".suzuki.env") -> None:
    """Para rodar no terminal: lê o ~/.suzuki.env (o serviço já recebe as variáveis do systemd)."""
    if not arq.exists():
        return
    for linha in arq.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*(?:export\s+)?([A-Z_][A-Z0-9_]*)\s*=\s*(.*)$", linha)
        if m:
            os.environ.setdefault(m.group(1), m.group(2).strip().strip('"').strip("'"))


def motivo_desligado() -> str | None:
    if not (os.environ.get("TG_API_ID") and os.environ.get("TG_API_HASH")):
        return "faltam TG_API_ID e TG_API_HASH no ~/.suzuki.env"
    if not SESSAO.with_suffix(".session").exists():
        return "falta o login da conta do monitor (rode entrar_monitor.py)"
    if not encaminhar._config_monitor()["canais"]:
        return "nenhum canal em monitor_canais.json"
    try:
        import telethon  # noqa: F401
    except ImportError:
        return "falta instalar o telethon (.venv/bin/pip install telethon)"
    return None


def mensagem_para_dict(msg) -> dict:
    """Mensagem do telethon -> o formato do Bot API que o conversor já entende (texto, links escondidos e botões)."""
    entidades = [{"type": "text_link", "url": e.url} for e in (getattr(msg, "entities", None) or [])
                 if isinstance(getattr(e, "url", None), str)]
    botoes = [{"url": b.url} for linha in (getattr(getattr(msg, "reply_markup", None), "rows", None) or [])
              for b in getattr(linha, "buttons", []) if isinstance(getattr(b, "url", None), str)]
    return {"text": getattr(msg, "message", None) or "", "entities": entidades,
            "reply_markup": {"inline_keyboard": [botoes]} if botoes else {}}


def no_horario(ts: float, horario=None) -> bool:
    """O post saiu dentro do horário do monitor (`horario` do monitor_canais.json, hora de Brasília)? De madrugada quase ninguém
    aproveita a oferta (dono, 15/12/2026: só das 07:00 às 23:30). Sem horário no config, vale o dia todo."""
    if not horario:
        return True
    from datetime import datetime, timedelta, timezone
    agora = datetime.fromtimestamp(ts, timezone(timedelta(hours=-3)))
    minuto = agora.hour * 60 + agora.minute
    ini, fim = (int(h) * 60 + int(m) for h, m in (x.split(":") for x in horario))
    return ini <= minuto < fim if ini <= fim else (minuto >= ini or minuto < fim)


def esgotado_fora_do_horario(texto: str) -> list[str]:
    """Aviso de cupom esgotado de madrugada: não posta, mas registra, para que de manhã a regra de 11/12 recuse as ofertas que
    ainda usam esse cupom."""
    codigos = codigos_esgotados(texto)
    for c in codigos:
        cupons.marcar_esgotado(c, mesmo_sem_post=True)
    return codigos


# sem API: a foto oficial vem da prévia do link no Telegram (a Amazon entrou em 22/12/2026, quando passou a recusar a consulta)
LOJAS_SEM_FOTO = ("magalu", "netshoes", "awin", "amazon")
FOTO_BOA = 500   # lado maior, em px; abaixo disso a foto fica borrada no canal (dono, 29/12/2026)


def lado_maior(arquivo: str) -> int:
    try:
        from PIL import Image
        with Image.open(arquivo) as img:
            return max(img.size)
    except Exception:
        return 0


async def foto_da_loja(cliente, url: str, nome: str) -> str | None:
    """Foto oficial do produto: a prévia que o próprio Telegram monta para o link (og:image da página da loja). A Magalu
    barra o nosso servidor com captcha (não contornamos); o Telegram abre o link como qualquer usuário."""
    from telethon.tl.functions.messages import GetWebPageRequest
    try:
        r = await cliente(GetWebPageRequest(url=url, hash=0))
        pagina = getattr(r, "webpage", r)
        foto = getattr(pagina, "photo", None)
        if not foto:
            return None
        return await cliente.download_media(foto, file=str(imagem_post.pasta() / f"loja_{nome}.jpg"))
    except Exception:
        return None


async def foto_oficial(cliente, m: dict, nome: str, log=print) -> str | None:
    """Lojas sem API (Magalu, Netshoes, Awin): foto oficial pela prévia do Telegram. O link do post costuma ser um
    encurtador (ofertou.ai...): abre até a loja e pede a prévia da página final; se não vier foto, tenta o link original."""
    loop = asyncio.get_running_loop()
    for u in links_de_loja(m):
        tipo, alvo = encaminhar.loja(u), u
        if tipo == "encurtador":
            try:
                tipo, alvo = await loop.run_in_executor(None, lambda: encaminhar.melhor_da_cadeia(encaminhar.cadeia(u)))
            except Exception:
                tipo = None
        if tipo not in LOJAS_SEM_FOTO:
            continue
        tentativas = [alvo, u]
        asin = tipo == "amazon" and re.search(r"/(?:dp|gp/product|gp/aw/d|d)/([A-Z0-9]{10})(?:[/?#]|$)", alvo)
        if asin:   # a página limpa do produto, sem os parâmetros do outro canal
            tentativas.insert(0, f"https://www.amazon.com.br/dp/{asin.group(1)}")
        if asin:   # a versão de celular da página às vezes rende uma prévia maior
            tentativas.append(f"https://www.amazon.com.br/gp/aw/d/{asin.group(1)}")
        melhor, lado = None, -1
        for i, tentativa in enumerate(dict.fromkeys(tentativas)):
            foto = await foto_da_loja(cliente, tentativa, f"{nome}_{i}" if i else nome)
            if not foto:
                continue
            tamanho = lado_maior(foto)
            if tamanho > lado:
                melhor, lado = foto, tamanho
            if tamanho >= FOTO_BOA or not tamanho:   # já veio boa (ou não deu para medir): não precisa tentar os outros
                break
        if melhor:
            if 0 < lado < FOTO_BOA:
                log(f"monitor: só achei foto pequena ({lado} px, {tipo})")
            return melhor
        log(f"monitor: sem foto oficial na prévia do link ({tipo})")
        return None
    return None


def _rodar(log) -> None:
    from telethon import TelegramClient, events

    async def principal():
        cliente = TelegramClient(str(SESSAO), int(os.environ["TG_API_ID"]), os.environ["TG_API_HASH"])
        await cliente.connect()
        if not await cliente.is_user_authorized():
            log("monitor: a conta não está logada; rode entrar_monitor.py no servidor")
            return False
        alvos = []
        for c in encaminhar._config_monitor()["canais"]:
            try:
                alvos.append(await cliente.get_input_entity(c))
            except Exception as e:   # canal errado ou a conta não é membro: segue com os outros
                log(f"monitor: não consegui abrir o canal {c} ({type(e).__name__})")
        if not alvos:
            log("monitor: nenhum canal válido; desligado")
            return False

        esgotados = []   # avisos de "cupom esgotado" esperando a janela

        async def nova(evento):
            chave = (evento.chat_id, evento.id)
            if chave in FEITOS:   # já tratado em tempo real ou pela recuperação
                return
            FEITOS[chave] = time.time()
            msg = evento.message
            m = mensagem_para_dict(msg)
            if not links_de_loja(m) and not codigos_esgotados(m["text"]):
                return
            if not no_horario(msg.date.timestamp(), encaminhar._config_monitor()["horario"]):
                mortos = esgotado_fora_do_horario(m["text"])
                log(f"monitor: {getattr(evento.chat, 'username', None) or evento.chat_id}: fora do horário"
                    + (f" (esgotado registrado sem postar: {', '.join(mortos)})" if mortos else ""))
                return
            if codigos_esgotados(m["text"]):
                if msg.photo:
                    try:
                        m["foto_local"] = await msg.download_media(
                            file=str(imagem_post.pasta() / f"{evento.chat_id}_{evento.id}.jpg"))
                    except Exception:
                        pass
                esgotados.append(m)
                if len(esgotados) > 1:   # o primeiro aviso da janela cuida de todos
                    return
                await asyncio.sleep(JANELA_ESGOTADO_S)
                lote = esgotados[:]
                esgotados.clear()
                try:
                    r = await asyncio.get_running_loop().run_in_executor(None, encaminhar.avisar_esgotados, lote, True)
                except Exception as e:
                    r = f"erro inesperado: {type(e).__name__}: {e}"
                log(f"monitor: {getattr(evento.chat, 'username', None) or evento.chat_id}: {r} ({len(lote)} aviso(s))")
                return
            if ESPERA_S > 0 and not encaminhar.post_de_cupom(m):   # post de cupom (saiu ou esgotou) não espera
                await asyncio.sleep(ESPERA_S)
                try:
                    nova_msg = await cliente.get_messages(evento.chat_id, ids=evento.id)
                except Exception:
                    nova_msg = msg
                if nova_msg is None:   # o canal apagou o post durante a espera
                    log(f"monitor: {getattr(evento.chat, 'username', None) or evento.chat_id}: post apagado antes de postar")
                    return
                msg = nova_msg
                m = mensagem_para_dict(msg)
                if not links_de_loja(m):
                    return
            m["foto_loja_local"] = await foto_oficial(cliente, m, f"{evento.chat_id}_{evento.id}", log)
            if msg.photo:   # imagem do post: o conversor decide se reaproveita (sem logo de outro canal)
                try:
                    m["foto_local"] = await msg.download_media(
                        file=str(imagem_post.pasta() / f"{evento.chat_id}_{evento.id}.jpg"))
                except Exception:
                    pass
            try:
                r = await asyncio.get_running_loop().run_in_executor(None, encaminhar.processar, m, True)
            except Exception as e:   # erro aqui sumia sem rastro no log (post de cupom das 00:00 de 06/12)
                r = f"erro inesperado: {type(e).__name__}: {e}"
            log(f"monitor: {getattr(evento.chat, 'username', None) or evento.chat_id}: {r}")

        async def recuperar():
            """Rede de segurança: o Telegram às vezes não entrega a atualização de um canal (post do brigadeiro, 07/12/2026, e o
            de cupom de 06/12: nem linha de log). A cada 2 min lê os últimos posts de cada canal e trata o que não chegou."""
            from types import SimpleNamespace
            from telethon import utils
            while True:
                await asyncio.sleep(RECUPERAR_S)
                try:
                    for velho in [k for k, ts in FEITOS.items() if time.time() - ts > 7200]:
                        FEITOS.pop(velho, None)
                    for alvo in alvos:
                        chat_id = utils.get_peer_id(alvo)
                        for msg in reversed(await cliente.get_messages(alvo, limit=8)):
                            if not msg or time.time() - msg.date.timestamp() > 1200 or (chat_id, msg.id) in FEITOS:
                                continue
                            if not links_de_loja(mensagem_para_dict(msg)) and not codigos_esgotados(msg.message or ""):
                                FEITOS[(chat_id, msg.id)] = time.time()
                                continue
                            log(f"monitor: {chat_id}: recuperei um post que não chegou em tempo real")
                            asyncio.create_task(nova(SimpleNamespace(message=msg, chat_id=chat_id, id=msg.id, chat=None)))
                except Exception as e:
                    log(f"monitor: recuperação falhou ({type(e).__name__})")

        cliente.add_event_handler(nova, events.NewMessage(chats=alvos))
        asyncio.create_task(recuperar())
        try:
            await cliente.catch_up()   # recebe o que saiu enquanto a conexão esteve fora
        except Exception as e:
            log(f"monitor: catch_up falhou ({type(e).__name__})")
        log(f"monitor: ouvindo {len(alvos)} canal(is)")
        await cliente.run_until_disconnected()
        return True

    while True:   # queda de rede: o telethon reconecta sozinho; se cair de vez, tenta de novo em 1 min
        try:
            if asyncio.run(principal()) is False:
                return
        except Exception as e:
            log(f"monitor: erro {type(e).__name__}: {e}; nova tentativa em 60 s")
        time.sleep(60)


def iniciar(log=print) -> threading.Thread | None:
    motivo = motivo_desligado()
    if motivo:
        log(f"monitor de canais desligado: {motivo}")
        return None
    t = threading.Thread(target=_rodar, args=(log,), daemon=True, name="monitor")
    t.start()
    return t
