"""Capa "Achados" (carrossel de achados): fundo de promoção + lupa em cima de uma etiqueta de preço (a ideia de "achar" a oferta).
Feita por código em cima de um fundo pronto (sem texto), no tamanho 1080x1350 do carrossel. Sem número de produtos (regra do dono, 06/12/2026)."""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

BASE = Path(__file__).resolve().parent.parent
ANTON = BASE / "brand" / "fontes" / "Anton-Regular.ttf"
W, H = 1080, 1350
AZUL_ESC, AMARELO, VERMELHO, BRANCO = (1, 30, 80), (254, 198, 24), (246, 2, 19), (255, 255, 255)


def _fonte(tam: int):
    from PIL import ImageFont
    return ImageFont.truetype(str(ANTON), tam)


def _fundo(caminho) -> Image.Image:
    bg = Image.open(caminho).convert("RGB")
    r = max(W / bg.width, H / bg.height)
    bg = bg.resize((int(bg.width * r) + 1, int(bg.height * r) + 1), Image.LANCZOS)
    x0, y0 = (bg.width - W) // 2, (bg.height - H) // 2
    return bg.crop((x0, y0, x0 + W, y0 + H)).convert("RGBA")


def _texto_3d(img: Image.Image, xy, texto: str, tam: int, cor=BRANCO, profundidade: int = 14) -> None:
    """Letras grossas com extrusão azul-marinho e contorno amarelo fino: estilo de promoção, legível no celular."""
    d = ImageDraw.Draw(img)
    f = _fonte(tam)
    x, y = xy
    for k in range(profundidade, 0, -1):
        d.text((x, y + k), texto, font=f, fill=AZUL_ESC, anchor="mm", stroke_width=10, stroke_fill=AZUL_ESC)
    d.text((x, y), texto, font=f, fill=cor, anchor="mm", stroke_width=10, stroke_fill=AMARELO)


def _lupa(tam: int = 560) -> Image.Image:
    """Lupa (aro amarelo, cabo vermelho) com uma etiqueta de desconto vermelha dentro. Desenhada em 2x e reduzida (bordas lisas)."""
    s = 2
    T = tam * s
    img = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy, R = int(T * 0.40), int(T * 0.40), int(T * 0.33)
    ang = math.radians(45)
    # cabo
    x1, y1 = cx + R * math.cos(ang), cy + R * math.sin(ang)
    x2, y2 = cx + (R + T * 0.30) * math.cos(ang), cy + (R + T * 0.30) * math.sin(ang)
    d.line([(x1, y1), (x2, y2)], fill=AZUL_ESC, width=int(T * 0.15))
    d.line([(x1, y1), (x2, y2)], fill=VERMELHO, width=int(T * 0.11))
    for (px, py), cor, rr in (((x2, y2), AZUL_ESC, T * 0.075), ((x2, y2), VERMELHO, T * 0.055)):   # ponta arredondada
        d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=cor)
    # vidro e aro
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(120, 190, 255, 60))
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=AZUL_ESC, width=int(T * 0.075))
    d.ellipse([cx - R + 6 * s, cy - R + 6 * s, cx + R - 6 * s, cy + R - 6 * s], outline=AMARELO, width=int(T * 0.05))
    # etiqueta dentro do vidro
    r2 = int(R * 0.62)
    pts = [(cx - r2, cy - r2 * 0.55), (cx + r2 * 0.35, cy - r2 * 0.55), (cx + r2, cy), (cx + r2 * 0.35, cy + r2 * 0.55), (cx - r2, cy + r2 * 0.55)]
    d.polygon(pts, fill=VERMELHO, outline=BRANCO)
    d.line(pts + [pts[0]], fill=BRANCO, width=int(T * 0.012))
    d.ellipse([cx + r2 * 0.62 - 11 * s, cy - 11 * s, cx + r2 * 0.62 + 11 * s, cy + 11 * s], fill=BRANCO, outline=AZUL_ESC, width=3 * s)   # furo da etiqueta
    d.text((cx - r2 * 0.18, cy + 6 * s), "%", font=_fonte(int(R * 0.62)), fill=BRANCO, anchor="mm")
    # brilho do vidro
    d.arc([cx - R * 0.8, cy - R * 0.8, cx + R * 0.8, cy + R * 0.8], 200, 250, fill=(255, 255, 255, 230), width=int(T * 0.02))
    return img.resize((tam, tam), Image.LANCZOS)


