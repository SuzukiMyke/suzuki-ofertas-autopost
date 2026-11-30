"""Ofertas da Awin (catálogos de produtos das lojas em que o dono já foi aprovado).

Segredo só por variável de ambiente (nunca no código/git/log): AWIN_FEED_KEY = chave dos "Product Feeds" da Awin
(Ferramentas > Crie um Feed; é a parte depois de /apikey/ no link da lista de feeds).
O link de afiliado já vem pronto no catálogo (aw_deep_link). Preço e foto vêm do catálogo da própria loja.
Atenção: o catálogo atualiza no máximo 1x por dia: o aviso "Preço sujeito a alteração" é obrigatório.
"""
import csv
import gzip
import io
import os
import sys
from datetime import date, datetime, timedelta

import requests

BASE = "https://productdata.awin.com/datafeed"
# Lojas liberadas (aprovadas pelo dono e com catálogo disponível). Ficam de fora:
#   Fut Fanatics (catálogo parado desde 15/05/2026), Reserva e Decathlon (sem catálogo na Awin),
#   Nike (regras do programa pedem cuidado com foto/logo: só depois de confirmar com a Awin/Nike).
LOJAS = ["Kabum BR", "LG BR", "Polishop BR", "Mizuno BR", "adidas BR"]
DIAS_CATALOGO_MAX = 3      # catálogo mais velho que isso é ignorado (preço não é confiável)
DESCONTO_MIN = 15          # abaixo disso não é oferta que chame atenção
COLUNAS = ("aw_product_id,merchant_product_id,product_name,aw_deep_link,merchant_image_url,aw_image_url,large_image,"
           "search_price,rrp_price,product_price_old,store_price,currency,in_stock,merchant_name,brand_name,"
           "merchant_category")


def _chave() -> str:
    return os.environ["AWIN_FEED_KEY"]


def _get(url: str) -> bytes:
    try:
        r = requests.get(url, timeout=180)
    except requests.RequestException as e:  # a mensagem da biblioteca traz a URL com a chave: nunca repassar
        raise RuntimeError(f"Awin: falha de rede ({type(e).__name__})") from None
    if r.status_code != 200:
        raise RuntimeError(f"Awin: HTTP {r.status_code}")
    return r.content


def _csv(dados: bytes) -> list[dict]:
    if dados[:2] == b"\x1f\x8b":
        dados = gzip.decompress(dados)
    return list(csv.DictReader(io.StringIO(dados.decode("utf-8-sig", errors="replace"))))


def listar_feeds(lojas: list[str] | None = None, hoje: date | None = None) -> list[dict]:
    """Feeds ativos das lojas pedidas, só os atualizados há poucos dias. Devolve [{fid, loja, produtos, atualizado}]."""
    hoje = hoje or date.today()
    lojas = [l.lower() for l in (lojas or LOJAS)]
    saida = []
    for linha in _csv(_get(f"{BASE}/list/apikey/{_chave()}/")):
        nome = (linha.get("Advertiser Name") or "").strip()
        if nome.lower() not in lojas or (linha.get("Membership Status") or "active").lower() != "active":
            continue
        try:
            atualizado = datetime.strptime((linha.get("Last Imported") or "")[:10], "%Y-%m-%d").date()
        except ValueError:
            continue
        if hoje - atualizado > timedelta(days=DIAS_CATALOGO_MAX):
            continue
        saida.append({"fid": linha["Feed ID"], "loja": nome, "atualizado": atualizado.isoformat(),
                      "produtos": int(linha.get("No of products") or 0)})
    return saida


def baixar_feed(fid: str) -> list[dict]:
    url = (f"{BASE}/download/apikey/{_chave()}/language/pt/fid/{fid}/columns/{COLUNAS}/format/csv/"
           "delimiter/%2C/compression/gzip/adultcontent/0/")
    return _csv(_get(url))


def _num(v) -> float:
    try:
        return float(str(v).replace(",", ".")) if v not in (None, "") else 0.0
    except ValueError:
        return 0.0


def normalizar(linha: dict, loja: str) -> dict | None:
    """Formato comum às fontes. None se faltar o essencial (preço, foto, link) ou estiver sem estoque."""
    preco = _num(linha.get("search_price") or linha.get("store_price"))
    antigo = max(_num(linha.get("rrp_price")), _num(linha.get("product_price_old")))
    foto = linha.get("large_image") or linha.get("merchant_image_url") or linha.get("aw_image_url")
    link = linha.get("aw_deep_link")
    if linha.get("in_stock") not in (None, "", "1", "true", "True") or preco <= 0 or not foto or not link:
        return None
    desconto = round((antigo - preco) / antigo * 100, 1) if antigo > preco else 0.0
    pid = linha.get("merchant_product_id") or linha.get("aw_product_id")
    return {
        "fonte": "awin", "id": f"awin:{loja}:{pid}", "titulo": (linha.get("product_name") or "").strip(),
        "foto": foto, "loja": loja, "marca": linha.get("brand_name") or loja,
        "preco": preco, "preco_original": antigo if antigo > preco else None, "desconto_pct": desconto,
        "comissao_pct": 0.0, "vendas": 0, "avaliacao": 0.0,   # o catálogo não traz esses dados
        "link_produto": link, "link_afiliado": link,
    }


def escolher_ofertas(ofertas: list[dict], historico: dict, por_loja: int = 3, hoje: date | None = None) -> list[dict]:
    """Só com desconto de verdade, sem repetir produto recente, no máximo `por_loja` por loja (para misturar marcas)."""
    from ofertas.ranking import DIAS_SEM_REPETIR, agrupar_repetidos
    corte = (hoje or date.today()) - timedelta(days=DIAS_SEM_REPETIR)
    boas = [o for o in ofertas if o["desconto_pct"] >= DESCONTO_MIN and o["titulo"]
            and date.fromisoformat(historico.get(o["id"], "1970-01-01")) < corte]
    contagem: dict[str, int] = {}
    saida = []
    for o in sorted(agrupar_repetidos(boas), key=lambda x: -x["desconto_pct"]):
        if contagem.get(o["loja"], 0) < por_loja:
            contagem[o["loja"]] = contagem.get(o["loja"], 0) + 1
            saida.append(o)
    return saida


def buscar_ofertas(lojas: list[str] | None = None) -> list[dict]:
    todas = []
    for f in listar_feeds(lojas):
        todas += [o for o in (normalizar(l, f["loja"]) for l in baixar_feed(f["fid"])) if o]
    return todas


if __name__ == "__main__":  # python -m ofertas.awin  -> mostra o que a Awin entregaria (não posta nada)
    feeds = listar_feeds()
    print("feeds:", [(f["loja"], f["produtos"], f["atualizado"]) for f in feeds])
    achadas = escolher_ofertas(buscar_ofertas(), {})
    for o in achadas[:12]:
        print(f"{o['loja']:<12} -{o['desconto_pct']:>4.0f}%  R$ {o['preco']:>8.2f}  {o['titulo'][:60]}")
    sys.exit(0 if achadas else "nenhuma oferta com desconto")
