"""Ranking simples + histórico anti-repetição (14 dias)."""
import json
import math
from datetime import date, timedelta
from pathlib import Path

HISTORICO = Path("historico.json")
DIAS_SEM_REPETIR = 14


def nota(o: dict) -> float:
    return (
        o["desconto_pct"] * 1.0                      # desconto pesa mais
        + o["comissao_pct"] * 2.0                    # comissão
        + math.log10(o["vendas"] + 1) * 5            # prova social
        + max(o["avaliacao"] - 4, 0) * 10            # só premia avaliação boa
        + (5 if 10 <= o["preco"] <= 150 else 0)      # faixa de preço de impulso
    )


def carregar_historico(caminho: Path = HISTORICO) -> dict:
    return json.loads(caminho.read_text()) if caminho.exists() else {}


def filtrar_e_ranquear(ofertas: list[dict], historico: dict, hoje: date | None = None,
                       min_avaliacao: float = 4.5, min_desconto: float = 10) -> list[dict]:
    hoje = hoje or date.today()
    corte = hoje - timedelta(days=DIAS_SEM_REPETIR)
    boas = [
        o for o in ofertas
        if o["avaliacao"] >= min_avaliacao and o["desconto_pct"] >= min_desconto
        and o["foto"] and o["link_afiliado"]
        and date.fromisoformat(historico.get(o["id"], "1970-01-01")) < corte
    ]
    return sorted(boas, key=nota, reverse=True)


def registrar(escolhidas: list[dict], historico: dict, caminho: Path = HISTORICO,
              hoje: date | None = None) -> None:
    for o in escolhidas:
        historico[o["id"]] = (hoje or date.today()).isoformat()
    caminho.write_text(json.dumps(historico, indent=1, ensure_ascii=False))
