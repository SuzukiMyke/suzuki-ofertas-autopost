"""Conversor de ofertas encaminhadas (decidido pelo dono em 04/12/2026).

O dono encaminha ao bot (@SzkResposta_bot, chat privado) uma oferta de outro canal. O bot:
1. acha o link de loja (Shopee, Mercado Livre ou Amazon), inclusive escondido em palavra ou botão;
2. troca pelo NOSSO link (Shopee pela API; ML pelo gerador do portal; Amazon pela API + link curto da SiteStripe);
3. confere o preço atual na loja: igual ao do post (até R$ 1,00 de diferença) -> posta direto no canal, no formato do canal;
   diferente, ou sem como conferir -> manda a prévia com o preço atual e os botões SIM / NÃO. SIM posta já com o preço novo.
"Se estou encaminhando é porque quero que poste" (dono): por isso não há aprovação quando o preço confere.
"""
import hashlib
import json
import os
import re
import secrets
import threading
import time
from pathlib import Path

import telegram_bot as tg
from ofertas import aliexpress, amazon, cupons, imagem_post, mercadolivre, parceiros, shopee
from ofertas.links import cadeia, links_de_loja, loja, melhor_da_cadeia

CANAL = os.environ.get("CANAL_ENCAMINHADAS") or tg.CANAL   # o mesmo do carrossel (TELEGRAM_CANAL); hoje o de teste, SuzukiLab
PRIME_AMAZON = os.environ.get("AMAZON_PRIME_LINK", "https://link.amazon/B0a8aZSgJ")   # teste grátis do Prime (link do dono)
TOLERANCIA = 1.00   # R$
DESCONTO_CONTA_MAX = 0.90   # post até 10% abaixo do preço público (desconto da conta logada): posta direto
CUPOM_MAX = 0.60    # preço com cupom de até 40% abaixo do preço sem cupom: posta direto
CUPOM_MAX_AMAZON = 0.30   # Amazon: a API só mostra o preço sem o cupom da página; vale o post até 70% abaixo (dono, 07/12/2026)
CONVERSORES = {"shopee": shopee.converter, "mercadolivre": mercadolivre.converter, "amazon": amazon.converter,
              "awin": parceiros.converter_awin, "netshoes": parceiros.converter_netshoes, "magalu": parceiros.converter_magalu,
              "aliexpress": aliexpress.converter}
CUPOM_PROPRIO = "SUZUKI"   # cupom nominal do dono (Netshoes): vale no lugar do cupom do canal de origem
# "R$ 63,39" e também "de 159,90 por 63,39" (sem R$, com centavos, logo depois de "de"/"por")
_VALOR = re.compile(r"(?i)(?:R\$\s*(\d+(?:\.\d{3})*(?:,\d{1,2})?)"
                    r"|(?<=\bde )(\d+(?:\.\d{3})*,\d{2})(?!\d)|(?<=\bpor )(\d+(?:\.\d{3})*,\d{2})(?!\d))")
_IGNORAR_ANTES = re.compile(r"cupom|frete|cashback|acima de|economi|desconto|ganhe|\d+\s*x\s*(de)?\s*:?\s*$")


TRAVA = threading.Lock()   # o monitor de canais (outra thread) e o chat do dono usam os mesmos arquivos


