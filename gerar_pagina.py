"""Página "link na bio": lista as ofertas do dia com links de afiliado.

Uso: python gerar_pagina.py [ofertas/AAAA-MM-DD.json]
Gera docs/index.html (+ docs/img/*.jpg), pronto para o GitHub Pages (pasta /docs).
"""
import html
import json
import sys
from datetime import date
from pathlib import Path

from PIL import Image

from artes.render import AVISO, baixar_foto, nome_curto, reais

TELEGRAM = "https://t.me/suzukiofertas"
INSTAGRAM = "https://instagram.com/suzukiofertas"


def _card(o: dict) -> str:
    esc = html.escape
    de = f'<s>{reais(o["preco_original"])}</s>' if o["preco_original"] else ""
    selo = f'<span class="selo">-{o["desconto_pct"]:.0f}%</span>' if o["desconto_pct"] >= 5 else ""
    return f'''
  <a class="card" href="{esc(o["link_afiliado"])}" rel="sponsored noopener" target="_blank">
    <div class="foto"><img src="img/{esc(o["id"].replace(":", "_"))}.jpg" alt="{esc(nome_curto(o["titulo"]))}" loading="lazy">{selo}</div>
    <div class="info">
      <h2>{esc(nome_curto(o["titulo"]))}</h2>
      <div class="preco">{de}<strong>{reais(o["preco"])}</strong></div>
      <span class="botao">Ver oferta</span>
    </div>
  </a>'''


def pagina(ofertas: list[dict], data: str) -> str:
    cards = "".join(_card(o) for o in ofertas)
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Suzuki Ofertas | Ofertas do dia</title>
<meta name="robots" content="noindex">
<style>
:root{{--azul:#012D6B;--vivo:#034EE7;--verm:#F60213;--amar:#FEC618}}
*{{box-sizing:border-box;margin:0}}
body{{font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:#EEF2FB;color:var(--azul);padding-bottom:32px}}
header{{background:linear-gradient(180deg,var(--azul),var(--vivo));color:#fff;text-align:center;padding:24px 16px 28px;border-radius:0 0 28px 28px}}
header img{{width:96px;height:96px;border-radius:22px;box-shadow:0 6px 18px #0006}}
header h1{{font-size:1.5rem;margin-top:10px}}
header p{{opacity:.9;margin-top:4px}}
.canais{{display:flex;gap:10px;justify-content:center;margin-top:14px;flex-wrap:wrap}}
.canais a{{background:#fff;color:var(--azul);font-weight:700;padding:10px 16px;border-radius:99px;text-decoration:none}}
main{{max-width:560px;margin:0 auto;padding:18px 14px;display:grid;gap:14px}}
.card{{display:flex;gap:12px;background:#fff;border-radius:18px;padding:10px;text-decoration:none;color:inherit;box-shadow:0 3px 12px #012d6b22}}
.foto{{position:relative;flex:0 0 120px;height:120px;border-radius:12px;overflow:hidden;background:#fff}}
.foto img{{width:100%;height:100%;object-fit:contain}}
.selo{{position:absolute;top:4px;left:4px;background:var(--verm);color:#fff;font-weight:800;font-size:.8rem;padding:3px 8px;border-radius:99px}}
.info{{display:flex;flex-direction:column;justify-content:space-between;min-width:0;flex:1}}
h2{{font-size:.98rem;line-height:1.25;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}}
.preco s{{display:block;color:#7a88a8;font-size:.85rem}}
.preco strong{{font-size:1.5rem;color:var(--verm)}}
.botao{{align-self:flex-start;background:var(--amar);color:var(--azul);font-weight:800;padding:8px 18px;border-radius:99px;font-size:.9rem}}
footer{{max-width:560px;margin:8px auto 0;padding:0 18px;text-align:center;font-size:.8rem;color:#4a5a80;line-height:1.5}}
</style>
</head>
<body>
<header>
  <img src="logo.jpg" alt="Suzuki Ofertas">
  <h1>Ofertas do dia</h1>
  <p>Atualizado em {data}</p>
  <div class="canais"><a href="{INSTAGRAM}">Instagram</a><a href="{TELEGRAM}">Canal no Telegram</a></div>
</header>
<main>{cards}
</main>
<footer>
  <p>{AVISO}.</p>
  <p>#publi | links de afiliado. Podemos receber comissão pelas compras feitas por estes links, sem custo extra para você.</p>
</footer>
</body>
</html>
'''


def main():
    arq = Path(sys.argv[1] if len(sys.argv) > 1 else f"ofertas/{date.today().isoformat()}.json")
    ofertas = json.loads(arq.read_text())
    docs = Path("docs")
    (docs / "img").mkdir(parents=True, exist_ok=True)
    for f in (docs / "img").glob("*.jpg"):
        f.unlink()
    for o in ofertas:
        foto = baixar_foto(o["foto"], Path("saida/fotos"))
        foto.thumbnail((360, 360))
        foto.save(docs / "img" / f"{o['id'].replace(':', '_')}.jpg", quality=85)
    Image.open("brand/logo-suzuki-ofertas.png").convert("RGB").resize((192, 192)).save(docs / "logo.jpg", quality=90)
    (docs / "index.html").write_text(pagina(ofertas, date.fromisoformat(arq.stem).strftime("%d/%m/%Y")), encoding="utf-8")
    (docs / ".nojekyll").touch()
    print(f"{len(ofertas)} ofertas em docs/index.html")


if __name__ == "__main__":
    main()
