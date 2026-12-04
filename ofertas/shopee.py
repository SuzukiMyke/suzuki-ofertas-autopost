"""Cliente mínimo da Shopee Affiliate Open API (GraphQL).

Credenciais vêm de variáveis de ambiente: SHOPEE_APP_ID e SHOPEE_SECRET.
"""
import hashlib
import json
import os
import re
import time

import requests

URL = "https://open-api.affiliate.shopee.com.br/graphql"

QUERY_OFERTAS = """
query ($keyword: String, $page: Int, $limit: Int, $sortType: Int) {
  productOfferV2(keyword: $keyword, page: $page, limit: $limit,
                 sortType: $sortType, listType: 0) {
    nodes {
      itemId productName imageUrl shopName
      price priceMin priceMax priceDiscountRate
      commissionRate commission sales ratingStar
      productLink offerLink
    }
    pageInfo { page limit hasNextPage }
  }
}
"""

QUERY_LINK = """
mutation ($url: String!, $subIds: [String]) {
  generateShortLink(input: {originUrl: $url, subIds: $subIds}) { shortLink }
}
"""


def assinar(app_id: str, secret: str, payload: str, timestamp: int) -> str:
    return hashlib.sha256(f"{app_id}{timestamp}{payload}{secret}".encode()).hexdigest()


def _chamar(query: str, variaveis: dict) -> dict:
    app_id, secret = os.environ["SHOPEE_APP_ID"], os.environ["SHOPEE_SECRET"]
    payload = json.dumps({"query": query, "variables": variaveis}, separators=(",", ":"))
    ts = int(time.time())
    auth = f"SHA256 Credential={app_id}, Timestamp={ts}, Signature={assinar(app_id, secret, payload, ts)}"
    r = requests.post(URL, data=payload, timeout=30,
                      headers={"Content-Type": "application/json", "Authorization": auth})
    r.raise_for_status()
    corpo = r.json()
    if corpo.get("errors"):
        raise RuntimeError(f"Shopee API: {corpo['errors']}")
    return corpo["data"]


def buscar_ofertas(keyword: str | None = None, paginas: int = 2, limite: int = 50,
                   sort_type: int = 2) -> list[dict]:
    """sort_type: 1 relevância, 2 mais vendidos, 3 preço desc, 4 preço asc, 5 comissão desc."""
    ofertas = []
    for pagina in range(1, paginas + 1):
        dados = _chamar(QUERY_OFERTAS, {"keyword": keyword, "page": pagina,
                                        "limit": limite, "sortType": sort_type})["productOfferV2"]
        ofertas += [normalizar(n) for n in dados["nodes"]]
        if not dados["pageInfo"]["hasNextPage"]:
            break
    return ofertas


def link_curto(url: str, sub_ids: list[str] | None = None) -> str:
    return _chamar(QUERY_LINK, {"url": url, "subIds": sub_ids or []})["generateShortLink"]["shortLink"]


def normalizar(n: dict) -> dict:
    """Formato comum às fontes (Shopee/Amazon). Preço sempre da API, em reais."""
    preco = float(n["price"])
    desconto = float(n.get("priceDiscountRate") or 0)  # em %
    return {
        "fonte": "shopee",
        "id": f"shopee:{n['itemId']}",
        "titulo": n["productName"],
        "foto": n["imageUrl"],
        "loja": n.get("shopName"),
        "preco": preco,
        "preco_original": round(preco / (1 - desconto / 100), 2) if 0 < desconto < 100 else None,
        "desconto_pct": desconto,
        "comissao_pct": float(n.get("commissionRate") or 0) * 100,
        "vendas": int(n.get("sales") or 0),
        "avaliacao": float(n.get("ratingStar") or 0),
        "link_produto": n["productLink"],
        "link_afiliado": n["offerLink"],
    }


QUERY_POR_ID = QUERY_OFERTAS.replace("$sortType: Int)", "$sortType: Int, $itemId: Int64)").replace(
    "sortType: $sortType,", "sortType: $sortType, itemId: $itemId,")


def buscar_por_id(item_id: str | int) -> dict | None:
    """Preço atual de um produto (formato normalizado), ou None se saiu do ar. Sempre vem da API."""
    dados = _chamar(QUERY_POR_ID, {"keyword": None, "page": 1, "limit": 5, "sortType": 1,
                                   "itemId": str(item_id).split(":")[-1]})["productOfferV2"]
    for n in dados["nodes"]:
        if str(n["itemId"]) == str(item_id).split(":")[-1]:
            return normalizar(n)
    return None


_IDS = (re.compile(r"-i\.(\d+)\.(\d+)"), re.compile(r"/product/(\d+)/(\d+)"),
        re.compile(r"shopee\.com\.br/[^/?#]+/(\d+)/(\d+)"))


def ids_do_link(url: str) -> tuple[str, str] | None:
    """(id da loja, id do produto) de um link de produto Shopee já aberto; None para cupom, loja, busca..."""
    for padrao in _IDS:
        m = padrao.search(url)
        if m:
            return m.group(1), m.group(2)
    return None


def converter(url: str) -> dict:
    """Link de outra pessoa (curto ou longo) -> produto com o NOSSO link. Preço e foto vêm da API."""
    from ofertas.links import seguir
    ids = ids_do_link(url) or ids_do_link(seguir(url))
    if not ids:
        raise ValueError("o link da Shopee não leva a um produto (cupom ou loja?)")
    o = buscar_por_id(ids[1])
    if o:
        return o
    # fora da vitrine de afiliados: dá para gerar o link, mas não há preço/foto oficiais para conferir
    link = link_curto(f"https://shopee.com.br/product/{ids[0]}/{ids[1]}", ["telegram"])
    return {"fonte": "shopee", "id": f"shopee:{ids[1]}", "titulo": None, "foto": None, "preco": None,
            "preco_original": None, "link_afiliado": link}
