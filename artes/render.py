"""Artes do feed 1080x1350 com Pillow, sem IA paga.

Produto REAL da loja, recortado (rembg), em cima de uma cena desenhada em código
(luz de janela, bokeh, folhagem, bancada), com preço e selo desenhados a partir dos dados da API.
Desenha em 2x e reduz no fim, para bordas suaves.
"""
import io
import math
import random
import re
from pathlib import Path

import requests
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H, K = 1080, 1350, 2
AZUL, AZUL_VIVO, VERMELHO, AMARELO, BRANCO = "#012D6B", "#034EE7", "#F60213", "#FEC618", "#FFFFFF"
LOGO = Path(__file__).parent.parent / "brand" / "logo-suzuki-ofertas.png"
TEXTO = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
AVISO = "Preço sujeito a alteração"
SUPERFICIE_Y = 1000  # onde a bancada começa (em coordenadas 1080)


def _titulo_ttf() -> str:
    try:
        import font_fredoka_one
        return str(font_fredoka_one.FredokaOne)
    except Exception:
        return TEXTO


def fonte(tam: int, titulo: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(_titulo_ttf() if titulo else TEXTO, int(tam * K))


def reais(v: float) -> str:
    return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def nome_curto(titulo: str) -> str:
    """Só encurta o título da loja (corta penduricalhos); não inventa nada."""
    t = re.split(r"\s[-–|]\s|\s/\s|,", titulo)[0].strip()
    return t if len(t) >= 12 else titulo.strip()


def vendas_texto(v: int) -> str | None:
    if v >= 1000:
        return f"+{v // 1000} mil vendidos"
    if v >= 100:
        return f"+{v // 100 * 100} vendidos"
    return None


# ---------- fotos ----------
_sessao = None


def baixar_foto(url: str, cache: Path) -> Image.Image:
    cache.mkdir(parents=True, exist_ok=True)
    arq = cache / (re.sub(r"\W+", "_", url[-40:]) + ".img")
    if not arq.exists():
        r = requests.get(url, timeout=30)
        r.raise_for_status()
        arq.write_bytes(r.content)
    return ImageOps.exif_transpose(Image.open(io.BytesIO(arq.read_bytes()))).convert("RGB")


def _fundo_liso(foto: Image.Image) -> Image.Image | None:
    """Se a borda da foto é de uma cor só (fundo de estúdio), remove o fundo a partir das bordas.
    Preserva o produto inteiro (o rembg às vezes perde peças brilhantes). Senão devolve None."""
    pq = foto.copy()
    pq.thumbnail((600, 600))
    w, h = pq.size
    borda = [pq.getpixel((x, y)) for x in range(0, w, 3) for y in (0, h - 1)] + \
            [pq.getpixel((x, y)) for y in range(0, h, 3) for x in (0, w - 1)]
    media = [sum(c[i] for c in borda) / len(borda) for i in range(3)]
    if max(sum(abs(c[i] - media[i]) for c in borda) / len(borda) for i in range(3)) > 10 or min(media) < 200:
        return None
    marca = (255, 0, 255)
    for seed in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)):
        if pq.getpixel(seed) != marca:
            ImageDraw.floodfill(pq, seed, marca, thresh=26)
    mascara = Image.new("L", pq.size, 255)
    mascara.putdata([0 if px == marca else 255 for px in pq.getdata()])
    mascara = mascara.resize(foto.size, Image.LANCZOS).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1))
    rec = foto.convert("RGBA")
    rec.putalpha(mascara)
    return rec


