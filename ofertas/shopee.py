"""Cliente mínimo da Shopee Affiliate Open API (GraphQL).

Credenciais vêm de variáveis de ambiente: SHOPEE_APP_ID e SHOPEE_SECRET.
"""
import hashlib
import json
import os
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
