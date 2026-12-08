"""AliExpress (afiliados): troca o link do post pelo NOSSO e traz título e foto oficiais pela API de afiliados.

Pedido do dono em 07/12/2026. Chaves no ~/.suzuki.env: ALIEXPRESS_APP_KEY, ALIEXPRESS_APP_SECRET, ALIEXPRESS_TRACKING_ID.
O preço da API não inclui cupom/preço do app, então, como nas outras lojas sem como conferir (Awin, Magalu), vale o preço do
post (`preco` fica None -> `confia_no_post`). Sem chaves ou com a API fora do ar: erro claro, o post não sai com link de outro.
"""
import hashlib
import hmac
import os
import re
import time
from urllib.parse import parse_qs, urlsplit

import requests

API = "https://api-sg.aliexpress.com/sync"
_ITEM = re.compile(r"/item/(?:[^/]*?/)?(\d{8,})\.html|/(?:i|item)/(\d{8,})")


def configurada() -> bool:
    return all(os.environ.get(v) for v in ("ALIEXPRESS_APP_KEY", "ALIEXPRESS_APP_SECRET", "ALIEXPRESS_TRACKING_ID"))


def _assinar(params: dict, segredo: str) -> str:
    base = "".join(f"{k}{params[k]}" for k in sorted(params))
    return hmac.new(segredo.encode(), base.encode(), hashlib.sha256).hexdigest().upper()


def _chamar(metodo: str, extra: dict) -> dict:
    if not configurada():
        raise RuntimeError("AliExpress: faltam ALIEXPRESS_APP_KEY, ALIEXPRESS_APP_SECRET e ALIEXPRESS_TRACKING_ID no servidor")
    params = {"app_key": os.environ["ALIEXPRESS_APP_KEY"], "timestamp": str(int(time.time() * 1000)), "sign_method": "sha256",
              "method": metodo, **extra}
    params["sign"] = _assinar(params, os.environ["ALIEXPRESS_APP_SECRET"])
    try:
        r = requests.post(API, data=params, timeout=20)
        r.raise_for_status()
        corpo = r.json()
    except (requests.RequestException, ValueError) as e:   # só o tipo: a mensagem da biblioteca pode trazer a URL com a chave
        raise RuntimeError(f"AliExpress: falha na API ({type(e).__name__})") from None
    if "error_response" in corpo:
        e = corpo["error_response"]
        raise RuntimeError(f"AliExpress: a API recusou ({e.get('code')}: {e.get('msg') or e.get('sub_msg')})")
    return corpo


def id_do_produto(url: str) -> str | None:
    m = _ITEM.search(urlsplit(url).path)
    if m:
        return m.group(1) or m.group(2)
    q = parse_qs(urlsplit(url).query)
    for chave in ("productIds", "productId", "itemId"):
        if q.get(chave) and q[chave][0].isdigit():
            return q[chave][0]
    return None


def _produto_da_cadeia(url: str) -> tuple[str, str]:
    """(id, endereço limpo do produto): abre o link curto de outro afiliado (s.click.aliexpress.com) até a página do produto."""
    from ofertas.links import cadeia
    for u in reversed(cadeia(url)):
        pid = id_do_produto(u)
        if pid:
            return pid, f"https://pt.aliexpress.com/item/{pid}.html"
    raise ValueError("o link do AliExpress não leva a um produto")


def _link_de_afiliado(endereco: str) -> str:
    corpo = _chamar("aliexpress.affiliate.link.generate",
                    {"promotion_link_type": "0", "source_values": endereco, "tracking_id": os.environ["ALIEXPRESS_TRACKING_ID"]})
    try:
        links = corpo["aliexpress_affiliate_link_generate_response"]["resp_result"]["result"]["promotion_links"]["promotion_link"]
        link = links[0]["promotion_link"]
    except (KeyError, IndexError, TypeError):
        raise RuntimeError("AliExpress: a API não devolveu o link de afiliado") from None
    return link


def _detalhes(pid: str) -> dict:
    """Título e foto oficiais (BRL, português). Falhou: {} e o post segue com o título do texto."""
    try:
        corpo = _chamar("aliexpress.affiliate.productdetail.get", {
            "product_ids": pid, "tracking_id": os.environ["ALIEXPRESS_TRACKING_ID"], "target_currency": "BRL",
            "target_language": "PT", "country": "BR",
            "fields": "product_id,product_title,product_main_image_url"})
        return corpo["aliexpress_affiliate_productdetail_get_response"]["resp_result"]["result"]["products"]["product"][0]
    except (RuntimeError, KeyError, IndexError, TypeError):
        return {}


def converter(url: str) -> dict:
    pid, endereco = _produto_da_cadeia(url)
    link = _link_de_afiliado(endereco)
    d = _detalhes(pid)
    return {"fonte": "aliexpress", "id": f"aliexpress:{pid}", "titulo": d.get("product_title"), "foto": d.get("product_main_image_url"),
            "preco": None, "preco_original": None, "pix": False, "preco_outros": None, "loja": "AliExpress",
            "link_afiliado": link, "confia_no_post": True}
