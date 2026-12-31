"""Bot do Telegram (@SzkResposta_bot): cola de DM para o dono + post no canal.

Segredos só por variável de ambiente (nunca no código/git/log):
  TELEGRAM_BOT_TOKEN      chave do bot
  TELEGRAM_DONO_CHAT_ID   conversa privada do dono (dado pessoal)
Canal (por enquanto só de TESTE): @SuzukiLab
"""
import json
import os
import sys
from pathlib import Path

import requests

from ofertas import marca

RAIZ = Path(__file__).parent
CANAL = os.environ.get("TELEGRAM_CANAL", "@SuzukiLab")  # por ora só o de TESTE; o real é @SuzukiOfertas
LINK_TELEGRAM = "https://t.me/SuzukiOfertas"
LINK_WHATSAPP = "https://whatsapp.com/channel/0029VbDjv2YBVJlDNfHVeM0F"
DM_CANAIS = ("Oi! Aqui estão os nossos canais de ofertas 👇\nTelegram: " + LINK_TELEGRAM +
             "\nWhatsApp: " + LINK_WHATSAPP + "\nTem produto novo todo dia 😉")
AVISO = "Preço sujeito a alteração."
DM = ("Oi! Aqui está o link do(a) {nome} 👉 {link}\n"
      "Se puder, me segue e entra no nosso canal de ofertas (link na bio). Tem produto novo todo dia 😉")


def reais(v):
    return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def nome_curto(oferta):
    """Mesmo nome curto das artes (nomes.json ou primeiras palavras inteiras); nunca cortado com '…'."""
    from artes.estilos import nome_exibicao
    return nome_exibicao(oferta)


def _preco(oferta):
    po, p = oferta.get("preco_original"), oferta["preco"]
    if po and po > p:
        return f"De {reais(po)} por {reais(p)}"
    return f"Por {reais(p)}"


def texto_dm(oferta):
    return DM.format(nome=nome_curto(oferta), link=oferta["link_afiliado"])


def texto_cola(oferta, legenda_resumo=""):
    """Legenda enxuta para o dono conferir o post certo: só nome e preço (a DM vai no botão de copiar)."""
    return f"📦 {nome_curto(oferta)}\n💰 {_preco(oferta)}"


def botoes_cola(oferta):
    """Botão de um toque que copia a DM pronta (copy_text aceita até 256 caracteres)."""
    dm = texto_dm(oferta)
    if len(dm) > 256:
        return None
    return {"inline_keyboard": [[{"text": "📋 Copiar mensagem da DM", "copy_text": {"text": dm}}]]}


def texto_canal(oferta):
    return "\n".join([f"🔥 {nome_curto(oferta)}", f"💰 {_preco(oferta)}", AVISO, f"👉 {oferta['link_afiliado']}"])


def _token(dados):
    """Posts no canal podem sair por outro bot (TELEGRAM_BOT_TOKEN_CANAL); conversa com o dono e botões continuam no bot principal."""
    canal = os.environ.get("TELEGRAM_BOT_TOKEN_CANAL")
    chat = str((dados or {}).get("chat_id", ""))
    if canal and chat and chat != str(os.environ.get("TELEGRAM_DONO_CHAT_ID", "")):
        return canal
    return os.environ["TELEGRAM_BOT_TOKEN"]


def _chamar(metodo, dados, arquivos=None):
    token = _token(dados)
    try:
        r = requests.post(f"https://api.telegram.org/bot{token}/{metodo}", data=dados, files=arquivos, timeout=60)
    except requests.RequestException as e:  # a mensagem da biblioteca traz a URL com o token: nunca repassar
        raise RuntimeError(f"Telegram {metodo}: falha de rede ({type(e).__name__})") from None
    try:
        j = r.json()
    except ValueError:
        j = {"ok": False, "description": f"HTTP {r.status_code}"}
    if not j.get("ok"):
        # nunca inclui token/chat_id na mensagem de erro
        raise RuntimeError(f"Telegram {metodo} falhou: {j.get('description', 'erro')}")
    return j["result"]


def enviar_cola(oferta, legenda_resumo="", imagem=None):
    """Manda ao dono a foto do post + nome/preço + botão que copia a DM pronta."""
    chat = os.environ.get("TELEGRAM_DONO_CHAT_ID")
    if not chat:
        raise RuntimeError("Defina TELEGRAM_DONO_CHAT_ID")
    dados = {"chat_id": chat}
    botoes = botoes_cola(oferta)
    if botoes:
        dados["reply_markup"] = json.dumps(botoes)
    texto = texto_cola(oferta, legenda_resumo)
    if imagem and Path(imagem).exists():
        with open(imagem, "rb") as f:
            return _chamar("sendPhoto", {**dados, "caption": texto}, {"photo": f})
    return _chamar("sendMessage", {**dados, "text": texto})


