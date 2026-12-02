"""Roteiro falado do mini-listão. Só usa dados reais da oferta (nome, desconto, preço) e a frase 'para que serve' já filtrada (ofertas/usos.py).
Nunca inventa característica, medida nem promessa.

Tema do listão = o que conseguimos de verdade, no MESMO PATAMAR de preço (decisão do dono, 02/12/2026): nada de 3 produtos baratos
+ 1 caro "para fechar o valor". O gancho diz o teto de cada produto (barato) ou quanto cabe no total (mais caro)."""
import math
import re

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


def substantivo(precos: list[float]) -> str:
    """'achados' só para coisa BARATA (até R$ 100 cada); acima disso não é achado: 'ofertas' (decisão do dono, 02/12/2026)."""
    return "achados" if max(precos) <= TETO_ATE else "ofertas"


def gancho(ofertas: list[dict], tipo: str | None = None, humor: bool = False) -> str:
    """tipo 'ate' = "N achados por menos de R$ X" (X acima do mais caro; para produtos baratos);
    tipo 'soma' = "N ofertas que cabem em R$ Y" (Y acima da SOMA; para produtos mais caros). Sem `tipo`: 'ate' até R$ 100 por produto.
    A palavra segue o preço: 'achados' (barato) ou 'ofertas' (mais caro)."""
    erros = problemas_listao(ofertas)
    if erros:
        raise ValueError("gancho recusado: " + "; ".join(erros))
    precos = [o["preco"] for o in ofertas]
    tipo = tipo or ("ate" if max(precos) <= TETO_ATE else "soma")
    coisa = substantivo(precos)
    if tipo == "soma":
        base = f"{len(ofertas)} {coisa} que cabem em R$ {_num(teto_redondo([sum(precos)]))}"
        return f"Bora de oferta? {base}!" if humor else base
    base = f"{len(ofertas)} {coisa} por menos de R$ {_num(teto_redondo(precos))}"
    return f"Sua carteira pediu: {base}!" if humor else base   # humor leve (voz da marca, escolha B do dono, 02/12/2026); o número continua exato


INTERJEICOES = ["Top", "Olha só", "Esse aqui"]   # gíria leve da marca, em rodízio pelos produtos (sem afirmar nada além do título da loja)


def fala_produto(o: dict, i: int = 0) -> str:
    nome = nome_exibicao(o)
    ini = INTERJEICOES[i % len(INTERJEICOES)]
    if o.get("uso"):
        return f"{ini}: {nome}, {o['uso']}."
    if o.get("desconto_pct", 0) >= 10:
        return f"{ini}: {nome}, com {round(o['desconto_pct'])} por cento de desconto."
    return f"{ini}: {nome}."


def fechamento(palavra: str) -> str:
    return f"Quer o link? Comente {palavra} que eu te mando!"


def montar(ofertas: list[dict], palavra: str) -> list[tuple[str, str]]:
    """[(tipo, texto)]: 'gancho', 'produto' (um por oferta) e 'final'."""
    return [("gancho", gancho(ofertas, humor=True))] + [("produto", fala_produto(o, i)) for i, o in enumerate(ofertas)] + [("final", fechamento(palavra))]


# ---------- texto para a VOZ: valores por extenso (a legenda continua mostrando "R$ 3.100") ----------
_UN = ["zero", "um", "dois", "três", "quatro", "cinco", "seis", "sete", "oito", "nove", "dez", "onze", "doze", "treze", "catorze", "quinze",
       "dezesseis", "dezessete", "dezoito", "dezenove"]
_DZ = ["", "", "vinte", "trinta", "quarenta", "cinquenta", "sessenta", "setenta", "oitenta", "noventa"]
_CT = ["", "cento", "duzentos", "trezentos", "quatrocentos", "quinhentos", "seiscentos", "setecentos", "oitocentos", "novecentos"]


def _ate_999(n: int) -> str:
    if n == 100:
        return "cem"
    c, r = divmod(n, 100)
    partes = [_CT[c]] if c else []
    if r:
        partes.append(_UN[r] if r < 20 else _DZ[r // 10] + (f" e {_UN[r % 10]}" if r % 10 else ""))
    return " e ".join(partes)


def por_extenso(n: int) -> str:
    """Inteiro de 0 a 999.999 em português (ex.: 3100 -> 'três mil e cem', 1250 -> 'mil duzentos e cinquenta')."""
    if n == 0:
        return "zero"
    if n < 1000:
        return _ate_999(n)
    m, r = divmod(n, 1000)
    mil = "mil" if m == 1 else f"{_ate_999(m)} mil"
    if r == 0:
        return mil
    return f"{mil} e {_ate_999(r)}" if (r < 100 or r % 100 == 0) else f"{mil} {_ate_999(r)}"


def para_voz(texto: str) -> str:
    """Troca 'R$ 3.100' por 'três mil e cem reais' (a voz lê pontos e cifrão de forma errada). Centavos: 'R$ 49,90' -> 'quarenta e nove reais e noventa centavos'."""
    def troca(m: re.Match) -> str:
        reais = int(m.group(1).replace(".", ""))
        cent = int(m.group(2)) if m.group(2) else 0
        fala = f"{por_extenso(reais)} {'real' if reais == 1 else 'reais'}"
        return fala + (f" e {por_extenso(cent)} {'centavo' if cent == 1 else 'centavos'}" if cent else "")
    return re.sub(r"R\$\s*(\d[\d.]*)(?:,(\d{2}))?", troca, texto)
