"""Mercado Livre: o programa de afiliados não tem API pública. Como fazemos:

- Link: o mesmo gerador do portal (Linkbuilder) usa por trás o endereço `createLink`, que aceita a sessão logada da conta de
  afiliado. Segredos só no servidor: ML_COOKIE (o cabeçalho Cookie copiado do navegador logado) e ML_ETIQUETA (a etiqueta em uso).
- Preço/foto: a página para onde o meli.la leva (`/social/...`) abre sem login e traz nome, foto e o cartão de preço do produto
  (De, Por, "no Pix" e o valor em outros meios). Lemos a página do NOSSO link, então ela também confirma que o link funciona.
"""
import json
import os
import re
from urllib.parse import parse_qs, urlsplit

import requests

from ofertas.links import NAVEGADOR, seguir

BASE = "https://www.mercadolivre.com.br"
LINKBUILDER = BASE + "/afiliados/linkbuilder"
CREATE_LINK = BASE + "/affiliate-program/api/v2/affiliates/createLink"
_PRODUTO = re.compile(r"https://(?:www\.mercadolivre\.com\.br/[\w\-%.]+/(?:p/MLB\d+|up/MLBU\d+)|(?:produto|articulo)\.mercadolivre\.com\.br/MLB-?\d+[\w\-%]*)")


class SessaoExpirada(RuntimeError):
    pass


def _valor_br(s: str) -> float:
    return float(s.replace(".", "").replace(",", "."))


def _meta(html: str, prop: str) -> str | None:
    m = re.search(rf'<meta[^>]+(?:property|name)="{re.escape(prop)}"[^>]+content="([^"]*)"', html)
    return m.group(1) if m else None


def _blocos_preco(html: str):
    dec = json.JSONDecoder()
    for m in re.finditer(r'"type":"price","id":"price"[^{]*"price":', html):
        try:
            yield dec.raw_decode(html, m.end())[0]
        except ValueError:
            continue


def ler_pagina(html: str) -> dict:
    """Nome, foto, preços e link do produto a partir da página /social/ do meli.la (sem rede: recebe o HTML)."""
    import html as h
    og = h.unescape(_meta(html, "og:title") or "")
    m = re.search(r"^(.*?)\s+-\s+R\$\s*(\d[\d.]*(?:,\d{1,2})?)\s*$", og)   # "R$ 85" vem sem centavos
    if not m:
        raise ValueError("página do Mercado Livre sem nome/preço (o link leva a um produto?)")
    titulo, preco = m.group(1).strip(), _valor_br(m.group(2))
    foto = _meta(html, "og:image")
    if foto:
        foto = re.sub(r"-[A-Z]\.webp$", "-O.jpg", foto)   # o Telegram não aceita .webp como foto
    o = {"fonte": "mercadolivre", "titulo": titulo, "foto": foto, "preco": preco, "preco_original": None,
         "pix": False, "preco_outros": None, "loja": "Mercado Livre"}
    for b in _blocos_preco(html):
        if abs(float((b.get("current_price") or {}).get("value") or 0) - preco) > 0.005:
            continue
        anterior = float((b.get("previous_price") or {}).get("value") or 0)
        o["preco_original"] = anterior if anterior > preco else None
        parcelas = b.get("installments") or {}
        o["pix"] = "pix" in ((b.get("discount_label") or {}).get("text") or "").lower() or "outros meios" in (parcelas.get("text") or "")
        for v in parcelas.get("values") or []:
            if v.get("key") == "price_total" and "outros meios" in (parcelas.get("text") or ""):
                o["preco_outros"] = float(v["price"]["value"])
        break
    destaque = re.search(r'card-featured.{0,3000}?"url":"([^"]+)"', html, re.S)   # o cartão em destaque é o produto do link
    if destaque:
        o["link_produto"] = "https://" + destaque.group(1).replace("\\u002F", "/").split("?")[0].removeprefix("https://")
    else:   # sem o cartão: entre os links da página (há recomendados), o que mais combina com o título
        produtos = list(dict.fromkeys(_PRODUTO.findall(html)))
        palavras = set(_sem_acento(titulo).split())
        if produtos:
            o["link_produto"] = max(produtos, key=lambda p: len(palavras & set(_sem_acento(p).split())))
    return o