def enviar_dm_reel(oferta):
    """Depois que o Reel sai: manda ao dono a DM pronta de quem comentar QUERO, com botão de copiar."""
    if len(texto_dm(oferta)) > 256:   # o botão de copiar só aceita 256: nome comprido não pode tirar o botão
        oferta = {"nome": "produto do Reel", "link_afiliado": oferta["link_afiliado"]}
    dados = {"chat_id": os.environ["TELEGRAM_DONO_CHAT_ID"], "text": texto_dm(oferta)}
    botoes = botoes_cola(oferta)
    if botoes:
        dados["reply_markup"] = json.dumps(botoes)
    return _chamar("sendMessage", dados)


def avisar_dono(texto):
    """Aviso simples ao dono (ex.: post cancelado, ainda sem aprovação)."""
    chat = os.environ.get("TELEGRAM_DONO_CHAT_ID")
    if not chat:
        raise RuntimeError("Defina TELEGRAM_DONO_CHAT_ID")
    return _chamar("sendMessage", {"chat_id": chat, "text": texto})


def pedir_aprovacao(dia, oferta, imagem, quando):
    """Prévia do post do Instagram para o dono, com botões Aprovar/Cancelar (nada publica sem o toque)."""
    legenda = f"📸 Post do Instagram — {quando}\n📦 {nome_curto(oferta)}\n💰 {_preco(oferta)}\n\nAprovar para publicar?"
    botoes = {"inline_keyboard": [[{"text": "✅ Aprovar", "callback_data": f"ap:{dia}"},
                                   {"text": "❌ Cancelar", "callback_data": f"rj:{dia}"}]]}
    with open(imagem, "rb") as f:
        return _chamar("sendPhoto", {"chat_id": os.environ["TELEGRAM_DONO_CHAT_ID"], "caption": legenda,
                                     "reply_markup": json.dumps(botoes)}, {"photo": f})


def pedir_aprovacao_carrossel(id_post, imagem_resumo, quando, titulo, legenda_instagram="", aviso=""):
    """Prévia do carrossel (todas as lâminas numa imagem só) com Aprovar/Cancelar e botão que copia a DM dos canais.
    Mostra também a legenda que vai ao Instagram (com o aviso de preço), para o dono ver o texto antes de aprovar."""
    texto_legenda = f"\n\n📝 Legenda:\n{legenda_instagram}" if legenda_instagram else ""
    topo = f"⚠️ {aviso}\n\n" if aviso else ""   # algo ficou de fora (carrossel incompleto, busca ou fonte com erro): o dono vê antes de aprovar
    legenda = f"{topo}🎠 Carrossel do Instagram — {quando}\n{titulo}{texto_legenda}\n\nAprovar para publicar?"
    if len(legenda) > 1000:  # limite do Telegram para legenda de foto
        legenda = legenda[:960].rstrip() + "…\n\nAprovar para publicar?"
    botoes = {"inline_keyboard": [
        [{"text": "✅ Aprovar", "callback_data": f"ap:{id_post}"}, {"text": "❌ Cancelar", "callback_data": f"rj:{id_post}"}],
        [{"text": "📋 Copiar DM dos canais", "copy_text": {"text": DM_CANAIS}}]]}
    with open(imagem_resumo, "rb") as f:
        return _chamar("sendPhoto", {"chat_id": os.environ["TELEGRAM_DONO_CHAT_ID"], "caption": legenda,
                                     "reply_markup": json.dumps(botoes)}, {"photo": f})


def pedir_aprovacao_reel(id_post, video, quando, legenda_instagram, link, aviso=""):
    """Prévia do Reel (o próprio vídeo) com Aprovar/Cancelar."""
    topo = f"⚠️ {aviso}\n\n" if aviso else ""
    texto = f"{topo}🎬 Reel do Instagram — {quando}\n\n📝 Legenda:\n{legenda_instagram}\n\n🔗 {link}\n\nAprovar para publicar?"
    botoes = {"inline_keyboard": [[{"text": "✅ Aprovar", "callback_data": f"ap:{id_post}"},
                                   {"text": "❌ Cancelar", "callback_data": f"rj:{id_post}"}]]}
    with open(video, "rb") as f:
        return _chamar("sendVideo", {"chat_id": os.environ["TELEGRAM_DONO_CHAT_ID"], "caption": texto[:1000],
                                     "supports_streaming": "true", "reply_markup": json.dumps(botoes)}, {"video": f})


