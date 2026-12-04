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
