"""Ranking simples + histórico anti-repetição (14 dias)."""
import json
import math
import re
import unicodedata
from datetime import date, timedelta
from pathlib import Path

HISTORICO = Path("historico.json")
DIAS_SEM_REPETIR = 14
LADO_MIN_FOTO = 700            # px: foto menor que isso fica pixelada na arte 1080x1350
REPROVADAS = Path("reprovadas.json")  # {id: motivo}: reprovadas à mão ao olhar a foto

# Marcas famosas de terceiros: não usamos a imagem delas (nem anúncio que se pareça com elas).
MARCAS_TERCEIROS = {
    "apple", "iphone", "ipad", "airpods", "airpod", "macbook", "samsung", "galaxy", "xiaomi", "redmi",
    "poco", "motorola", "jbl", "bose", "sony", "playstation", "xbox", "nintendo", "lg", "philips",
    "nike", "adidas", "puma", "oakley", "lacoste", "gucci", "chanel", "dior", "stanley", "yeti",
    "dyson", "garmin", "gopro", "huawei", "lenovo", "dell", "hp", "logitech", "razer", "harman",
    "beats", "marshall", "ray-ban", "rayban", "havaianas", "hering", "disney", "marvel", "pokemon",
}
# Sinais de que o anúncio imita produto de marca famosa.
TERMOS_IMITACAO = {
    "pop up", "popup", "similar", "inspirado", "inspired", "replica", "copia", "paralelo",
    "primeira linha", "lightning", "magsafe",
}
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


def _norm(titulo: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", titulo.lower()).encode("ascii", "ignore").decode()
    return " ".join(re.findall(r"[a-z0-9]+", sem_acento))


def motivo_marca(o: dict) -> str | None:
    """Marca famosa de terceiros ou anúncio que imita uma: devolve o motivo, ou None se estiver ok."""
    texto = " " + _norm(o["titulo"]) + " "
    for termo in sorted(MARCAS_TERCEIROS):
        if f" {_norm(termo)} " in texto:
            return f"marca de terceiros: {termo}"
    for termo in sorted(TERMOS_IMITACAO):
        if f" {termo} " in texto:
            return f"parece imitação de marca famosa: {termo}"
    return None


def carregar_reprovadas(caminho: Path = REPROVADAS) -> dict:
    return json.loads(caminho.read_text()) if caminho.exists() else {}


def filtrar_fotos(ofertas: list[dict], lado_menor, minimo: int = LADO_MIN_FOTO) -> list[dict]:
    """Tira fotos pequenas. `lado_menor(url)` devolve o menor lado da imagem em px."""
    boas = []
    for o in ofertas:
        try:
            if lado_menor(o["foto"]) >= minimo:
                boas.append(o)
        except Exception:   # foto que não baixa (conexão derrubada pela CDN, imagem quebrada) tira só ESSE produto, não derruba a geração inteira (visto no servidor em 09/12/2026)
            continue
    return boas


def e_saude(o: dict) -> bool:
    palavras = _palavras(o["titulo"])
    return bool(palavras & PALAVRAS_SAUDE)


def _mesmo_produto(a: dict, b: dict) -> bool:
    pa, pb = _palavras(a["titulo"]), _palavras(b["titulo"])
    return len(pa & pb) / min(len(pa), len(pb)) >= SIMILARIDADE_MIN


PALAVRAS_GENERICAS = {  # palavras que aparecem em produtos de tipos diferentes: não indicam "mesmo tipo"
    "kit", "para", "com", "sem", "uso", "suporte", "organizador", "organizadora", "porta", "caixa", "saco", "parede",
    "adesivo", "adesiva", "multiuso", "premium", "original", "novo", "nova", "cozinha", "banheiro", "casa", "preto",
    "preta", "branco", "branca", "inox", "plastico", "portatil", "pratico", "pratica", "praticos", "praticas",
    "grande", "pequeno", "pequena", "unidades", "pecas", "conjunto", "universal", "reforcado", "decoracao",
}


def _tipo(titulo: str) -> set[str]:
    """Palavras que dizem o QUE é o produto (sem plural, sem números nem palavras genéricas)."""
    saida = set()
    for w in _palavras(titulo):
        w = w[:-1] if w.endswith("s") and len(w) > 4 else w
        if len(w) >= 4 and not w.isdigit() and w not in PALAVRAS_GENERICAS:
            saida.add(w)
    return saida


def mesmo_tipo(a: dict, b: dict) -> bool:
    """True se os dois são o mesmo tipo de item (ex.: 'Porta Ovos 4 Andares' e 'Suporte Organizador De Ovos'),
    mesmo com nomes diferentes. Serve para não repetir tipo dentro do mesmo carrossel."""
    return _mesmo_produto(a, b) or bool(_tipo(a["titulo"]) & _tipo(b["titulo"]))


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
                       reprovadas: dict | None = None,
                       min_avaliacao: float = 4.5, min_desconto: float = 10) -> list[dict]:
    hoje = hoje or date.today()
    corte = hoje - timedelta(days=DIAS_SEM_REPETIR)
    boas = [
        o for o in ofertas
        if o["avaliacao"] >= min_avaliacao and o["desconto_pct"] >= min_desconto
        and o["foto"] and o["link_afiliado"] and not e_saude(o)
        and motivo_marca(o) is None and o["id"] not in (reprovadas or {})
        and date.fromisoformat(historico.get(o["id"], "1970-01-01")) < corte
    ]
    return sorted(agrupar_repetidos(boas), key=nota, reverse=True)


def registrar(escolhidas: list[dict], historico: dict, caminho: Path = HISTORICO,
              hoje: date | None = None) -> None:
    for o in escolhidas:
        historico[o["id"]] = (hoje or date.today()).isoformat()
    caminho.write_text(json.dumps(historico, indent=1, ensure_ascii=False))
