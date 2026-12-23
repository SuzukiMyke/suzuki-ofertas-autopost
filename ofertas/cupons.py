"""Posts de cupom (pedido do dono, 05/12/2026): lista de cupons do Mercado Livre, cupons da Shopee e aviso de cupom esgotado.

Os canais de origem publicam um post só de cupons. Aqui o post vira o do dono: a imagem dele, o texto dele e o link da lista
DELE (os links "Válido na lista" dos outros afiliados abrem o perfil social e a lista DO OUTRO, com a tag dele: não dá para
converter, então saem todos e fica um link só no fim, como o dono fazia na mão).
Tudo aqui é texto puro, sem rede: quem publica é ofertas/encaminhar.py.
"""
import json
import os
import re
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LISTA_ML = os.environ.get("ML_LISTA_LINK", "https://mercadolivre.com/sec/2mcy6vv")   # a lista do dono no perfil social do ML
IMAGEM_ML = RAIZ / "brand" / "cupom-mercado-livre.jpg"                                 # arte "Mercado Livre Cupons" do canal dele
IMAGEM_SHOPEE = RAIZ / "brand" / "cupom-shopee.jpg"                                     # arte "Shopee Cupons" mandada pelo dono
IMAGEM_ML_ESGOTADO = RAIZ / "brand" / "cupom-ml-esgotado.jpg"                           # arte "cupom esgotado" do ML, do dono
SHOPEE_RESGATE = (os.environ.get("SHOPEE_RESGATE_1", "https://s.shopee.com.br/7puBpCvenu"),    # página de cupons da Shopee
                  os.environ.get("SHOPEE_RESGATE_2", "https://s.shopee.com.br/9pgI6u5PzR"))    # espaço tecnologia
TEMPO_REPETIR = 24 * 3600      # cupom já postado nas últimas 24 h não entra de novo
TEMPO_ESGOTADO = 7 * 86400     # só avisa "esgotado" de cupom que o canal postou na última semana
TEMPO_ESGOTADO_PRODUTO = 24 * 3600   # depois do aviso de esgotado, post de produto com esse cupom é recusado por 24 h (dono, 11/12/2026)

_CODIGO = re.compile(r"(?<![A-Za-z0-9])(?=[A-Z0-9]*[A-Z])[A-Z0-9]{4,20}(?![A-Za-z0-9])")
_REGRA = re.compile(r"(?i)(\d{1,3}\s*%\s*OFF|R\$\s*\d[\d.,]*\s*OFF)")
_PALAVRA_CUPOM = re.compile(r"(?i)cupo[mn]s?|c[oó]digo")
_PRODUTO = re.compile(r"(?i)^\W*(de|por)\s+R\$|\b[àa] vista\b|\bem at[ée] \d+\s*x\b|\bno pix\b|🛒")
_DO_ML = re.compile(r"(?i)mercado\s*livre|mercadolivre|meli\b|\bML\b")   # lista de cupom só vale se for do Mercado Livre (não Magalu, Amazon, KaBuM...)
_ESGOTADO = re.compile(r"(?i)esgotad|acabou|acabaram|encerrad|expirou|expiraram|finalizad")


def e_produto(texto: str) -> bool:
    """Post de produto (preço, à vista, Pix, parcelas): não é post só de cupons."""
    return any(_PRODUTO.search(l) for l in (texto or "").splitlines())


def _limpar_regra(regra: str) -> str:
    r = re.sub(r"[⚠️🏷️🎟️🔗👉➡️•\-–]+", " ", regra)
    r = re.sub(r"(?i)\b(use|uso|aplique)\b.*$", "", r)       # "...Use o cupom" que veio na mesma linha
    r = re.sub(r"\s+", " ", r).strip(" ,;:.")
    return r


