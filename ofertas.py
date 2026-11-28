"""Etapa 1: busca ofertas na Shopee, ranqueia e grava ofertas/AAAA-MM-DD.json.

Uso: python3 ofertas.py [--top 10] [--preco-max 150]
"""
import argparse
import json
import math
from datetime import date, datetime, timedelta
from pathlib import Path

from fontes import shopee

RAIZ = Path(__file__).parent
HISTORICO = RAIZ / "historico.json"
DIAS_SEM_REPETIR = 14
MIN_VENDAS = 50
MIN_NOTA = 4.5
MIN_DESCONTO = 10  # %


def _carregar_historico():
    if HISTORICO.exists():
        return json.loads(HISTORICO.read_text())
    return {}


def _recentes(historico):
    corte = date.today() - timedelta(days=DIAS_SEM_REPETIR)
    return {k for k, v in historico.items() if date.fromisoformat(v) > corte}


def _normalizar(n):
    preco = float(n["price"])
    desc = int(n.get("priceDiscountRate") or 0)
    return {
        "id": str(n["itemId"]),
        "titulo": n["productName"].strip(),
        "foto": n["imageUrl"],
        "preco": round(preco, 2),
        "preco_a_partir_de": n["priceMin"] != n["priceMax"],
        "preco_original": round(preco / (1 - desc / 100), 2) if 0 < desc < 100 else None,
        "desconto_pct": desc,
        "comissao_pct": round(float(n["commissionRate"]) * 100, 1),
        "vendas": int(n.get("sales") or 0),
        "nota": float(n.get("ratingStar") or 0),
        "loja": n["shopName"],
        "link_afiliado": n["offerLink"],
        "link_produto": n["productLink"],
    }


def _pontuar(o):
    # desconto (até 50%), comissão (até 20%), nota (4.5-5), vendas (log até 10 mil)
    return round(
        0.35 * min(o["desconto_pct"], 50) / 50
        + 0.25 * min(o["comissao_pct"], 20) / 20
        + 0.15 * max(o["nota"] - 4.5, 0) / 0.5
        + 0.25 * min(math.log10(max(o["vendas"], 1)) / 4, 1),
        4,
    )


def coletar(preco_max):
    vistos = {}
    # vendas, comissão e relevância, 2 páginas cada
    for ordenar in (2, 5, 1):
        for pagina in (1, 2):
            for n in shopee.buscar_ofertas(pagina=pagina, limite=50, ordenar=ordenar):
                vistos[str(n["itemId"])] = n
    ofertas = [_normalizar(n) for n in vistos.values()]
    return [
        o for o in ofertas
        if o["preco"] <= preco_max
        and o["desconto_pct"] >= MIN_DESCONTO
        and o["vendas"] >= MIN_VENDAS
        and o["nota"] >= MIN_NOTA
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--preco-max", type=float, default=150)
    args = ap.parse_args()

    historico = _carregar_historico()
    recentes = _recentes(historico)
    candidatas = [o for o in coletar(args.preco_max) if o["id"] not in recentes]
    for o in candidatas:
        o["pontuacao"] = _pontuar(o)
    candidatas.sort(key=lambda o: o["pontuacao"], reverse=True)
    escolhidas = candidatas[: args.top]

    saida = {
        "gerado_em": datetime.now().isoformat(timespec="seconds"),
        "fonte": "shopee",
        "aviso": "Preço sujeito a alteração",
        "ofertas": escolhidas,
    }
    destino = RAIZ / "ofertas" / f"{date.today().isoformat()}.json"
    destino.parent.mkdir(exist_ok=True)
    destino.write_text(json.dumps(saida, ensure_ascii=False, indent=2))

    # Só marca como "usada" quando alguém de fato postar (Etapa 3); aqui só lista.
    print(f"{len(candidatas)} candidatas, {len(escolhidas)} gravadas em {destino.relative_to(RAIZ)}")
    for o in escolhidas:
        orig = f" (de R$ {o['preco_original']:.2f})" if o["preco_original"] else ""
        print(f"{o['pontuacao']:.2f} | R$ {o['preco']:.2f}{orig} -{o['desconto_pct']}% | "
              f"com {o['comissao_pct']}% | {o['vendas']} vend | {o['nota']}★ | {o['titulo'][:55]}")


if __name__ == "__main__":
    main()
