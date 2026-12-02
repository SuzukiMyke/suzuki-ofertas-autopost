"""Roteiro falado do mini-listão. Só usa dados reais da oferta (nome, desconto, preço) e a frase 'para que serve' já filtrada (ofertas/usos.py).
Nunca inventa característica, medida nem promessa."""
import math

from artes.estilos import nome_exibicao


def teto_redondo(precos: list[float]) -> int:
    """Menor múltiplo de 10 acima do maior preço (o 'por menos de R$ X' do gancho tem de ser verdade)."""
    return int(math.floor(max(precos) / 10) * 10 + 10)


def gancho(ofertas: list[dict]) -> str:
    return f"{len(ofertas)} achados por menos de R$ {teto_redondo([o['preco'] for o in ofertas])}"


def fala_produto(o: dict) -> str:
    nome = nome_exibicao(o)
    if o.get("uso"):
        return f"{nome}, {o['uso']}."
    if o.get("desconto_pct", 0) >= 10:
        return f"{nome}, com {round(o['desconto_pct'])} por cento de desconto."
    return f"{nome}."


def fechamento(palavra: str) -> str:
    return f"Comente {palavra} que eu te mando os links."


def montar(ofertas: list[dict], palavra: str) -> list[tuple[str, str]]:
    """[(tipo, texto)]: 'gancho', 'produto' (um por oferta) e 'final'."""
    return [("gancho", gancho(ofertas))] + [("produto", fala_produto(o)) for o in ofertas] + [("final", fechamento(palavra))]