def _sem_acento(s: str) -> str:
    import unicodedata
    s = unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", s)


def _pagina(url: str) -> str:
    r = requests.get(url, timeout=30, headers={"User-Agent": NAVEGADOR, "Accept-Language": "pt-BR,pt;q=0.9"})
    r.raise_for_status()
    if "/gz/account-verification" in r.url or "/jms/" in r.url:
        raise RuntimeError("o Mercado Livre pediu verificação ao abrir a página do produto")
    return r.text


def url_produto(url: str) -> str:
    """Link de produto limpo (sem rastreio de outra pessoa). meli.la de terceiros: lê a página para achar o produto."""
    if not _PRODUTO.search(url):
        url = seguir(url)
    ir = parse_qs(urlsplit(url).query).get("go")   # a verificação anti-robô guarda o destino em ?go=
    if "/gz/" in url and ir:
        url = ir[0]
    if "/social/" in url:
        url = ler_pagina(_pagina(url)).get("link_produto") or ""
    m = _PRODUTO.search(url)
    if not m:
        raise ValueError("o link do Mercado Livre não leva a um produto")
    return m.group(0)


def _sessao() -> requests.Session:
    cookie, etiqueta = os.environ.get("ML_COOKIE"), os.environ.get("ML_ETIQUETA")
    if not (cookie and etiqueta):
        raise RuntimeError("Mercado Livre: faltam ML_COOKIE e ML_ETIQUETA no servidor")
    s = requests.Session()
    s.headers.update({"User-Agent": NAVEGADOR, "Cookie": cookie, "Accept-Language": "pt-BR,pt;q=0.9"})
    return s


def _csrf(s: requests.Session) -> str | None:
    r = s.get(LINKBUILDER, timeout=30)
    if "/login" in r.url or "/jms/" in r.url or r.status_code in (401, 403):
        raise SessaoExpirada("a sessão do Mercado Livre expirou: copie o Cookie de novo (ver README)")
    for padrao in (r'<meta\s+name="csrf-token"\s+content="([^"]+)"', r'"csrfToken"\s*:\s*"([^"]+)"', r'name="_csrf"\s+value="([^"]+)"'):
        m = re.search(padrao, r.text, re.I)
        if m:
            return m.group(1)
    m = re.search(r"(?:^|;\s*)_csrf=([^;]+)", s.headers["Cookie"])
    return m.group(1) if m else None


def gerar_link(url: str) -> str:
    """meli.la com a NOSSA etiqueta, pelo mesmo gerador do portal de afiliados."""
    s = _sessao()
    cabecalhos = {"Accept": "application/json", "Content-Type": "application/json", "Origin": BASE, "Referer": LINKBUILDER}
    csrf = _csrf(s)
    if csrf:
        cabecalhos["x-csrf-token"] = csrf
    r = s.post(CREATE_LINK, timeout=30, json={"urls": [url], "tag": os.environ["ML_ETIQUETA"]}, headers=cabecalhos)
    if r.status_code in (401, 403):
        raise SessaoExpirada("a sessão do Mercado Livre expirou: copie o Cookie de novo (ver README)")
    try:
        item = (r.json().get("urls") or [{}])[0]
    except ValueError:
        raise RuntimeError(f"Mercado Livre: resposta inesperada do gerador (HTTP {r.status_code})") from None
    link = item.get("short_url") or item.get("long_url")
    if not link:
        raise RuntimeError(f"Mercado Livre: o gerador não devolveu o link ({item.get('error') or r.status_code})")
    return link


def converter(url: str) -> dict:
    produto = url_produto(url)
    link = gerar_link(urlsplit(produto)._replace(query="", fragment="").geturl())
    o = ler_pagina(_pagina(link))
    o.update({"id": "mercadolivre:" + re.search(r"MLBU?-?\d+", produto).group(0).replace("-", ""),
              "link_produto": produto, "link_afiliado": link})
    return o