def enviar_video(caminho, legenda=""):
    """Manda um vídeo ao dono (prévia de Reel). Não publica nada."""
    with open(caminho, "rb") as f:
        return _chamar("sendVideo", {"chat_id": os.environ["TELEGRAM_DONO_CHAT_ID"], "caption": legenda[:1000], "supports_streaming": "true"},
                       {"video": f})


def ler_novidades(espera=0):
    """Lê o Telegram uma vez (espera longa se `espera`>0) e devolve (cliques, mensagens, ofertas), só do dono.
    cliques: [(acao 'ap'|'rj'|'fs'|'fn', id, id_do_clique, message_id, teclado_atual)]; mensagens: [texto] (vão para a fila de
    vídeos); ofertas: [mensagem inteira] que trazem link de Shopee/Mercado Livre/Amazon (vão para o conversor).
    Confirma o que foi lido (offset) para não repetir."""
    from ofertas.cupons import codigos_esgotados
    from ofertas.links import links_de_loja
    dono = str(os.environ["TELEGRAM_DONO_CHAT_ID"])
    ups = _chamar("getUpdates", {"allowed_updates": json.dumps(["callback_query", "message"]), "timeout": espera})
    cliques, mensagens, ofertas = [], [], []
    for u in ups:
        c = u.get("callback_query")
        if c and str(c["from"]["id"]) == dono and ":" in c.get("data", ""):
            acao, dia = c["data"].split(":", 1)
            cliques.append((acao, dia, c["id"], c["message"]["message_id"], c["message"].get("reply_markup")))
        m = u.get("message")
        if not m or str(m.get("chat", {}).get("id")) != dono:
            continue
        origem = m.get("forward_origin") or {}
        if links_de_loja(m) or codigos_esgotados(m.get("text") or m.get("caption") or ""):
            ofertas.append(m)
        elif origem.get("type") == "channel":   # mensagem encaminhada de um canal, sem oferta: o dono quer saber o ID do canal
            c = origem.get("chat") or {}
            avisar_dono(f"🆔 Canal \"{c.get('title', '?')}\": {c.get('id')}\n"
                        f"Para o bot postar nele, grave no servidor: TELEGRAM_CANAL=\"{c.get('id')}\" (ver README).")
        elif m.get("text"):
            mensagens.append(m["text"])
    if ups:
        _chamar("getUpdates", {"offset": ups[-1]["update_id"] + 1, "limit": 1})
    return cliques, mensagens, ofertas


def ler_cliques(espera=0):
    """Só os cliques (mantido para o workflow antigo e os testes)."""
    return ler_novidades(espera)[0]


def fechar_botoes(message_id, rotulo, teclado=None):
    """Depois da decisão do dono, troca ✅ Aprovar / ❌ Cancelar por um único rótulo sem ação (ex.: '✅ Aprovado').
    Mantém os outros botões (como 'Copiar DM'). Nunca derruba o programa se o Telegram recusar."""
    linhas = [r for r in (teclado or {}).get("inline_keyboard", [])
              if not any(str(b.get("callback_data", "")).startswith(("ap:", "rj:", "fs:", "fn:")) for b in r)]
    novo = {"inline_keyboard": [[{"text": rotulo, "callback_data": "nop"}]] + linhas}
    try:
        _chamar("editMessageReplyMarkup", {"chat_id": os.environ["TELEGRAM_DONO_CHAT_ID"], "message_id": message_id,
                                           "reply_markup": json.dumps(novo)})
    except RuntimeError:
        pass


def responder_clique(id_clique, texto):
    """Tira o 'relógio' do botão. O Telegram recusa respostas a toques antigos: isso nunca pode parar o resto."""
    try:
        _chamar("answerCallbackQuery", {"callback_query_id": id_clique, "text": texto})
    except RuntimeError:
        pass


def publicar_canal(oferta, imagem=None):
    texto = texto_canal(oferta)
    marcada = marca.aplicar(imagem)
    if marcada != imagem:   # foto do canal sai com a marca do Instagram (dono, 22/12/2026)
        try:
            with open(marcada, "rb") as f:
                return _chamar("sendPhoto", {"chat_id": CANAL, "caption": texto}, {"photo": f})
        finally:
            marca.apagar(marcada)
    if imagem and str(imagem).startswith("http"):  # foto por URL pública (ex.: lâmina do carrossel)
        return _chamar("sendPhoto", {"chat_id": CANAL, "caption": texto, "photo": str(imagem)})
    if imagem and Path(imagem).exists():
        with open(imagem, "rb") as f:
            return _chamar("sendPhoto", {"chat_id": CANAL, "caption": texto}, {"photo": f})
    raise SemFoto("sem foto: o canal não recebe post só com texto")