def capa_achados(fundo, linha2: str = "até R$ 30") -> Image.Image:
    """`fundo`: arquivo de imagem sem texto. `linha2`: faixa amarela (ex.: "até R$ 30"); vazia = só ACHADOS, sem faixa."""
    img = _fundo(fundo)
    sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).ellipse([200, 1000, 880, 1110], fill=(0, 0, 0, 110))
    img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(30)))
    _texto_3d(img, (W / 2, 215), "ACHADOS", 250)
    if linha2:
        d = ImageDraw.Draw(img)
        f = _fonte(98)
        w = d.textlength(linha2.upper(), font=f)
        d.rounded_rectangle([W / 2 - w / 2 - 50, 385, W / 2 + w / 2 + 50, 505], 24, fill=AMARELO, outline=AZUL_ESC, width=6)
        d.text((W / 2, 447), linha2.upper(), font=f, fill=AZUL_ESC, anchor="mm")
    lupa = _lupa(620)
    img.alpha_composite(lupa, ((W - 620) // 2 - 10, 540))
    d = ImageDraw.Draw(img)
    fa = _fonte(54)
    t = "ARRASTE PARA VER  >>>"
    wt = d.textlength(t, font=fa)
    d.rounded_rectangle([W / 2 - wt / 2 - 50, 1170, W / 2 + wt / 2 + 50, 1268], 49, fill=VERMELHO, outline=BRANCO, width=5)
    d.text((W / 2, 1220), t, font=fa, fill=BRANCO, anchor="mm")
    return img.convert("RGB")


# ---- Variações limpas sobre foto real (dono, 09/12/2026: "foto realista e limpa", sem desenho nem excesso de cor) ----
def _ajustar(d, texto, tam, largura):
    while tam > 40 and d.textlength(texto, font=_fonte(tam)) > largura:
        tam -= 2
    return _fonte(tam)


def _sombra(d, xy, texto, f, cor, ancora):
    d.text((xy[0] + 3, xy[1] + 4), texto, font=f, fill=(15, 15, 30), anchor=ancora)
    d.text(xy, texto, font=f, fill=cor, anchor=ancora)


def capa_foto(fundo, linha1: str = "Achados", linha2: str = "até R$ 30", layout: str = "centro", espelhar: bool = False) -> Image.Image:
    """Foto real de fundo + título. layouts: centro (título no alto), esquerda (alinhado à esquerda com barra amarela), faixa (faixa azul-marinho lisa no alto),
    baixo (título embaixo sobre faixa lisa), selo (título no alto e selo amarelo redondo com a segunda linha)."""
    linha1, linha2 = linha1.replace("*", "").strip(), linha2.replace("*", "").strip()   # "*dourado*" do título antigo: aqui a 2ª linha já é amarela
    img = _fundo(fundo)
    if espelhar:   # outra volta do rodízio: a mesma foto, espelhada
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
    d = ImageDraw.Draw(img)
    CREME = (255, 248, 235)
    if layout == "centro":
        f = _ajustar(d, linha1, 190, W - 200); _sombra(d, (W / 2, 150), linha1, f, CREME, "mm")
        f2 = _ajustar(d, linha2, 120, W - 240); _sombra(d, (W / 2, 290), linha2, f2, AMARELO, "mm")
    elif layout == "esquerda":
        d.rectangle([70, 90, 86, 430], fill=AMARELO)
        f = _ajustar(d, linha1, 200, W - 260); _sombra(d, (120, 170), linha1, f, CREME, "lm")
        f2 = _ajustar(d, linha2, 120, W - 260); _sombra(d, (120, 330), linha2, f2, AMARELO, "lm")
    elif layout == "faixa":
        d.rectangle([0, 0, W, 350], fill=AZUL_ESC)
        d.rectangle([0, 350, W, 362], fill=AMARELO)
        f = _ajustar(d, linha1, 190, W - 200); d.text((W / 2, 135), linha1, font=f, fill=BRANCO, anchor="mm")
        f2 = _ajustar(d, linha2, 110, W - 240); d.text((W / 2, 270), linha2, font=f2, fill=AMARELO, anchor="mm")
    elif layout == "baixo":
        d.rectangle([0, H - 380, W, H], fill=AZUL_ESC)
        d.rectangle([0, H - 392, W, H - 380], fill=AMARELO)
        f = _ajustar(d, linha1, 190, W - 200); d.text((W / 2, H - 265), linha1, font=f, fill=BRANCO, anchor="mm")
        f2 = _ajustar(d, linha2, 110, W - 240); d.text((W / 2, H - 120), linha2, font=f2, fill=AMARELO, anchor="mm")
    else:  # selo
        f = _ajustar(d, linha1, 200, W - 200); _sombra(d, (W / 2, 160), linha1, f, CREME, "mm")
        r = 170; cx, cy = W - 230, 520
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=AMARELO, outline=AZUL_ESC, width=8)
        partes = linha2.split(" ", 1)
        f2 = _ajustar(d, partes[-1], 96, 2 * r - 50)
        d.text((cx, cy - 40), partes[0].upper(), font=_fonte(60), fill=AZUL_ESC, anchor="mm")
        d.text((cx, cy + 40), partes[-1], font=f2, fill=AZUL_ESC, anchor="mm")
    fa = _fonte(40); t = "ARRASTE PARA VER  >"
    wt = d.textlength(t, font=fa)
    y0 = 1190 if layout != "baixo" else 80
    if layout != "baixo":
        d.rounded_rectangle([W / 2 - wt / 2 - 40, y0, W / 2 + wt / 2 + 40, y0 + 80], 40, fill=AZUL_ESC, outline=BRANCO, width=3)
        d.text((W / 2, y0 + 40), t, font=fa, fill=BRANCO, anchor="mm")
    return img.convert("RGB")


def melhor_foto(fotos: list) -> "Image.Image":
    """A foto real do lote com mais resolução (a mesma que vai num dos slides de produto): serve melhor de capa."""
    return max(fotos, key=lambda im: im.width * im.height)


def capa_produto(foto: Image.Image, linha1: str, linha2: str, preco_txt: str = "") -> Image.Image:
    """Capa com FOTO REAL de um produto do carrossel (dono, 13/12/2026: capas de cena genérica ficaram com 0 curtidas): fundo = a própria foto
    ampliada e borrada, a foto nítida larga no meio, frase curta de curiosidade em cima e 'a partir de R$ X' (menor preço do lote, da API) embaixo."""
    foto = foto.convert("RGB")
    r = max(W / foto.width, H / foto.height)
    bg = foto.resize((int(foto.width * r) + 1, int(foto.height * r) + 1), Image.LANCZOS)
    x0, y0 = (bg.width - W) // 2, (bg.height - H) // 2
    img = bg.crop((x0, y0, x0 + W, y0 + H)).filter(ImageFilter.GaussianBlur(26)).convert("RGBA")
    img = Image.alpha_composite(img, Image.new("RGBA", (W, H), (1, 20, 55, 120)))
    lado = 760
    r2 = lado / max(foto.width, foto.height)
    nit = foto.resize((max(1, int(foto.width * r2)), max(1, int(foto.height * r2))), Image.LANCZOS).convert("RGBA")
    cx, cy = (W - nit.width) // 2, 345 + (lado - nit.height) // 2
    img.paste(nit, (cx, cy))
    d = ImageDraw.Draw(img)
    d.rectangle([70, 70, 86, 330], fill=AMARELO)
    f = _ajustar(d, linha1, 120, W - 260); _sombra(d, (120, 140), linha1, f, (255, 248, 235), "lm")
    f2 = _ajustar(d, linha2, 84, W - 260); _sombra(d, (120, 250), linha2, f2, AMARELO, "lm")
    if preco_txt:
        fp = _ajustar(d, preco_txt, 64, W - 200)
        wp = d.textlength(preco_txt, font=fp)
        d.rounded_rectangle([W / 2 - wp / 2 - 40, 1120, W / 2 + wp / 2 + 40, 1210], 45, fill=AMARELO, outline=AZUL_ESC, width=5)
        d.text((W / 2, 1165), preco_txt, font=fp, fill=AZUL_ESC, anchor="mm")
    fa = _fonte(40); t = "ARRASTE PARA VER  >"
    wt = d.textlength(t, font=fa)
    d.rounded_rectangle([W / 2 - wt / 2 - 40, 1240, W / 2 + wt / 2 + 40, 1320], 40, fill=AZUL_ESC, outline=BRANCO, width=3)
    d.text((W / 2, 1280), t, font=fa, fill=BRANCO, anchor="mm")
    return img.convert("RGB")