def recortar_produto(url: str, cache: Path) -> Image.Image:
    """Foto real da loja sem o fundo (RGBA, cortada rente ao produto). Cacheado em disco."""
    global _sessao
    cache.mkdir(parents=True, exist_ok=True)
    arq = cache / (re.sub(r"\W+", "_", url[-40:]) + ".png")
    if arq.exists():
        return Image.open(arq).convert("RGBA")
    foto = baixar_foto(url, cache)
    rec = _fundo_liso(foto)
    if rec is None:
        from rembg import new_session, remove
        _sessao = _sessao or new_session("isnet-general-use")
        rec = remove(foto, session=_sessao).convert("RGBA")
        alfa = rec.getchannel("A").point(lambda a: 0 if a < 110 else min(255, int((a - 110) * 255 / 120)))
        rec.putalpha(alfa)
    caixa = rec.getchannel("A").point(lambda a: 255 if a > 20 else 0).getbbox()
    rec = rec.crop(caixa) if caixa else rec
    rec.save(arq)
    return rec


# ---------- cena ----------
def _s(v):
    return int(round(v * K))


def _gradiente_v(w, h, topo, base):
    g = Image.new("RGB", (1, h))
    for y in range(h):
        k = y / max(h - 1, 1)
        g.putpixel((0, y), tuple(int(a + (b - a) * k) for a, b in zip(topo, base)))
    return g.resize((w, h))