class SemFoto(RuntimeError):
    """Nenhuma foto serviu: post no canal só com texto é contra as regras (dono, 29/12/2026)."""


def _foto_com_legenda(dados, texto, fotos, exigir=False):
    """Tenta cada foto na ordem (arquivo local -> envia o arquivo; senão, URL da loja); se nenhuma servir, vai só o texto."""
    if len(texto) <= 1024:
        for foto in [f for f in (fotos if isinstance(fotos, (list, tuple)) else [fotos]) if f]:
            try:
                if Path(str(foto)).is_file():
                    with open(foto, "rb") as arq:
                        return _chamar("sendPhoto", {**dados, "caption": texto}, {"photo": arq})
                return _chamar("sendPhoto", {**dados, "caption": texto, "photo": foto})
            except RuntimeError:
                continue
    if exigir:
        raise SemFoto("sem foto: o canal não recebe post só com texto")
    return _chamar("sendMessage", {**dados, "text": texto, "disable_web_page_preview": "true"})


def publicar_texto_canal(canal, texto, foto=None, responder_a=None):
    """Post pronto (conversor de ofertas). `foto`: uma ou várias opções (imagem do post e foto da loja), na ordem de preferência.
    `responder_a`: id de um post do canal; o novo post sai como resposta a ele (aviso de cupom esgotado)."""
    dados = {"chat_id": canal}
    if responder_a:
        dados.update({"reply_to_message_id": responder_a, "allow_sending_without_reply": "true"})
    opcoes = [f for f in (foto if isinstance(foto, (list, tuple)) else [foto]) if f]
    if not opcoes or len(texto) > 1024:
        return _foto_com_legenda(dados, texto, opcoes, exigir=True)
    # a primeira opção sai com a marca do Instagram (dono, 22/12/2026); as originais ficam de reserva
    marcada = marca.aplicar(opcoes[0])
    try:
        return _foto_com_legenda(dados, texto, [marcada, *opcoes] if marcada != opcoes[0] else opcoes, exigir=True)
    finally:
        if marcada != opcoes[0]:
            marca.apagar(marcada)


def pedir_sim_nao(texto, foto, chave):
    """Prévia ao dono quando o preço da oferta encaminhada mudou: botões SIM (posta) e NÃO (descarta)."""
    botoes = json.dumps({"inline_keyboard": [[{"text": "✅ SIM, postar", "callback_data": f"fs:{chave}"},
                                              {"text": "❌ NÃO", "callback_data": f"fn:{chave}"}]]})
    return _foto_com_legenda({"chat_id": os.environ["TELEGRAM_DONO_CHAT_ID"], "reply_markup": botoes}, texto, foto)


def baixar_foto(file_id, destino):
    """Baixa a foto de uma mensagem recebida pelo bot (para conferir se tem logo de outro canal antes de reaproveitar)."""
    caminho = _chamar("getFile", {"file_id": file_id})["file_path"]
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    try:
        r = requests.get(f"https://api.telegram.org/file/bot{token}/{caminho}", timeout=60)
        r.raise_for_status()
    except requests.RequestException as e:   # a mensagem da biblioteca traz a URL com o token: nunca repassar
        raise RuntimeError(f"Telegram: falha ao baixar a foto ({type(e).__name__})") from None
    Path(destino).write_bytes(r.content)
    return str(destino)


def teste():
    oferta = json.loads((RAIZ / "ofertas/2026-11-28.json").read_text(encoding="utf-8"))[0]
    img = RAIZ / "saida/cenas/post_omeleteira_v5.jpg"
    if os.environ.get("TELEGRAM_DONO_CHAT_ID"):
        a = enviar_cola(oferta, imagem=img)
        print("cola ao dono: message_id =", a["message_id"])
    else:
        print("cola ao dono: PULADA (TELEGRAM_DONO_CHAT_ID não definido)")
    b = publicar_canal(oferta, img)
    print(f"canal {CANAL}: message_id =", b["message_id"])


if __name__ == "__main__":
    if sys.argv[1:] == ["teste"]:
        teste()
    else:
        print("uso: python3 telegram_bot.py teste")
