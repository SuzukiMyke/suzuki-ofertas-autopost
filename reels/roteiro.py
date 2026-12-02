"""Roteiro falado do mini-listão. Só usa dados reais da oferta (nome, desconto, preço) e a frase 'para que serve' já filtrada (ofertas/usos.py).
Nunca inventa característica, medida nem promessa.

Tema do listão = o que conseguimos de verdade, no MESMO PATAMAR de preço (decisão do dono, 02/12/2026): nada de 3 produtos baratos
+ 1 caro "para fechar o valor". O gancho diz o teto de cada produto (barato) ou quanto cabe no total (mais caro)."""
import math

from artes.estilos import nome_exibicao

RAZAO_MAX = 5.0        # o mais caro não passa de 5x o mais barato (mesmo patamar)
TETO_ATE = 100.0       # até este preço por produto o gancho fala "por menos de R$ X" (cada um); acima, fala do total ("cabem em R$ Y")
DEGRAUS = [30, 50, 100, 200, 300, 500, 1000, 2000, 3000, 5000, 10000]   # patamares, do mais barato ao mais caro


def _passo(v: float) -> int:
    return 10 if v < 100 else 50 if v < 500 else 100 if v < 5000 else 500


def teto_redondo(precos: list[float]) -> int:
    """Menor número 'redondo' acima do maior valor (o 'por menos de R$ X' / 'cabem em R$ Y' do gancho tem de ser verdade).
    Passo 10 até R$ 100, 50 até R$ 500, 100 até R$ 5.000, 500 acima. Ex.: 60 -> 70; 3000 -> 3100; 4189 -> 4200."""
    v = max(precos)
    p = _passo(v)
    return int(math.floor(v / p) * p + p)


def _num(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def problemas_listao(ofertas: list[dict]) -> list[str]:
    """Motivos pelos quais este conjunto NÃO serve para um listão (lista vazia = pode usar): preços de patamares diferentes.
    Caso real (02/12/2026): 2 produtos baratos + 1 celular de R$ 4.000 geraram "3 achados por menos de R$ 4.200": verdade só na letra."""
    precos = [o["preco"] for o in ofertas]
    if not precos or min(precos) <= 0:
        return ["sem produtos ou com preço inválido"]
    if max(precos) / min(precos) > RAZAO_MAX:
        return [f"preços de patamares diferentes (R$ {min(precos):.2f} a R$ {max(precos):.2f}): o gancho enganaria"]
    return []


def escolher_listao(candidatas: list[dict], n: int = 3) -> list[dict]:
    """Das candidatas já ranqueadas (melhores primeiro), cria o tema com o que existe: sobe os patamares (até R$ 30, 50, 100, 200...) e usa
    o PRIMEIRO em que há `n` produtos entre teto/5 e teto. Cada patamar já garante o mesmo nível de preço.
    Devolve [] se nenhum patamar tem `n` (melhor não gerar do que gerar um listão desparelhado)."""
    boas = [o for o in candidatas if o["preco"] > 0]
    for teto in DEGRAUS:
        faixa = [o for o in boas if teto / RAZAO_MAX <= o["preco"] <= teto]
        if len(faixa) >= n:
            return faixa[:n]
    return []


def gancho(ofertas: list[dict], tipo: str | None = None) -> str:
    """tipo 'ate' = "N achados por menos de R$ X" (X acima do mais caro; para produtos baratos);
    tipo 'soma' = "N achados que cabem em R$ Y" (Y acima da SOMA; para produtos mais caros). Sem `tipo`: 'ate' até R$ 100 por produto."""
    erros = problemas_listao(ofertas)
    if erros:
        raise ValueError("gancho recusado: " + "; ".join(erros))
    precos = [o["preco"] for o in ofertas]
    tipo = tipo or ("ate" if max(precos) <= TETO_ATE else "soma")
    if tipo == "soma":
        return f"{len(ofertas)} achados que cabem em R$ {_num(teto_redondo([sum(precos)]))}"
    return f"{len(ofertas)} achados por menos de R$ {_num(teto_redondo(precos))}"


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