def cupons_ml(texto: str) -> list[dict]:
    """Cupons de um post-lista: [{"regra": "10% OFF acima de R$ 199, limite R$ 150 OFF", "codigo": "PROMOTECHCASA"}].
    Entende "regra: CÓDIGO" na mesma linha e "regra" numa linha com "Use o cupom: CÓDIGO" na seguinte. Código sempre igual ao do post."""
    if not texto or e_produto(texto) or not _DO_ML.search(texto):
        return []
    linhas = [l.strip() for l in texto.splitlines()]
    achados, vistos = [], set()
    for i, l in enumerate(linhas):
        if not _REGRA.search(l) or "http" in l:
            continue
        codigo, regra = None, l
        m = re.search(r":\s*(" + _CODIGO.pattern + r")\W*$", l)
        if m:
            codigo, regra = m.group(1), l[:m.start()]
        else:
            for prox in linhas[i + 1:i + 3]:
                k = _PALAVRA_CUPOM.search(prox)
                if k:
                    c = _CODIGO.search(prox[k.end():])
                    if c:
                        codigo = c.group(0)
                    break
        if codigo and codigo not in vistos:
            vistos.add(codigo)
            achados.append({"regra": _limpar_regra(regra), "codigo": codigo})
    return achados


def texto_lista_ml(cupons: list[dict]) -> str:
    titulo = "🚨 Cupons Mercado Livre em Selecionados" if len(cupons) > 1 else "🚨 Cupom Mercado Livre em Selecionados"
    corpo = "\n\n".join(f"🏷 {c['regra']}: {c['codigo']}" for c in cupons)
    return f"{titulo}\n\n{corpo}\n\nAtive no link abaixo > menu cupons > inserir código\n{LISTA_ML}"


def codigos_esgotados(texto: str) -> list[str]:
    """Códigos de um post "❌ CUPOM MELIF6 ESGOTADO ❌" (e variações). Só vale post curto e sem preço de produto."""
    if not texto or len(texto) > 500 or e_produto(texto) or not _ESGOTADO.search(texto):
        return []
    saida = []
    for linha in texto.splitlines():
        k = _PALAVRA_CUPOM.search(linha)
        if k and _ESGOTADO.search(linha):
            saida += [c for c in _CODIGO.findall(linha[:k.start()] + " " + linha[k.end():])
                      if c not in saida and not _ESGOTADO.search(c) and not _PALAVRA_CUPOM.fullmatch(c)]
    return saida


def texto_esgotado(codigos) -> str:
    """Um código ou vários (avisos que chegam juntos viram um post só, dono 06/12/2026)."""
    if isinstance(codigos, str):
        codigos = [codigos]
    fim = "\n\nParabéns a quem aproveitou 👏\n🛎 Ative as notificações do canal para não perder os próximos"
    if len(codigos) == 1:
        return f"❌ CUPOM {codigos[0]} ESGOTADO ❌" + fim
    return f"❌ CUPONS {', '.join(codigos[:-1])} e {codigos[-1]} ESGOTADOS ❌" + fim


def texto_cupons_shopee(texto_origem: str) -> str:
    """Post de cupons da Shopee: guarda só as linhas de regra do post original (sem links) e põe os links de resgate do dono."""
    regras = []
    for l in (texto_origem or "").splitlines():
        l = l.strip()
        if l and "http" not in l and re.search(r"(?i)\d\s*%|R\$|\bOFF\b", l) and len(l) <= 140 and l not in regras:
            regras.append(re.sub(r"\s+", " ", l))
    titulo = "🏷️ Cupons Shopee renovados" if re.search(r"(?i)renovad", texto_origem or "") else "🏷️ Novos cupons Shopee"
    corpo = ("\n".join(regras[:6]) + "\n\n") if regras else "\n"
    return f"{titulo}\n{corpo}Resgate os cupons aqui:\n" + "\n".join(SHOPEE_RESGATE)


def texto_resgate_shopee() -> str:
    """Linhas que o dono põe em todo post de produto da Shopee, antes do link do produto."""
    return "🏷️ Resgate todos os cupons disponíveis antes de comprar:\n" + "\n".join(SHOPEE_RESGATE)


