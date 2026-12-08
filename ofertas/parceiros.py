"""Conversão de links de lojas SEM API de preço: Awin (Nike, Kabum...), Netshoes (Rakuten) e Magalu (Magazine Você).

Pedido do dono em 05/12/2026. Não há como conferir preço nem foto nessas lojas (páginas bloqueiam robô e os termos não
permitem raspagem), então aqui só se troca o link pelo NOSSO e o preço do post é aceito (`confia_no_post`): no monitor o
post acabou de sair; nas encaminhadas o dono já escolheu postar. Os IDs abaixo aparecem em todo link público de afiliado
(não são segredo): o da Awin saiu do catálogo da própria conta; o da Rakuten vem de RAKUTEN_ID no ~/.suzuki.env.
"""
import hashlib
import os
import re
from urllib.parse import parse_qsl, quote, urlencode, urlsplit

AWIN_ID = os.environ.get("AWIN_PUBLISHER_ID", "3135264")
NETSHOES_MID = "43984"   # anunciante Netshoes na Rakuten
MAGALU_LOJA = os.environ.get("MAGALU_LOJA", "magazinemykesuzuki")   # Magazine Você do dono

# Awin: domínio -> (nome, código do anunciante). Reserva e Decathlon ficam de fora até termos o código deles.
AWIN = {
    "nike.com.br": ("Nike", "17652"),
    "kabum.com.br": ("Kabum", "17729"),
    "adidas.com.br": ("adidas", "79926"),
    "polishop.com.br": ("Polishop", "26113"),
    "lg.com": ("LG", "33061"),
    "mizuno.com.br": ("Mizuno", "51271"),
    "futfanatics.com.br": ("Fut Fanatics", "17893"),
}
_RASTREIO = re.compile(r"^(utm_|awc$|awinaffid$|awinmid$|clickref|sv\d*$|cj|tag$|matt_|gclid$|fbclid$|ref$|ascsubtag$|linkcode$|"
                       r"sid$|mp_|click|cid$|source$|partner|promoter|seller_id$|af_|pid$|c$|irclickid$|ranmid$|raneaid$|ransiteid$|campaign|gclsrc$|origem$|origin$|src$|aff|afiliado)", re.I)


def limpar_query(url: str) -> str:
    """Tira o rastreio de outro afiliado e guarda o resto (ex.: cor da Nike). Sem fragmento."""
    p = urlsplit(url)
    q = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=False) if not _RASTREIO.match(k)]
    return p._replace(query=urlencode(q), fragment="").geturl()


def _base(host: str, tabela) -> str | None:
    host = host.lower()
    return next((d for d in tabela if host == d or host.endswith("." + d)), None)


def _oferta(fonte: str, id_produto: str, link: str) -> dict:
    return {"fonte": fonte, "id": f"{fonte}:{id_produto}", "titulo": None, "foto": None, "preco": None, "preco_original": None,
            "link_afiliado": link, "confia_no_post": True}


def _id_pela_url(url: str) -> str:
    p = urlsplit(url)
    return (p.hostname or "").lower().removeprefix("www.") + p.path.rstrip("/").lower()


def _link_curto_awin(mid: str, destino: str) -> str | None:
    """Link curto (tidd.ly) pela API de Link Builder da Awin; precisa de AWIN_API_TOKEN no servidor. Qualquer falha: None
    e o post sai com o link completo (dono achou o link longo demais no canal, 07/12/2026)."""
    token = os.environ.get("AWIN_API_TOKEN", "")
    if not token:
        return None
    try:
        import requests
        r = requests.post(f"https://api.awin.com/publishers/{AWIN_ID}/linkbuilder/generate", timeout=10,
                          headers={"Authorization": f"Bearer {token}"},
                          json={"advertiserId": int(mid), "destinationUrl": destino, "shorten": True})
        curto = (r.json() or {}).get("shortUrl") if r.ok else None
    except Exception:
        return None
    return curto if isinstance(curto, str) and curto.startswith("https://") else None


def converter_awin(url: str) -> dict:
    p = urlsplit(url)
    dominio = _base(p.hostname or "", AWIN)
    if not dominio or (dominio == "lg.com" and not p.path.startswith("/br")):
        raise ValueError("essa loja da Awin não está liberada")
    nome, mid = AWIN[dominio]
    limpa = limpar_query(url)
    if p.path.strip("/") == "":
        raise ValueError("o link da loja não leva a um produto (é a página inicial)")
    link = _link_curto_awin(mid, limpa) or f"https://www.awin1.com/cread.php?awinmid={mid}&awinaffid={AWIN_ID}&ued={quote(limpa, safe='')}"
    return _oferta(f"awin-{nome.lower().replace(' ', '')}", hashlib.sha1(_id_pela_url(url).encode()).hexdigest()[:12], link)


def _curto_isgd(link: str) -> str | None:
    """Link curto gratuito do is.gd (sem chave). Qualquer falha: None e o post sai com o link completo da Rakuten."""
    try:
        import requests
        r = requests.get("https://is.gd/create.php", params={"format": "json", "url": link}, timeout=10)
        curto = (r.json() or {}).get("shorturl") if r.ok else None
    except Exception:
        return None
    return curto if isinstance(curto, str) and curto.startswith("https://is.gd/") else None


def converter_netshoes(url: str) -> dict:
    rakuten = os.environ.get("RAKUTEN_ID", "")
    if not rakuten:
        raise RuntimeError("Netshoes: falta RAKUTEN_ID no servidor (o código do seu link de afiliado da Rakuten)")
    p = urlsplit(url)
    if not (p.hostname or "").lower().endswith("netshoes.com.br") or "/p/" not in p.path:
        raise ValueError("o link da Netshoes não leva a um produto")
    limpa = limpar_query(url)
    link = f"https://click.linksynergy.com/deeplink?id={rakuten}&mid={NETSHOES_MID}&murl={quote(limpa, safe='')}"
    link = _curto_isgd(link) or link   # a extensão do dono já encurta a Netshoes pelo is.gd (07/12/2026); falhou: link completo
    return _oferta("netshoes", hashlib.sha1(_id_pela_url(url).encode()).hexdigest()[:12], link)


def converter_magalu(url: str) -> dict:
    """Troca a loja da Magazine Você de outro afiliado (ou o endereço normal da Magalu) pela do dono."""
    p = urlsplit(url)
    partes = [x for x in p.path.split("/") if x]
    if (p.hostname or "").lower().endswith("magazinevoce.com.br") and partes:
        partes = partes[1:]   # o primeiro trecho é a loja do outro afiliado (ex.: magazinepeguepromos, pobredasofertas)
    if len(partes) < 3 or partes[1] != "p":
        raise ValueError("o link da Magalu não leva a um produto")
    slug, codigo, resto = partes[0], partes[2], partes[3:]
    if slug.lower() == "botdoafiliado":   # marcador de bot de afiliado no lugar do nome do produto
        slug = "produto"
    link = f"https://www.magazinevoce.com.br/{MAGALU_LOJA}/{slug}/p/{codigo}/" + "".join(f"{x}/" for x in resto)
    link = _curto_isgd(link) or link   # o Pegue Promo e a extensão do dono encurtam a Magalu pelo is.gd (08/12/2026)
    return _oferta("magalu", codigo.lower(), link)
