"""Cliente mínimo da Shopee Affiliate Open API (GraphQL).

Credenciais: variáveis de ambiente SHOPEE_APP_ID e SHOPEE_SECRET.
Assinatura: SHA256(AppId + Timestamp + Payload + Secret).
"""
import hashlib
import json
import os
import time

import requests

URL = "https://open-api.affiliate.shopee.com.br/graphql"

QUERY_OFERTAS = """
query ($page: Int, $limit: Int, $sortType: Int, $keyword: String) {
  productOfferV2(page: $page, limit: $limit, sortType: $sortType, keyword: $keyword) {
    nodes {
      itemId shopId productName imageUrl
      price priceMin priceMax priceDiscountRate
      commissionRate sales ratingStar shopName
      productLink offerLink
    }
    pageInfo { page limit hasNextPage }
  }
}
"""

QUERY_LINK = """
mutation ($input: ShortLinkInput!) {
  generateShortLink(input: $input) { shortLink }
}
"""


def _chamar(query, variaveis=None):
    app_id = os.environ["SHOPEE_APP_ID"]
    secret = os.environ["SHOPEE_SECRET"]
    payload = json.dumps({"query": query, "variables": variaveis or {}},
                         separators=(",", ":"))
    ts = str(int(time.time()))
    assinatura = hashlib.sha256((app_id + ts + payload + secret).encode()).hexdigest()
    r = requests.post(
        URL,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"SHA256 Credential={app_id}, Timestamp={ts}, Signature={assinatura}",
        },
        timeout=30,
    )
    r.raise_for_status()
    dados = r.json()
    if dados.get("errors"):
        raise RuntimeError(dados["errors"])
    return dados["data"]


def buscar_ofertas(pagina=1, limite=50, ordenar=2, palavra_chave=None):
    """sortType: 1=relevância, 2=mais vendidos, 3=preço desc, 4=preço asc, 5=comissão desc."""
    vars_ = {"page": pagina, "limit": limite, "sortType": ordenar}
    if palavra_chave:
        vars_["keyword"] = palavra_chave
    return _chamar(QUERY_OFERTAS, vars_)["productOfferV2"]["nodes"]


def link_curto(url_produto, sub_id="instagram"):
    d = _chamar(QUERY_LINK, {"input": {"originUrl": url_produto, "subIds": [sub_id]}})
    return d["generateShortLink"]["shortLink"]