# ---------- registro dos cupons que o canal postou (repetição e "esgotado") ----------
def _arquivo() -> Path:
    return Path(os.environ.get("CUPONS_ARQ", str(Path.home() / ".suzuki-cupons.json")))


def _ler() -> dict:
    try:
        return json.loads(_arquivo().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _gravar(d: dict) -> None:
    agora = time.time()
    d = {k: v for k, v in d.items() if agora - v.get("ts", 0) < 30 * 86400}
    _arquivo().write_text(json.dumps(d), encoding="utf-8")


def so_novos(cupons: list[dict]) -> list[dict]:
    """Tira os cupons já postados nas últimas 24 h (e os que já foram marcados como esgotados na última semana)."""
    d, agora = _ler(), time.time()
    return [c for c in cupons if not (d.get(c["codigo"]) and agora - d[c["codigo"]]["ts"] < TEMPO_REPETIR)
            and not (d.get(c["codigo"], {}).get("esgotado") and agora - d[c["codigo"]]["ts"] < TEMPO_ESGOTADO)]


def registrar(codigos: list[str], msg_id: int | None, loja: str | None = None) -> None:
    d = _ler()
    for c in codigos:
        d[c] = {"ts": time.time(), "msg_id": msg_id, "esgotado": False, "loja": loja}
    _gravar(d)


def so_do_ml(codigos: list[str], registros: list[dict], textos: list[str]) -> bool:
    """Todos os cupons avisados são do Mercado Livre? Vale a loja anotada no registro; sem ela (registro antigo), o "MELI"
    no código ou o aviso citar o Mercado Livre."""
    citado = any(_DO_ML.search(t or "") for t in textos)
    return bool(codigos) and all(r["loja"] == "mercadolivre" if r.get("loja") else citado or "MELI" in c
                                 for c, r in zip(codigos, registros))


def postagem_do_cupom(codigo: str) -> dict | None:
    """O registro do cupom, se o canal o postou na última semana e ainda não avisou que esgotou."""
    v = _ler().get(codigo)
    if v and time.time() - v["ts"] < TEMPO_ESGOTADO and not v.get("esgotado"):
        return v
    return None


def marcar_esgotado(codigo: str, mesmo_sem_post: bool = False) -> None:
    """Marca o cupom como esgotado. `mesmo_sem_post`: vale também para cupom que o canal nunca postou (um canal de origem avisou
    que acabou: os posts de outros canais que ainda usam o cupom são recusados, dono 11/12/2026)."""
    d = _ler()
    if codigo not in d and mesmo_sem_post:
        d[codigo] = {"ts": time.time(), "msg_id": None, "esgotado": True}
    if codigo in d:
        d[codigo]["esgotado"] = True
        d[codigo]["ts"] = time.time()
        _gravar(d)


def situacao(codigo: str) -> str:
    """Para o log do aviso de esgotado: 'aviso repetido' (já estava marcado), 'nunca postado' (sem registro) ou 'registro velho'."""
    v = _ler().get(codigo)
    if not v:
        return "nunca postado"
    return "aviso repetido" if v.get("esgotado") else "registro velho"


def esgotados_no_texto(texto: str) -> list[str]:
    """Cupons citados no post que já foram avisados como esgotados (nas últimas 24 h)."""
    d, agora = _ler(), time.time()
    return [c for c in codigos_do_texto(texto)
            if d.get(c, {}).get("esgotado") and agora - d[c]["ts"] < TEMPO_ESGOTADO_PRODUTO]


def codigos_do_texto(texto: str) -> list[str]:
    """Códigos escritos numa linha de cupom (para registrar os cupons dos posts de produto)."""
    saida = []
    for linha in (texto or "").splitlines():
        k = _PALAVRA_CUPOM.search(linha)
        if k:
            saida += [c for c in _CODIGO.findall(linha[k.end():]) if c not in saida]
    return saida
