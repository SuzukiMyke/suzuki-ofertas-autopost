"""Roteiro falado do mini-listão. Só usa dados reais da oferta (nome, desconto, preço) e a frase 'para que serve' já filtrada (ofertas/usos.py).
Nunca inventa característica, medida nem promessa.

Tema do listão = o que conseguimos de verdade, no MESMO PATAMAR de preço (decisão do dono, 02/12/2026): nada de 3 produtos baratos
+ 1 caro "para fechar o valor". A capa não traz número: "Achados do dia" (barato) ou "Ofertas do dia" (mais caro)."""
import math
import re
from datetime import date

from artes.estilos import nome_exibicao
from artes.render import reais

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


TITULOS_ACHADOS = ["Achados do dia", "TOP achados do dia", "Achados baratinhos do dia"]   # só para produtos baratos (até R$ 100 cada)
TITULOS_OFERTAS = ["Ofertas do dia", "TOP ofertas do dia", "Ofertas de hoje"]              # acima disso nunca é "achado"


def gancho(ofertas: list[dict], variante: int | None = None) -> str:
    """Capa do Reel SEM número nem teto de preço (decisão do dono, 06/12/2026: "vamos parar de quantificar na capa").
    Barato (até R$ 100 cada): "Achados do dia" e variações; mais caro: "Ofertas do dia". A palavra segue o preço.
    Nunca "melhores" (só com critério provado) nem número inventado. `variante` escolhe o título; sem ele, alterna por dia."""
    erros = problemas_listao(ofertas)
    if erros:
        raise ValueError("gancho recusado: " + "; ".join(erros))
    titulos = TITULOS_ACHADOS if substantivo([o["preco"] for o in ofertas]) == "achados" else TITULOS_OFERTAS
    v = date.today().toordinal() if variante is None else variante
    return titulos[v % len(titulos)]


# Títulos de loja vêm sem acento e a voz erra a pronúncia (dono, 06/12/2026: "líquido está sem acento"). Só palavras seguras; ampliar quando aparecer outra.
ACENTOS = {"liquido": "líquido", "liquida": "líquida", "eletrica": "elétrica", "eletrico": "elétrico", "pratico": "prático", "pratica": "prática",
           "portatil": "portátil", "automatico": "automático", "automatica": "automática", "magico": "mágico", "magica": "mágica",
           "decoracao": "decoração", "iluminacao": "iluminação", "organizacao": "organização", "descartavel": "descartável",
           "lavavel": "lavável", "recarregavel": "recarregável", "dobravel": "dobrável", "aco": "aço", "agua": "água", "cafe": "café",
           "tecnologia": "tecnologia", "ultimo": "último", "unico": "único", "facil": "fácil", "util": "útil", "plastico": "plástico",
           "eletronico": "eletrônico", "domestico": "doméstico", "infantil": "infantil", "caes": "cães", "pe": "pé", "tenis": "tênis"}


def acentuar(texto: str) -> str:
    def troca(m):
        w = m.group(0)
        novo = ACENTOS.get(w.lower())
        if not novo:
            return w
        return novo.upper() if w.isupper() and len(w) > 1 else (novo[0].upper() + novo[1:] if w[0].isupper() else novo)
    return re.sub(r"[A-Za-zÀ-ÿ]+", troca, texto)


ABERTURAS_MEIO = ["Olha só esse:", "Agora esse aqui:", "Bora pro próximo:"]
PRECOS_FALA = ["Tá saindo por {p}", "Sai por {p}", "Por {p}"]


def fala_produto(o: dict, i: int = 1, n: int = 3) -> str:
    """Fala de conversa (dono, 06/12/2026: "parece que o cara tá lendo um roteiro"): abertura que muda, frases curtas, exclamação.
    Só dados reais: nome, frase de uso já filtrada, preço e desconto da API. Nada de característica inventada nem elogio com número."""
    abertura = "Esse aqui, ó:" if i == 1 else ("E pra fechar:" if i == n else ABERTURAS_MEIO[(i - 2) % len(ABERTURAS_MEIO)])
    partes = [f"{abertura} {acentuar(nome_exibicao(o))}!"]
    uso = (o.get("uso") or "").strip().rstrip(".")
    if uso:
        uso = acentuar(uso)
        partes.append(f"É pra {uso[5:]}." if uso.lower().startswith("para ") else f"{uso[0].upper()}{uso[1:]}.")
    preco = PRECOS_FALA[(i - 1) % len(PRECOS_FALA)].format(p=reais(o["preco"]))
    if o.get("desconto_pct", 0) >= 10:
        preco += f", com {round(o['desconto_pct'])} por cento de desconto"
    partes.append(preco + "!")
    return " ".join(partes)


def total(ofertas: list[dict]) -> float:
    return round(sum(o["preco"] for o in ofertas), 2)


def gancho_total(ofertas: list[dict]) -> str:
    """Top 3 com total (guia 'Reels sem aparecer', formato 3; dono, 08/12/2026: "seguir o relatório"): "3 achados por R$ 73,35".
    A soma é real (preços da API no momento da geração). Mais caro que R$ 100 cada: "ofertas", nunca "achados"."""
    erros = problemas_listao(ofertas)
    if erros:
        raise ValueError("gancho recusado: " + "; ".join(erros))
    return f"{len(ofertas)} {substantivo([o['preco'] for o in ofertas])} por {reais(total(ofertas))}"


def fala_gancho(titulo: str) -> str:
    """O título na tela é seco ("Achados do dia"); a voz fala como convite."""
    if "R$" in titulo:
        return f"{titulo.split(' por ')[0]}, bora ver!"   # o valor fica escrito na tela; falar só o tema deixa a abertura em ~2 s
    artigo = "os" if "achados" in titulo.lower() else "as"
    return f"Bora ver {artigo} {titulo.lower()}!"      # "TOP ofertas do dia" vira "top ofertas do dia" (antes saía "tOP")


def fechamento(palavra: str, total_reais: float | None = None) -> str:
    soma = f"Tudo isso por {reais(total_reais)}! " if total_reais else ""
    return f"{soma}Comenta {palavra} e o número que eu te mando o link!"       # o aviso de preço fica escrito na tela, não falado (dono, 06/12/2026)


def montar(ofertas: list[dict], palavra: str) -> list[tuple[str, str]]:
    """[(tipo, texto)]: 'gancho' (o título da tela), 'produto' (um por oferta, a fala) e 'final'."""
    n = len(ofertas)
    return ([("gancho", gancho_total(ofertas))] + [("produto", fala_produto(o, i, n)) for i, o in enumerate(ofertas, 1)]
            + [("final", fechamento(palavra, total(ofertas)))])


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
