"""Fonte de ofertas: o canal do Telegram do próprio dono (página pública t.me/s/<canal>, sem login e sem ser admin).

O dono posta no formato:  🛍️ Nome\\n\\nDe R$ X\\nPor R$ Y [no Pix]\\n\\n🛒 Aproveite a oferta:\\n<link de afiliado dele>  (+ foto).
Regras decididas pelo dono em 30/11/2026: só postagens das últimas 24 h, preço da própria postagem (com o aviso
"Preço sujeito a alteração"), pular as que têm cupom, manter "no Pix" escrito na arte. O link é o dele: não repostamos no canal.
"""
import html
import os
import re
import time
from datetime import datetime, timedelta, timezone

import requests

CANAL = os.environ.get("CANAL_FONTE", "suzukiofertas")
HORAS_MAX = 24
EXCLUIR_TITULO = ("nike",)   # programa da Nike tem regras sobre foto/logo: fora até confirmar
_REDES = (("shopee", "Shopee"), ("meli.la", "Mercado Livre"), ("mercadolivre", "Mercado Livre"),
          ("amazon", "Amazon"), ("amzn", "Amazon"), ("tidd.ly", "Awin"), ("awin1", "Awin"),
          ("aliexpress", "AliExpress"), ("s.click", "AliExpress"))


def _valor(s: str) -> float:
    return float(s.replace(".", "").replace(",", "."))


def _rede(link: str) -> str:
    return next((nome for chave, nome in _REDES if chave in link), "Loja")


def _texto(bloco: str) -> str:
    m = re.search(r'tgme_widget_message_text[^>]*>(.*?)</div>', bloco, flags=re.S)
    if not m:
        return ""
    return html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<br\s*/?>", "\n", m.group(1))))


def interpretar(bloco: str, agora: datetime | None = None) -> dict | None:
    """Uma postagem do canal -> oferta no formato comum, ou None se não for oferta aproveitável."""
    agora = agora or datetime.now(timezone.utc)
    texto = _texto(bloco)
    post = re.search(r'data-post="[^"/]+/(\d+)"', bloco)
    quando = re.search(r'<time[^>]*datetime="([^"]+)"', bloco)
    foto = re.search(r"tgme_widget_message_photo_wrap[^>]*background-image:url\('([^']+)'\)", bloco)
    de = re.search(r"De\s*R\$\s*([\d.]+,\d{2})", texto)
    por = re.search(r"Por\s*R\$\s*([\d.]+,\d{2})([^\n]*)", texto)
    if not (post and quando and foto and de and por):
        return None
    if re.search(r"cupom|🎟", texto, re.I):          # preço depende de condição: pulamos
        return None
    if agora - datetime.fromisoformat(quando.group(1)) > timedelta(hours=HORAS_MAX):
        return None
    titulo = next((re.sub(r"^[^\w]+", "", l).strip() for l in texto.splitlines() if l.strip()), "")
    if not titulo or any(x in titulo.lower() for x in EXCLUIR_TITULO):
        return None
    apos = texto.lower().find("aproveite")
    links = re.findall(r"https?://\S+", texto[apos:] if apos >= 0 else texto)
    if not links:
        return None
    link = links[0] if apos >= 0 else links[-1]
    antigo, preco = _valor(de.group(1)), _valor(por.group(1))
    if preco <= 0 or antigo <= preco:
        return None
    from ofertas.ranking import e_saude
    o = {"fonte": "canal", "id": f"canal:{post.group(1)}", "titulo": titulo, "foto": foto.group(1),
         "loja": _rede(link), "marca": None, "preco": preco, "preco_original": antigo,
         "desconto_pct": round((antigo - preco) / antigo * 100, 1), "comissao_pct": 0.0, "vendas": 0, "avaliacao": 0.0,
         "link_produto": link, "link_afiliado": link}
    if "pix" in por.group(2).lower():
        o["obs_preco"] = "no Pix"
    return None if e_saude(o) else o


PAGINAS_MAX = 60   # 20 posts por página. O canal posta dezenas por hora (07/12/2026: 292 ofertas aproveitáveis em 24 h = ~28 páginas); 2 páginas cobriam menos de 1 h
_CACHE: tuple | None = None
ULTIMAS: list[dict] = []   # todas as ofertas lidas na última chamada (antes de qualquer filtro): serve para saber o que JÁ está no canal


def buscar_ofertas(agora: datetime | None = None, paginas: int = PAGINAS_MAX) -> list[dict]:
    """Lê o canal do mais novo para o mais antigo, página a página, até passar das HORAS_MAX, e devolve as ofertas aproveitáveis."""
    global ULTIMAS, _CACHE
    if agora is None and _CACHE and time.time() - _CACHE[0] < 300:   # a mesma geração chama duas vezes (tema e carrossel normal): lê o canal uma vez só
        ULTIMAS = list(_CACHE[1])
        return list(_CACHE[1])
    usar_cache = agora is None
    agora = agora or datetime.now(timezone.utc)
    ofertas, antes = [], None
    for _ in range(paginas):
        r = requests.get(f"https://t.me/s/{CANAL}" + (f"?before={antes}" if antes else ""), timeout=30,
                         headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        blocos = re.findall(r'<div class="tgme_widget_message_wrap.*?(?=<div class="tgme_widget_message_wrap|\Z)', r.text, flags=re.S)
        if not blocos:
            break
        ofertas += [o for o in (interpretar(b, agora) for b in blocos) if o]
        ids = [int(i) for i in re.findall(r'data-post="[^"/]+/(\d+)"', r.text)]
        antes = min(ids) if ids else None
        datas = [datetime.fromisoformat(d) for d in re.findall(r'<time[^>]*datetime="([^"]+)"', r.text)]
        if not antes or (datas and agora - min(datas) > timedelta(hours=HORAS_MAX)):   # já passou da janela de 24 h: o resto é mais velho
            break
    ULTIMAS = list(ofertas)
    if usar_cache:
        _CACHE = (time.time(), list(ofertas))
    return ofertas
