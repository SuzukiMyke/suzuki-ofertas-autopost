"""Ranking simples + histórico anti-repetição (14 dias)."""
import json
import math
import re
import unicodedata
from datetime import date, timedelta
from pathlib import Path

HISTORICO = Path("historico.json")
DIAS_SEM_REPETIR = 14
SIMILARIDADE_MIN = 0.6  # proporção de palavras em comum para considerar o mesmo produto

# Suplementos e produtos de saúde pedem alegações que não podemos garantir: ficam de fora.
PALAVRAS_SAUDE = {
    "creatina", "whey", "suplemento", "colageno", "vitamina", "vitaminas", "termogenico",
    "proteina", "pretreino", "bcaa", "glutamina", "hipercalorico", "omega", "melatonina",
    "probiotico", "emagrecedor", "emagrecimento", "capsulas", "gomas", "medicamento",
    "remedio", "fitoterapico", "cafeina", "magnesio", "zinco", "ashwagandha",
}


def nota(o: dict) -> float:
    return (
        o["desconto_pct"] * 1.0                      # desconto pesa mais
        + o["comissao_pct"] * 2.0                    # comissão
        + math.log10(o["vendas"] + 1) * 5            # prova social
        + max(o["avaliacao"] - 4, 0) * 10            # só premia avaliação boa
        + (5 if 10 <= o["preco"] <= 150 else 0)      # faixa de preço de impulso
    )


def _palavras(titulo: str) -> set[str]:
    sem_acento = unicodedata.normalize("NFKD", titulo.lower()).encode("ascii", "ignore").decode()
    return set(re.findall(r"[a-z0-9]+", sem_acento))


def e_saude(o: dict) -> bool:
    palavras = _palavras(o["titulo"])
    return bool(palavras & PALAVRAS_SAUDE)


def _mesmo_produto(a: dict, b: dict) -> bool:
    pa, pb = _palavras(a["titulo"]), _palavras(b["titulo"])
    return len(pa & pb) / min(len(pa), len(pb)) >= SIMILARIDADE_MIN


def agrupar_repetidos(ofertas: list[dict]) -> list[dict]:
    """Anúncios parecidos do mesmo produto: fica o de maior comissão (empate: o mais barato)."""
    escolhidos: list[dict] = []
    for o in sorted(ofertas, key=lambda x: (-x["comissao_pct"], x["preco"])):
        if not any(_mesmo_produto(o, e) for e in escolhidos):
            escolhidos.append(o)
    return escolhidos


def carregar_historico(caminho: Path = HISTORICO) -> dict:
    return json.loads(caminho.read_text()) if caminho.exists() else {}


def filtrar_e_ranquear(ofertas: list[dict], historico: dict, hoje: date | None = None,
                       min_avaliacao: float = 4.5, min_desconto: float = 10) -> list[dict]:
    hoje = hoje or date.today()
    corte = hoje - timedelta(days=DIAS_SEM_REPETIR)
    boas = [
        o for o in ofertas
        if o["avaliacao"] >= min_avaliacao and o["desconto_pct"] >= min_desconto
        and o["foto"] and o["link_afiliado"] and not e_saude(o)
        and date.fromisoformat(historico.get(o["id"], "1970-01-01")) < corte
    ]
    return sorted(agrupar_repetidos(boas), key=nota, reverse=True)


def registrar(escolhidas: list[dict], historico: dict, caminho: Path = HISTORICO,
              hoje: date | None = None) -> None:
    for o in escolhidas:
        historico[o["id"]] = (hoje or date.today()).isoformat()
    caminho.write_text(json.dumps(historico, indent=1, ensure_ascii=False))