def _config_monitor() -> dict:
    """Regras do monitor de canais (monitor_canais.json, na raiz do repositório)."""
    try:
        c = json.loads((Path(__file__).resolve().parent.parent / "monitor_canais.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        c = {}
    return {"canais": c.get("canais") or [], "desconto_minimo": float(c.get("desconto_minimo") or 0),
            "max_por_hora": int(c["max_por_hora"]) if c.get("max_por_hora") is not None else 10, "repetir_depois_horas": float(c.get("repetir_depois_horas") or 24),
            "horario": c.get("horario")}


def _arquivo_estado() -> Path:
    return Path(os.environ.get("MONITOR_ESTADO_ARQ", str(Path.home() / ".suzuki-monitor-estado.json")))


def _ler_estado() -> dict:
    try:
        e = json.loads(_arquivo_estado().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        e = {}
    return {"vistos": e.get("vistos") or {}, "precos": e.get("precos") or {}, "postados": e.get("postados") or [], "aviso_amazon": e.get("aviso_amazon") or 0,
            "sem_foto": e.get("sem_foto") or [], "aviso_sem_foto": e.get("aviso_sem_foto") or 0}


def _gravar_estado(e: dict) -> None:
    agora = time.time()
    e["vistos"] = {k: t for k, t in e["vistos"].items() if agora - t < 7 * 86400}   # uma semana basta
    e["postados"] = [t for t in e["postados"] if agora - t < 3600]
    e["precos"] = {k: v for k, v in e.get("precos", {}).items() if k in e["vistos"]}
    _arquivo_estado().write_text(json.dumps(e), encoding="utf-8")


SEM_FOTO_AVISAR = 3               # ofertas sem foto em 1 hora que já contam como problema
SEM_FOTO_INTERVALO = 6 * 3600     # no máximo um aviso a cada 6 h


def _contar_sem_foto() -> None:
    """Uma falta de foto isolada fica só no log; várias seguidas avisam o dono no Telegram, para ele não achar que só parou de
    ter oferta (dono, 29/12/2026)."""
    estado, agora = _ler_estado(), time.time()
    estado["sem_foto"] = [t for t in estado["sem_foto"] if agora - t < 3600] + [agora]
    if len(estado["sem_foto"]) >= SEM_FOTO_AVISAR and agora - estado["aviso_sem_foto"] >= SEM_FOTO_INTERVALO:
        estado["aviso_sem_foto"] = agora
        _avisar(f"⚠️ Atenção: {len(estado['sem_foto'])} ofertas não foram postadas na última hora por falta de foto. "
                "O canal não recebe post só com texto; vale conferir o que houve.")
    _gravar_estado(estado)


def _chave_produto(o: dict) -> str:
    return o.get("id") or o["link_afiliado"]


def _arquivo() -> Path:
    return Path(os.environ.get("ENCAMINHADAS_ARQ", str(Path.home() / ".suzuki-encaminhadas.json")))


def reais(v: float) -> str:
    return tg.reais(v)


def precos_do_texto(texto: str) -> tuple[float | None, float | None]:
    """(De, Por) escritos no post. Ignora cupom, frete, parcelas e o valor 'em outros meios'."""
    de = por = None
    soltos, parcelados = [], []
    for m in _VALOR.finditer(texto or ""):
        inicio, fim = texto.rfind("\n", 0, m.start()) + 1, texto.find("\n", m.end())
        antes = texto[inicio:m.start()].lower()                       # só a mesma linha
        depois = texto[m.end():fim if fim >= 0 else len(texto)].lower()
        if _IGNORAR_ANTES.search(antes) or re.match(r"\s*(off|de desconto)", depois) or "outros meios" in depois:
            continue
        if re.match(r"\s*(cada|por unidade|a unidade|/\s*un)", depois):   # "R$ 18 CADA": preço da peça, não do conjunto
            continue
        v = float((m.group(1) or m.group(2) or m.group(3)).replace(".", "").replace(",", "."))
        if re.match(r"\s*(em (até )?\d+\s*x|parcelad|no cart)", depois):   # "R$ 1.989 em até 10x": total parcelado, não é "De"
            parcelados.append(v)
            continue
        if re.search(r"\bpor\s*:?\s*$", antes):
            por = por or v
        elif re.search(r"\bde\s*:?\s*$", antes):
            de = de or v
        else:
            soltos.append(v)
    if por is None and soltos:
        por = min(soltos)
    if por is None and parcelados:   # o post só traz o valor parcelado (ex.: "R$ 969 em 10x")
        por = min(parcelados)
    if de is None and len(soltos) > 1 and max(soltos) > (por or 0):
        de = max(soltos)
    return de, por


def titulo_do_texto(texto: str) -> str | None:
    candidatas = []
    for linha in (texto or "").splitlines():
        limpo = re.sub(r"^[^\wÀ-ÿ]+", "", linha).strip()
        if (len(limpo) < 4 or "http" in limpo or "R$" in limpo or _CUPOM.search(limpo)
                or re.search(r"(?i)loja oficial|link de compra|aproveite|frete|resgate", limpo)):
            continue
        candidatas.append(limpo)
    normais = [c for c in candidatas if not c.isupper()]
    # linha que começa em minúsculas é resto de chamada ("se refrescar nesse verão", 29/12/2026), não o nome do produto
    nomes = [c for c in normais if not re.match(r"[a-zà-ÿ]+\s", c)]
    return next(iter(nomes or normais or candidatas), None)


_RESGATE = re.compile(r"(?i)\bresgat(e|ar)\b|tutorial")
_CUPOM = re.compile(r"\bcupo[mn]s?\b|\bc[oó]digo\b", re.I)


# Cupons nominais dos canais que o dono acompanha (cada canal tem o seu, com o nome dele no código). Conferidos nos posts
# da Netshoes em 05/12/2026: Pegue Promo = PROMOS10, Pobres = POBRES, Promoções do Dia = PROMOCOESDODIA. Outro canal com cupom
# nominal novo: acrescentar aqui.
CUPONS_NOMINAIS = ("PROMOS10", "POBRES", "PROMOCOESDODIA")


def trocar_cupom(linha: str) -> str | None:
    """Cupom nominal (Netshoes): o código do canal de origem vira o do dono. Só troca os códigos de CUPONS_NOMINAIS: o SUZUKI só
    vale em parte das ofertas, então só entra quando o canal de origem também publicou o cupom nominal dele (dono, 05/12/2026).
    Qualquer outro código (campanha, marca) devolve None."""
    m = re.search(r"(?i:cupo[mn]s?|c[oó]digo)", linha)
    if not m:
        return None
    resto = linha[m.end():]
    for codigo in CUPONS_NOMINAIS:
        novo, n = re.subn(r"\b" + codigo + r"\b", CUPOM_PROPRIO, resto, count=1, flags=re.I)
        if n:
            return linha[:m.end()] + novo
    return None


def codigo_do_cupom(texto: str) -> str | None:
    """Primeiro código de cupom escrito nas linhas de cupom do post (ex.: MENGO20, 25JBL), só para avisar o dono."""
    for linha in (texto or "").splitlines():
        m = re.search(r"(?i:cupo[mn]s?|c[oó]digo)", linha)
        if m and "http" not in linha:
            achou = re.search(r"\b(?=[A-Z0-9]*[A-Z])[A-Z0-9]{4,}\b", linha[m.end():])
            if achou:
                return achou.group(0)
    return None


def cupom_do_texto(texto: str, nominal: bool = False) -> str | None:
    """Linhas do post que falam de cupom/código (ex.: "use o código MUNDOINFANTIL"). Não dá para validar o cupom
    (só no carrinho, logado): o texto é copiado para o post e o dono confere antes do SIM (decisão do dono em 04/12/2026)."""
    achadas = []
    for linha in (texto or "").splitlines():
        limpa = re.sub(r"^[^\wÀ-ÿ]+|[^\wÀ-ÿ.!)]+$", "", linha).strip()
        if re.search(r"(?i)(cupom|código|codigo)\s*:?\s*\d+\s*$", limpa):   # "Cupom: 200": só número não é código
            continue
        if _CUPOM.search(limpa) and "http" not in limpa and not linha.rstrip().endswith(":") and len(limpa) <= 200:
            achadas.append(limpa)
    if nominal:   # Netshoes: só o cupom nominal (com código) vira o do dono; o resto não é copiado
        return next((t for t in map(trocar_cupom, achadas) if t), None)
    return " ".join(achadas[:2]) or None


def texto_canal(o: dict) -> str:
    """Formato do canal Suzuki Ofertas (o mesmo que o dono usa nos posts dele)."""
    linhas = [f"🛍️ {o['titulo']}", ""]
    if o.get("preco_original") and o["preco_original"] > o["preco"]:
        linhas.append(f"De {reais(o['preco_original'])}")
    linhas.append(f"Por {reais(o['preco'])}" + (" no Pix" if o.get("pix") else ""))
    if o.get("preco_outros"):
        linhas.append(f"💳 {reais(o['preco_outros'])} em outros meios de pagamento")
    if o.get("cupom"):
        codigos = cupons.codigos_do_texto(o["cupom"])
        if o.get("fonte") == "mercadolivre" and codigos:   # formato do canal do dono nos posts do ML com cupom
            linhas.append(f"🎟️ CUPOM: {codigos[0]}")
            linhas.append("⚠️ Preço" + (" no Pix" if o.get("pix") else "") + " com cupom. Consulte os cupons disponíveis no anúncio e verifique as condições.")
        else:
            linhas.append(f"⚠️ {o['cupom']}")
    if o.get("fonte") == "shopee":   # o dono põe os links de resgate de cupom em todo post da Shopee
        linhas += ["", cupons.texto_resgate_shopee()]
    linhas += ["", "🛒 Aproveite a oferta:", o["link_afiliado"]]
    if o.get("fonte") == "amazon":   # o dono põe o convite do Prime (link dele) em todo post da Amazon (07/12/2026)
        linhas += ["", "🔗 Torne-se Prime, 30 dias de teste !", PRIME_AMAZON]
    return "\n".join(linhas)


def _ler_pendentes() -> dict:
    try:
        return json.loads(_arquivo().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _gravar_pendentes(p: dict) -> None:
    recentes = dict(sorted(p.items(), key=lambda kv: kv[1]["criado"])[-50:])   # guarda só as 50 mais novas
    _arquivo().write_text(json.dumps(recentes, ensure_ascii=False), encoding="utf-8")


def _fotos(o: dict):
    return o.get("fotos") or o.get("foto")


def _foto_do_post(m: dict) -> str | None:
    """Imagem que veio no post (o monitor já baixa; a encaminhada ao bot é baixada aqui)."""
    if m.get("foto_local"):
        return m["foto_local"]
    if m.get("photo"):
        maior = m["photo"][-1]
        try:
            return tg.baixar_foto(maior["file_id"], imagem_post.pasta() / f"{maior.get('file_unique_id', 'foto')}.jpg")
        except Exception:
            return None
    return None


def _link_do_post(r: dict) -> str:
    if CANAL.startswith("@"):
        return f"https://t.me/{CANAL.lstrip('@')}/{r['message_id']}"
    if CANAL.startswith("-100"):   # canal privado: link que abre para quem é membro
        return f"https://t.me/c/{CANAL[4:]}/{r['message_id']}"
    return "no canal"


def _publicar(o: dict) -> str:
    r = tg.publicar_texto_canal(CANAL, texto_canal(o), _fotos(o))
    codigos = [c for c in cupons.codigos_do_texto(o.get("cupom") or "") if c != CUPOM_PROPRIO]
    if codigos:   # guarda o post, para avisar "esgotado" como resposta a ele
        cupons.registrar(codigos, r.get("message_id"), o.get("fonte"))
    return _link_do_post(r)


def _shopee_so_cupons(links: list[str]) -> bool:
    """Todos os links são da Shopee e nenhum leva a um produto (levam às páginas de cupom /m/...)."""
    if not links or any(loja(u) != "shopee" for u in links):
        return False
    for u in links:
        final = u if "shopee.com.br/m/" in u else cadeia(u)[-1]
        if shopee.ids_do_link(final) or "shopee.com.br/m/" not in final:
            return False
    return True


def _tratar_cupons(m: dict, texto: str, links: list[str], automatico: bool) -> str | None:
    """Posts só de cupom. Devolve o que aconteceu, ou None se não for post de cupom (segue o fluxo de produto)."""
    avisar = (lambda t: None) if automatico else _avisar
    if cupons.codigos_esgotados(texto):   # "❌ CUPOM X ESGOTADO ❌"
        return _avisar_esgotados([m], automatico)
    lista = cupons.cupons_ml(texto)
    if lista:   # lista de cupons do ML: imagem e link da lista do dono; só os cupons que ainda não saíram
        novos = cupons.so_novos(lista)
        if not novos:
            return "cupons repetidos"
        try:
            r = tg.publicar_texto_canal(CANAL, cupons.texto_lista_ml(novos), [str(cupons.IMAGEM_ML)])
        except Exception as e:
            avisar(f"❌ Converti os cupons, mas falhou ao postar no canal: {e}")
            return f"erro ao postar cupons: {e}"
        cupons.registrar([c["codigo"] for c in novos], r.get("message_id"), "mercadolivre")
        avisar(f"✅ Cupons postados: {_link_do_post(r)}")
        return "cupons postados"
    if not cupons.e_produto(texto) and _shopee_so_cupons(links):   # cupons da Shopee: os links de resgate do dono
        texto_novo = cupons.texto_cupons_shopee(texto)
        chave = "shopee:" + hashlib.sha1(texto_novo.encode()).hexdigest()[:10]
        if not cupons.so_novos([{"codigo": chave}]):
            return "cupons da Shopee repetidos"
        try:   # sempre a arte do dono, nunca a imagem do post de origem (dono, 23/12/2026)
            r = tg.publicar_texto_canal(CANAL, texto_novo, [str(cupons.IMAGEM_SHOPEE)])
        except Exception as e:
            avisar(f"❌ Falhou ao postar os cupons da Shopee: {e}")
            return f"erro ao postar cupons da Shopee: {e}"
        cupons.registrar([chave], r.get("message_id"))
        avisar(f"✅ Cupons da Shopee postados: {_link_do_post(r)}")
        return "cupons da Shopee postados"
    if automatico and not cupons.e_produto(texto) and _RESGATE.search(texto) and _CUPOM.search(texto):
        # "Próximo Cupom 20% OFF ... Resgate válido até 23h59 + tutorial": o link é do app/campanha, não de produto. Antes virava
        # um "Uber Gift Card" com o texto do cupom (06/12/2026). Fica de fora até o dono definir o formato do post de resgate.
        return "aviso de cupom de resgate (sem produto): ignorado"
    return None


def avisar_esgotados(ms: list[dict], automatico: bool = True) -> str:
    with TRAVA:
        return _avisar_esgotados(ms, automatico)


def _avisar_esgotados(ms: list[dict], automatico: bool) -> str:
    """Avisos de "cupom esgotado" (um ou vários que chegaram juntos): UM post só, respondendo ao post mais antigo do canal que tinha algum desses
    cupons; só conta cupom que o próprio canal postou. Imagem: cupom do Mercado Livre usa a arte do dono; o resto usa a do primeiro
    aviso que tiver imagem sem logo de outro canal."""
    avisar = (lambda t: None) if automatico else _avisar
    feitos, regs = [], []
    for m in ms:
        for codigo in cupons.codigos_esgotados(m.get("text") or m.get("caption") or ""):
            reg = cupons.postagem_do_cupom(codigo)
            if reg and codigo not in feitos:
                feitos.append(codigo)
                regs.append(reg)
    avisados = []   # citados no aviso, mas sem registro nosso ainda por avisar: aviso repetido, ou cupom que nunca postamos
    situacao = {}   # lida ANTES de marcar esgotado
    for m in ms:   # qualquer aviso de esgotado vale, mesmo de cupom que não postamos: outro canal ainda pode postar produto com ele
        for codigo in cupons.codigos_esgotados(m.get("text") or m.get("caption") or ""):
            if codigo not in feitos and codigo not in avisados:
                avisados.append(codigo)
                situacao[codigo] = cupons.situacao(codigo)
            cupons.marcar_esgotado(codigo, mesmo_sem_post=True)
    if not feitos:
        # no log: o código e se é repetição (já avisado antes) ou cupom que o canal não tinha postado, para investigar
        return f"esgotado de cupom que não postamos ({', '.join(f'{c}: {situacao[c]}' for c in avisados)})"
    textos = [m.get("text") or m.get("caption") or "" for m in ms]
    fotos = [str(cupons.IMAGEM_ML_ESGOTADO)] if cupons.so_do_ml(feitos, regs, textos) else []
    for m in [] if fotos else ms:   # outras lojas: a imagem do aviso; com logo/@ de outro canal sai só texto
        fotos = imagem_post.escolher(_foto_do_post(m), None) or []
        if fotos:
            break
    if not any(fotos):   # sem imagem não sai post (dono, 29/12/2026); o cupom já ficou marcado como esgotado
        _avisar(f"⚠️ O cupom {', '.join(feitos)} esgotou, mas não postei o aviso: não há imagem sem logo de outro canal.")
        return "esgotado sem imagem: não postei"
    try:
        # post solto (sem mencionar o post do cupom): foto + dizeres bastam (dono, 07/12/2026)
        tg.publicar_texto_canal(CANAL, cupons.texto_esgotado(feitos), fotos or None)
    except Exception as e:
        avisar(f"❌ Não consegui avisar que o cupom {', '.join(feitos)} esgotou: {e}")
        return f"erro ao avisar esgotado: {e}"
    for codigo in feitos:
        cupons.marcar_esgotado(codigo)
    avisar(f"✅ Avisei que esgotou: {', '.join(feitos)}")
    return "esgotado avisado"


def post_de_cupom(m: dict) -> bool:
    """O post é de cupom (esgotado, lista do ML ou cupons da Shopee)? O monitor não espera antes de copiar esses (dono, 06/12/2026)."""
    texto = m.get("text") or m.get("caption") or ""
    return bool(cupons.codigos_esgotados(texto) or cupons.cupons_ml(texto)
                or (not cupons.e_produto(texto) and _shopee_so_cupons(links_de_loja(m))))


def _avisar(texto: str) -> None:
    try:
        tg.avisar_dono(texto)
    except Exception:
        pass


def _converter(links: list[str]) -> dict:
    motivo = None
    for u in links:
        try:
            tipo = loja(u)
            if tipo == "encurtador":   # tinyurl, is.gd, tidd.ly...: abre até a loja e converte o produto de lá
                tipo, u = melhor_da_cadeia(cadeia(u))
                if not tipo:
                    raise ValueError("o encurtador não leva a uma loja conhecida")
            return CONVERSORES[tipo](u)
        except ValueError as e:   # link que não é de produto (cupom, loja, Prime...): tenta o próximo
            motivo = e
    raise ValueError(f"não achei um produto nos links do post ({motivo})")


def processar(m: dict, automatico: bool = False) -> str:
    """Uma oferta: encaminhada pelo dono ou, com automatico=True, capturada pelo monitor de canais.
    No automático: sem avisos de erro nem de sucesso (só o SIM/NÃO), sem repetir produto, com filtro de desconto e
    limite de posts por hora (monitor_canais.json). Devolve o que aconteceu (para o log)."""
    with TRAVA:
        return _processar(m, automatico)


def _processar(m: dict, automatico: bool) -> str:
    avisar = (lambda t: None) if automatico else _avisar
    texto = m.get("text") or m.get("caption") or ""
    links = links_de_loja(m)
    feito = _tratar_cupons(m, texto, links, automatico)
    if feito:
        return feito
    if not links:
        return "sem link de loja"
    mortos = cupons.esgotados_no_texto(texto)
    if mortos:   # o cupom já foi avisado como esgotado: postar a oferta com ele seria contraditório (dono, 11/12/2026)
        avisar(f"⚠️ Não postei: o cupom {', '.join(mortos)} já esgotou.")
        return f"cupom esgotado ({', '.join(mortos)}): ignorado"
    try:
        o = _converter(links)
    except Exception as e:
        avisar(f"❌ Não consegui converter essa oferta: {e}")
        return f"erro: {e}"
    estado, cfg = _ler_estado(), _config_monitor()
    if automatico:
        visto = estado["vistos"].get(_chave_produto(o))
        de_post, por_post = precos_do_texto(texto)
        anterior = estado["precos"].get(_chave_produto(o))
        mais_barato = por_post is not None and anterior is not None and por_post < anterior - TOLERANCIA
        if visto and time.time() - visto < cfg["repetir_depois_horas"] * 3600 and not mais_barato:
            return "repetido"   # dentro do prazo, só reposta se o preço do post for menor que o do último post (dono, 07/12/2026)
    de_post, por_post = precos_do_texto(texto)
    o["titulo"] = o.get("titulo") or titulo_do_texto(texto) or "Oferta"
    o["cupom"] = cupom_do_texto(texto, nominal=o.get("fonte") == "netshoes")
    nota = ""
    cupom_max = CUPOM_MAX_AMAZON if o.get("fonte") == "amazon" else CUPOM_MAX
    aviso_link = ""   # sessão da Amazon caída não é mais problema do dono (06/12/2026): sai o link completo com a nossa tag, sem aviso
    if o.get("preco") is None:
        if por_post is None:
            avisar("❌ Não consegui conferir o preço na loja e o post não traz preço. Não postei.")
            return "sem preço"
        o["preco"], o["preco_original"] = por_post, de_post
        o["pix"] = bool(re.search(r"\bpix\b|\b[àa] vista\b", texto, re.I))
        # lojas sem como conferir (Awin, Netshoes, Magalu): vale o preço do post (decisão do dono, 05/12/2026)
        motivo = None if o.get("confia_no_post") else f"Não consegui conferir o preço na loja. O post diz {reais(por_post)}."
        cupom_de_fora = codigo_do_cupom(texto) if o.get("fonte") == "netshoes" and not o["cupom"] else None
        if cupom_de_fora:   # Netshoes: cupom que não é nominal de canal (campanha/marca): o dono decide
            motivo = (f"O post usa o cupom {cupom_de_fora}, que não é nominal (não é cupom de canal). Se postar, sai sem linha de cupom "
                      f"e com o preço do post ({reais(por_post)}), que já conta o desconto dele.")
    elif automatico and por_post is not None and abs(o["preco"] - por_post) > TOLERANCIA:
        # monitor em tempo real: o post acabou de sair, então o preço dele é o do momento, com Pix/cupom que a API da
        # Shopee não mostra (decisão do dono, 05/12/2026). Loja mais barata que o post: vale a loja.
        if por_post > o["preco"]:
            motivo = None
        elif por_post >= cupom_max * o["preco"]:
            o.update({"preco": por_post, "preco_outros": None,
                      "pix": bool(re.search(r"\bpix\b|\b[àa] vista\b", texto, re.I))})
            o["preco_original"] = de_post or o.get("preco_original")
            motivo = None
        else:
            motivo = f"Diferença grande demais: no post {reais(por_post)}, na loja {reais(o['preco'])}. Confira."
            if o.get("fonte") == "amazon":   # o cupom da página não aparece na API: a prévia (e o SIM) usam o preço do post
                o.update({"preco": por_post, "preco_outros": None})
    elif o["cupom"] and por_post is not None and o["preco"] - por_post > TOLERANCIA:
        # cupom de código só vale no carrinho: confiamos no post (decisão do dono, 04/12/2026) e postamos com o preço do
        # post + a linha do cupom. Diferença grande demais para um cupom (> 40%) ainda pergunta.
        sem_cupom = o["preco"]
        o.update({"preco": por_post, "preco_outros": None, "pix": "pix" in texto.lower()})
        o["preco_original"] = o.get("preco_original") or de_post
        nota = f"\n(com cupom, segundo o post; sem cupom a loja mostra {reais(sem_cupom)})"
        motivo = None if por_post >= cupom_max * sem_cupom else (
            f"Desconto do cupom grande demais: post {reais(por_post)}, loja sem cupom {reais(sem_cupom)}. Confira.")
    elif (not o.get("pix") and por_post is not None and o["preco"] - por_post > TOLERANCIA
          and re.search(r"\bpix\b|\b[àa] vista\b", texto, re.I)):
        # Amazon/Shopee não informam o desconto do Pix: igual ao cupom, a prévia usa o valor do post (decisão do dono, 04/12/2026)
        motivo = (f"O post fala em Pix/à vista. No Pix, segundo o post: {reais(por_post)}. Sem Pix, na loja agora: "
                  f"{reais(o['preco'])}. Confira o preço no Pix.")
        o.update({"preco": por_post, "preco_outros": o["preco"], "pix": True})
        o["preco_original"] = o.get("preco_original") or de_post
    elif (por_post is not None and 0 < o["preco"] - por_post > TOLERANCIA and por_post >= DESCONTO_CONTA_MAX * o["preco"]
          and not o.get("cupom")):
        # post até 10% mais barato que o preço público: quase sempre é desconto da conta logada (nível, saldo do Mercado Pago)
        # que a página sem login não mostra (decisão do dono, 05/12/2026). Posta com o preço do post, sem avisar.
        o["preco"] = por_post
        motivo = None
    elif por_post is not None and abs(o["preco"] - por_post) > TOLERANCIA:
        motivo = f"O preço mudou: no post {reais(por_post)}, na loja agora {reais(o['preco'])}."
        if por_post < o["preco"] and o.get("fonte") == "amazon":   # idem: o SIM publica o preço do post, o mesmo da prévia
            o.update({"preco": por_post, "preco_outros": None})
    else:
        motivo = None
    if automatico:
        if o.get("preco_original") and o["preco"] < o["preco_original"]:
            desconto = 100 * (1 - o["preco"] / o["preco_original"])
        else:
            desconto = 0
        if desconto < cfg["desconto_minimo"]:
            return f"desconto baixo ({desconto:.0f}%)"
        if cfg["max_por_hora"] > 0 and len([t for t in estado["postados"] if time.time() - t < 3600]) >= cfg["max_por_hora"]:   # 0 = sem limite
            return "limite por hora"
        if not o.get("link_curto_ok", True) and time.time() - estado["aviso_amazon"] > 6 * 3600:   # só no log, no máximo a cada 6 h
            estado["aviso_amazon"] = time.time()
            print("[amazon] sessão da SiteStripe caiu: posts saem com o link completo (renovar o cookie só deixa o link mais curto)")
    # o conversor já abriu o link (inclusive os curtos link.amazon e amzn.to): aqui o código do produto é certo
    if o.get("fonte") == "amazon" and not o.get("foto") and str(o.get("id", "")).startswith("amazon:"):
        o["foto"] = imagem_post.foto_amazon(o["id"].split(":", 1)[1])
    o["foto"] = o.get("foto") or m.get("foto_loja_local")   # lojas sem API: foto oficial achada pelo monitor
    o["fotos"] = imagem_post.escolher(_foto_do_post(m), o.get("foto"))   # imagem do post sem logo de outro canal > foto da loja
    if not any(o["fotos"] or []):   # não marca como visto: se outro canal postar com foto, sai
        avisar("❌ Não postei: não achei foto do produto.")
        _contar_sem_foto()
        return "sem foto: não postei"
    estado["precos"][_chave_produto(o)] = o["preco"]
    estado["vistos"][_chave_produto(o)] = time.time()   # vale também para o manual: o monitor não repete o que o dono postou
    if motivo is None:
        try:
            onde = _publicar(o)
        except tg.SemFoto:   # a foto não foi aceita no envio: não marca como visto
            avisar("❌ Não postei: a foto do produto falhou no envio.")
            _contar_sem_foto()
            return "sem foto: não postei"
        except Exception as e:
            _gravar_estado(estado)
            _avisar(f"❌ Converti, mas falhou ao postar no canal: {e}")
            return f"erro ao postar: {e}"
        estado["postados"].append(time.time())
        _gravar_estado(estado)
        avisar(f"✅ Postado: {onde}{nota}{aviso_link}")
        return "postado"
    _gravar_estado(estado)
    pendentes = _ler_pendentes()
    chave = secrets.token_hex(4)
    pendentes[chave] = {"criado": time.time(), "oferta": o}
    _gravar_pendentes(pendentes)
    tg.pedir_sim_nao(f"⚠️ {motivo}{aviso_link}\n\nPrévia:\n{texto_canal(o)}\n\nPostar assim?", _fotos(o), chave)
    return "aguardando SIM/NÃO"


def decidir(acao: str, chave: str, id_clique: str, msg_id: int, teclado) -> None:
    """Toque do dono em SIM (fs) ou NÃO (fn) na prévia de preço diferente."""
    with TRAVA:
        _decidir(acao, chave, id_clique, msg_id, teclado)


def _decidir(acao: str, chave: str, id_clique: str, msg_id: int, teclado) -> None:
    pendentes = _ler_pendentes()
    item = pendentes.pop(chave, None)
    if not item:
        tg.responder_clique(id_clique, "Essa oferta já foi decidida.")
        tg.fechar_botoes(msg_id, "Já decidida", teclado)
        return
    _gravar_pendentes(pendentes)
    if acao == "fn":
        tg.responder_clique(id_clique, "Descartada ❌")
        tg.fechar_botoes(msg_id, "❌ Não postada", teclado)
        return
    tg.fechar_botoes(msg_id, "⏳ Postando…", teclado)
    try:
        onde = _publicar(item["oferta"])
    except Exception as e:
        tg.responder_clique(id_clique, "Falhou ao postar")
        tg.fechar_botoes(msg_id, "⚠️ Falhou ao postar", teclado)
        _avisar(f"❌ Falhou ao postar no canal: {e}")
        return
    tg.responder_clique(id_clique, "Postado ✅")
    tg.fechar_botoes(msg_id, "✅ Postada", teclado)
    _avisar(f"✅ Postado: {onde}")