def _brilho(img, cx, cy, raio, cor, forca):
    """Brilho radial suave centrado em (cx, cy), coordenadas 1080. Chega a zero na borda (sem quadrado)."""
    import numpy as np
    n = _s(raio * 2)
    yy, xx = np.mgrid[0:n, 0:n]
    dist = np.sqrt((xx - n / 2) ** 2 + (yy - n / 2) ** 2) / (n / 2)
    alfa = (np.clip(1 - dist, 0, 1) ** 1.7 * forca).astype("uint8")
    img.paste(Image.new("RGB", (n, n), cor), (_s(cx) - n // 2, _s(cy) - n // 2), Image.fromarray(alfa, "L"))


def _cena() -> Image.Image:
    rnd = random.Random(7)
    parede = _gradiente_v(_s(W), _s(SUPERFICIE_Y), (250, 238, 224), (240, 212, 178))
    img = Image.new("RGB", (_s(W), _s(H)))
    img.paste(parede, (0, 0))
    img.paste(_gradiente_v(_s(W), _s(H - SUPERFICIE_Y), (236, 208, 170), (196, 160, 120)), (0, _s(SUPERFICIE_Y)))

    luz = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(luz)
    for x0, larg in ((-40, 130), (170, 90), (330, 60)):  # faixas de luz da janela, bem suaves
        d.polygon([(_s(x0), 0), (_s(x0 + larg), 0), (_s(x0 + larg + 420), _s(SUPERFICIE_Y + 80)),
                   (_s(x0 + 420), _s(SUPERFICIE_Y + 80))], fill=(255, 252, 240, 60))
    luz = luz.filter(ImageFilter.GaussianBlur(_s(30)))
    img.paste(luz, (0, 0), luz)
    _brilho(img, 150, 120, 620, (255, 250, 235), 150)       # luz entrando pela janela
    _brilho(img, 900, 330, 380, (255, 226, 160), 70)        # calor do lado direito

    bk = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(bk)
    for _ in range(22):  # bokeh: discos com borda mais clara
        x, y, r = rnd.randint(620, 1080), rnd.randint(10, 700), rnd.randint(16, 60)
        al = rnd.randint(28, 60)
        d.ellipse([_s(x - r), _s(y - r), _s(x + r), _s(y + r)], fill=(255, 244, 214, al))
    bk = bk.filter(ImageFilter.GaussianBlur(_s(7)))
    img.paste(bk, (0, 0), bk)

    borda = Image.new("RGBA", img.size, (0, 0, 0, 0))  # brilho na quina da bancada
    ImageDraw.Draw(borda).rectangle([0, _s(SUPERFICIE_Y - 3), _s(W), _s(SUPERFICIE_Y + 5)], fill=(255, 250, 238, 200))
    borda = borda.filter(ImageFilter.GaussianBlur(_s(3)))
    img.paste(borda, (0, 0), borda)
    # vinheta suave + grão fino, para sair do aspecto "chapado"
    vig = Image.radial_gradient("L").resize(img.size).point(lambda v: int(max(v - 150, 0) * 0.9))
    img.paste(Image.new("RGB", img.size, (70, 40, 15)), (0, 0), vig)
    ruido = Image.effect_noise(img.size, 14).convert("RGB")
    return Image.blend(img, ImageChops.add(img, ruido, 1, -128), 0.35)


def _sombra_chao(img, cx, base_y, largura):
    cam = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(cam).ellipse([_s(cx - largura / 2), _s(base_y - 18), _s(cx + largura / 2), _s(base_y + 26)],
                                fill=(60, 35, 10, 150))
    cam = cam.filter(ImageFilter.GaussianBlur(_s(14)))
    img.paste(cam, (0, 0), cam)


def _colar_produto(img, rec, cx, base_y, caixa_w, caixa_h, brilho=0.75):
    """Produto em pé na bancada: sombra no chão e sombra projetada."""
    p = ImageOps.contain(rec, (_s(caixa_w), _s(caixa_h)), Image.LANCZOS)
    _brilho(img, cx, base_y - p.height / K / 2, max(caixa_w, caixa_h) * brilho, (255, 248, 230), 170)
    _sombra_chao(img, cx, base_y, p.width / K * 0.9)
    x, y = _s(cx) - p.width // 2, _s(base_y) - p.height
    sh = Image.new("RGBA", p.size, (0, 0, 0, 0))
    sh.putalpha(p.getchannel("A").point(lambda v: int(v * 0.35)))
    sh = sh.filter(ImageFilter.GaussianBlur(_s(10)))
    img.paste(sh, (x + _s(10), y + _s(12)), sh)
    img.paste(p, (x, y), p)


# ---------- peças ----------
def _pilula(d, box, cor, raio=None):
    x0, y0, x1, y1 = [_s(v) for v in box]
    d.rounded_rectangle([x0, y0, x1, y1], raio or (y1 - y0) // 2, fill=cor)


def _texto(d, x, y, t, f, cor, sombra=False):
    if sombra:
        d.text((_s(x) + 4, _s(y) + 5), t, font=f, fill=(0, 0, 0, 70))
    d.text((_s(x), _s(y)), t, font=f, fill=cor)


def _larg(d, t, f):
    return d.textlength(t, font=f) / K


def _centro(d, y, t, f, cor, x0=0, x1=W, sombra=False):
    _texto(d, x0 + (x1 - x0 - _larg(d, t, f)) / 2, y, t, f, cor, sombra)


def _cortar_texto(d, t, f, largura):
    if _larg(d, t, f) <= largura:
        return t
    while _larg(d, t + "…", f) > largura and " " in t:
        t = t.rsplit(" ", 1)[0]
    return t + "…"


def _logo(img, x, y, tam):
    logo = Image.open(LOGO).convert("RGB").resize((_s(tam), _s(tam)), Image.LANCZOS)
    m = Image.new("L", logo.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, *logo.size], _s(tam) // 5, fill=255)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([_s(x), _s(y) + 8, _s(x + tam), _s(y + tam) + 8], _s(tam) // 5, fill=(0, 0, 0, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(_s(6)))
    img.paste(sh, (0, 0), sh)
    img.paste(logo, (_s(x), _s(y)), m)


def _estrela(d, cx, cy, r, cor):
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((_s(cx + rr * math.cos(ang)), _s(cy + rr * math.sin(ang))))
    d.polygon(pts, fill=cor)


def _selo(img, cx, cy, texto, r=112):
    cam = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(cam)
    n = 18
    pts = [(_s(cx + (r if i % 2 == 0 else r * 0.86) * math.cos(i * math.pi / n)),
            _s(cy + (r if i % 2 == 0 else r * 0.86) * math.sin(i * math.pi / n))) for i in range(2 * n)]
    sombra = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sombra).polygon([(x + 6, y + 10) for x, y in pts], fill=(0, 0, 0, 110))
    sombra = sombra.filter(ImageFilter.GaussianBlur(_s(6)))
    img.paste(sombra, (0, 0), sombra)
    d.polygon(pts, fill=BRANCO)
    d.ellipse([_s(cx - r * 0.84), _s(cy - r * 0.84), _s(cx + r * 0.84), _s(cy + r * 0.84)], fill=VERMELHO)
    f = fonte(82, True)
    cam = cam.rotate(-8, center=(_s(cx), _s(cy)), resample=Image.BICUBIC)
    img.paste(cam, (0, 0), cam)
    t = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dt = ImageDraw.Draw(t)
    _centro(dt, cy - 52, texto, f, BRANCO, cx - r, cx + r)
    t = t.rotate(-8, center=(_s(cx), _s(cy)), resample=Image.BICUBIC)
    img.paste(t, (0, 0), t)


def _faixa_preco(img, o):
    d = ImageDraw.Draw(img)
    topo = SUPERFICIE_Y + 110
    faixa = _gradiente_v(_s(W), _s(H - topo), (1, 45, 107), (3, 60, 170))
    m = Image.new("L", faixa.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, faixa.width, faixa.height + _s(60)], _s(46), fill=255)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([0, _s(topo) - 6, _s(W), _s(H) + _s(60)], _s(46), fill=(0, 0, 0, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(_s(10)))
    img.paste(sh, (0, 0), sh)
    img.paste(faixa, (0, _s(topo)), m)
    d = ImageDraw.Draw(img)

    y = topo + 14
    f_de = fonte(38)
    x = 60
    if o["preco_original"]:
        t = f"DE {reais(o['preco_original'])}"
        _texto(d, x, y, t, f_de, "#BFD0F5")
        d.line([(_s(x - 4), _s(y + 25)), (_s(x + _larg(d, t, f_de) + 4), _s(y + 25))], fill=VERMELHO, width=_s(5))
        x += _larg(d, t, f_de) + 18
    prefixo = "A PARTIR DE" if o.get("preco_a_partir_de") else "POR"
    _texto(d, x, y, prefixo, f_de, BRANCO)
    _texto(d, 56, y + 50, reais(o["preco"]), fonte(116, True), AMARELO, sombra=True)

    _pilula(d, (650, topo + 62, 1022, topo + 132), VERMELHO)
    _centro(d, topo + 72, "Comente QUERO", fonte(36), BRANCO, 650, 1022)
    _centro(d, topo + 142, AVISO, fonte(27), "#BFD0F5", 650, 1022)
    _centro(d, H - 38, "@suzukiofertas  •  #publi", fonte(24), "#BFD0F5", 0, W)


def _cabecalho(img, linhas, cor2=VERMELHO):
    d = ImageDraw.Draw(img)
    f = fonte(104, True)
    _texto(d, 56, 36, linhas[0], f, AZUL, sombra=True)
    d.text((_s(56) + 4, _s(140) + 6), linhas[1], font=f, fill=(0, 0, 0, 70), stroke_width=_s(3), stroke_fill=(0, 0, 0, 70))
    d.text((_s(56), _s(140)), linhas[1], font=f, fill=cor2, stroke_width=_s(3), stroke_fill=BRANCO)


def _chip_info(img, o, y):
    d = ImageDraw.Draw(img)
    partes = []
    if o.get("avaliacao"):
        partes.append(f"{o['avaliacao']:.1f}".replace(".", ","))
    v = vendas_texto(o.get("vendas", 0))
    if not partes and not v:
        return
    texto = "  ·  ".join([p for p in (partes[0] if partes else None, v) if p])
    f = fonte(32)
    larg = _larg(d, texto, f) + 100
    _pilula(d, (56, y, 56 + larg, y + 62), BRANCO)
    _estrela(d, 56 + 38, y + 31, 20, AMARELO)
    _texto(d, 56 + 70, y + 12, texto, f, AZUL)


def _chip_economia(img, o, y):
    if not o.get("preco_original"):
        return
    d = ImageDraw.Draw(img)
    texto = f"VOCÊ ECONOMIZA {reais(o['preco_original'] - o['preco'])}"
    f = fonte(32)
    larg = _larg(d, texto, f) + 56
    _pilula(d, (56, y, 56 + larg, y + 62), AMARELO)
    _texto(d, 84, y + 12, texto, f, AZUL)


def arte_oferta(o: dict, rec: Image.Image, headline=("OFERTA", "DO DIA")) -> Image.Image:
    img = _cena()
    _cabecalho(img, headline)
    d = ImageDraw.Draw(img)
    f_nome = fonte(40)
    from artes.estilos import nome_exibicao  # nome curto e inteiro (nomes.json ou primeiras palavras)
    nome = _cortar_texto(d, nome_exibicao(o), f_nome, 700)
    _pilula(d, (56, 268, 56 + _larg(d, nome, f_nome) + 56, 340), AZUL)
    _texto(d, 84, 281, nome, f_nome, BRANCO)
    _chip_info(img, o, 362)
    _chip_economia(img, o, 438)
    _colar_produto(img, rec, 580, SUPERFICIE_Y + 70, 760, 560)
    if o["desconto_pct"] >= 5:
        _selo(img, 905, 470, f"-{o['desconto_pct']:.0f}%")
    _logo(img, 900, 30, 140)
    _faixa_preco(img, o)
    return img.resize((W, H), Image.LANCZOS)


def arte_capa(titulo_linhas, subtitulo, recortes) -> Image.Image:
    img = _cena()
    posicoes = ((205, 330, 370), (875, 330, 370), (540, 430, 400))  # centro por último (fica na frente)
    for rec, (cx, cw, ch) in zip(recortes[:3], posicoes):
        _colar_produto(img, rec, cx, SUPERFICIE_Y + 75, cw, ch, brilho=0.55)
    d = ImageDraw.Draw(img)
    _logo(img, (W - 210) // 2, 36, 210)
    _centro(d, 262, titulo_linhas[0], fonte(150, True), VERMELHO, sombra=True)
    _centro(d, 415, titulo_linhas[1], fonte(96, True), AZUL, sombra=True)
    _centro(d, 520, titulo_linhas[2], fonte(96, True), AZUL, sombra=True)
    _pilula(d, (110, 1150, 970, 1250), AZUL)
    _centro(d, 1170, subtitulo, fonte(50), BRANCO)
    _centro(d, 1275, "Arraste para o lado  >>", fonte(40), AZUL)
    return img.resize((W, H), Image.LANCZOS)


def arte_final() -> Image.Image:
    img = _cena()
    d = ImageDraw.Draw(img)
    _logo(img, (W - 300) // 2, 50, 300)
    _centro(d, 400, "GOSTOU?", fonte(150, True), VERMELHO, sombra=True)
    _centro(d, 580, "Siga @suzukiofertas", fonte(72), AZUL)
    _centro(d, 665, "e não perca nenhuma oferta", fonte(46), AZUL)
    for i, (txt, cor) in enumerate((("Grupo no WhatsApp: link na bio", "#1FA855"),
                                    ("Canal no Telegram: link na bio", "#229ED9"))):
        y = 790 + i * 140
        _pilula(d, (90, y, W - 90, y + 110), cor)
        _centro(d, y + 28, txt, fonte(46), BRANCO)
    _centro(d, 1110, AVISO, fonte(34), AZUL)
    _centro(d, 1160, "#publi  •  links de afiliado", fonte(30), AZUL)
    return img.resize((W, H), Image.LANCZOS)
