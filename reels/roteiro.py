"""Roteiro falado do mini-listão. Só usa dados reais da oferta (nome, desconto, preço) e a frase 'para que serve' já filtrada (ofertas/usos.py).
Nunca inventa característica, medida nem promessa."""
import math

from artes.estilos import nome_exibicao


def teto_redondo(precos: list[float]) -> int:
    """Menor múltiplo de 10 acima do maior preço (o 'por menos de R$ X' do gancho tem de ser verdade)."""
    return int(math.floor(max(precos) / 10) * 10 + 10)


TETO_PRODUTO = 100.0   # cada produto de um listão de "achados" custa até isso (R$)
RAZAO_MAX = 5.0        # o mais caro não passa de 5x o mais barato: o "por menos de R$ X" tem de fazer sentido para TODOS


def problemas_listao(ofertas: list[dict]) -> list[str]:
    """Motivos pelos quais este conjunto NÃO serve para um listão de achados (lista vazia = pode usar).
    Caso real (02/12/2026): 2 produtos baratos + 1 celular de R$ 4.000 geraram "3 achados por menos de R$ 4.200": verdade só na letra."""
    precos = [o["preco"] for o in ofertas]
    if not precos:
        return ["sem produtos"]
    erros = []
    if max(precos) > TETO_PRODUTO:
        erros.append(f"produto de R$ {max(precos):.2f} passa do teto de R$ {TETO_PRODUTO:.0f} por achado")
    if min(precos) > 0 and max(precos) / min(precos) > RAZAO_MAX:
        erros.append(f"preços muito diferentes (R$ {min(precos):.2f} a R$ {max(precos):.2f}): o 'por menos de' enganaria")
    return erros


def escolher_listao(candidatas: list[dict], n: int = 3) -> list[dict]:
    """Das candidatas já ranqueadas (melhores primeiro), pega `n` de uma faixa de preço parecida e dentro do teto.
    Devolve [] se não houver `n` que combinem (melhor não gerar do que gerar um listão desparelhado)."""
    boas = [o for o in candidatas if 0 < o["preco"] <= TETO_PRODUTO]
    for i, base in enumerate(boas):
        grupo = [base]
        for o in boas[i + 1:]:
            precos = [x["preco"] for x in grupo] + [o["preco"]]
            if max(precos) / min(precos) <= RAZAO_MAX:
                grupo.append(o)
            if len(grupo) == n:
                return grupo
    return []


def gancho(ofertas: list[dict]) -> str:
    erros = problemas_listao(ofertas)
    if erros:
        raise ValueError("gancho recusado: " + "; ".join(erros))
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
