"""Links de loja dentro de uma mensagem do Telegram (oferta que o dono encaminha ao bot).

Lê o texto/legenda, as palavras com link escondido (text_link) e os botões. Não acessa a rede.
"""
import re
from urllib.parse import urlsplit

_URL = re.compile(r"https?://[^\s<>\"'()]+")
_HOSTS = {
    "shopee": ("shopee.com.br", "s.shopee.com.br", "shope.ee"),
    "mercadolivre": ("mercadolivre.com.br", "meli.la", "mercadolivre.com"),
    "amazon": ("amazon.com.br", "amzn.to", "a.co", "link.amazon", "amzn.com"),
    "magalu": ("magazineluiza.com.br", "magazinevoce.com.br", "divulgador.magalu.com", "magalu.com"),
    "netshoes": ("netshoes.com.br",),
    "aliexpress": ("aliexpress.com", "s.click.aliexpress.com", "a.aliexpress.com", "aliexpress.us"),
    # lojas da Awin em que o dono é afiliado (ofertas/parceiros.py tem o código de cada uma)
    "awin": ("nike.com.br", "kabum.com.br", "adidas.com.br", "polishop.com.br", "lg.com", "mizuno.com.br", "futfanatics.com.br"),
    # encurtadores e redirecionadores de afiliado: são abertos até chegar numa loja (conversor: encaminhar._converter)
    "encurtador": ("tinyurl.com", "is.gd", "tidd.ly", "bit.ly", "cutt.ly", "shorturl.at", "ofertou.ai", "meli.promo", "pobres.com.br",
                   "oferta.jersuindica.com", "redirect.viglink.com", "click.linksynergy.com", "awin1.com", "magazineluiza.onelink.me"),
}


def loja(url: str) -> str | None:
    host = (urlsplit(url).hostname or "").lower()
    for nome, hosts in _HOSTS.items():
        if any(host == h or host.endswith("." + h) for h in hosts):
            return nome
    return None


def links_da_mensagem(m: dict) -> list[str]:
    """Todos os links, na ordem em que aparecem (sem repetir)."""
    texto = m.get("text") or m.get("caption") or ""
    achados = [u.rstrip(".,;:!") for u in _URL.findall(texto)]
    for e in (m.get("entities") or []) + (m.get("caption_entities") or []):
        if e.get("type") == "text_link" and e.get("url"):
            achados.append(e["url"])
    for linha in (m.get("reply_markup") or {}).get("inline_keyboard") or []:
        for botao in linha:
            if botao.get("url"):
                achados.append(botao["url"])
    saida = []
    for u in achados:
        if u not in saida:
            saida.append(u)
    return saida


def links_de_loja(m: dict) -> list[str]:
    return [u for u in links_da_mensagem(m) if loja(u)]


NAVEGADOR = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0 Safari/537.36"


def seguir(url: str, saltos: int = 6) -> str:
    """Abre encurtadores (s.shopee, meli.la, amzn.to...) lendo só o cabeçalho Location de cada salto."""
    import requests
    for _ in range(saltos):
        r = requests.get(url, allow_redirects=False, stream=True, timeout=20, headers={"User-Agent": NAVEGADOR})
        r.close()
        destino = r.headers.get("Location")
        if r.status_code not in (301, 302, 303, 307, 308) or not destino:
            return url
        url = requests.compat.urljoin(url, destino)
    return url


def cadeia(url: str, saltos: int = 8) -> list[str]:
    """Todos os endereços do caminho de um encurtador até a loja (lendo só o Location). Também junta o destino que o
    Awin (`ued`) e a Rakuten (`murl`) carregam dentro do link, caso a loja bloqueie a última abertura."""
    import requests
    from urllib.parse import parse_qs
    passos = [url]
    for _ in range(saltos):
        try:
            r = requests.get(url, allow_redirects=False, stream=True, timeout=20, headers={"User-Agent": NAVEGADOR})
            r.close()
        except requests.RequestException:
            break
        destino = r.headers.get("Location")
        if r.status_code not in (301, 302, 303, 307, 308) or not destino:
            break
        url = requests.compat.urljoin(url, destino)
        passos.append(url)
    for u in list(passos):
        q = parse_qs(urlsplit(u).query)
        for chave in ("ued", "murl"):
            if q.get(chave):
                passos.append(q[chave][0])
    return passos


def melhor_da_cadeia(passos: list[str]) -> tuple[str | None, str | None]:
    """(loja, endereço do produto) no fim de uma cadeia de redirecionamentos. Na Magalu vale o endereço com /p/ (produto),
    porque a verificação anti-robô deles termina numa página sem produto."""
    lojas = [(loja(u), u) for u in passos if loja(u) not in (None, "encurtador")]
    produtos_magalu = [(k, u) for k, u in lojas if k == "magalu" and "/p/" in u]
    escolhas = produtos_magalu or lojas
    return escolhas[-1] if escolhas else (None, None)
