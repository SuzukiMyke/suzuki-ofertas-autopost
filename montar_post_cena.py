"""Monta o post 1080x1350 em cima da cena gerada pela IA.
Uso: python montar_post_cena.py cena.jpg saida.png"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1350
AZUL, VERMELHO, AMARELO = (1, 45, 107), (246, 2, 19), (254, 198, 24)
F = "/usr/share/fonts/opentype/inter/"
WIN = {"Inter-ExtraBold.otf": "ariblk.ttf", "Inter-Black.otf": "ariblk.ttf",
       "Inter-Medium.otf": "arial.ttf", "Inter-Bold.otf": "arialbd.ttf"}  # plano B no Windows (sem a fonte Inter)
def fonte(n, t):
    try:
        return ImageFont.truetype(F + n, t)
    except OSError:
        return ImageFont.truetype("C:/Windows/Fonts/" + WIN[n], t)

def gradiente(h, de_cima, cor, a_max):
    g = Image.new("RGBA", (W, h))
    d = ImageDraw.Draw(g)
    for y in range(h):
        t = (1 - y / h) if de_cima else (y / h)
        d.line([(0, y), (W, y)], fill=cor + (int(a_max * t ** 1.6),))
    return g

def montar(cena, saida, gancho="Omelete sem óleo?", preco="POR R$ 105,90", desc="-29%", cta="COMENTE QUERO"):
    im = Image.open(cena).convert("RGB")
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((x, y, x + W, y + H)).convert("RGBA")
    im.alpha_composite(gradiente(380, True, AZUL, 235), (0, 0))
    im.alpha_composite(gradiente(300, False, AZUL, 215), (0, H - 300))
    d = ImageDraw.Draw(im)

    # gancho (topo)
    d.text((60, 62), gancho, font=fonte("Inter-ExtraBold.otf", 78), fill="white",
           stroke_width=0)
    d.rectangle([62, 168, 222, 175], fill=AMARELO)

    # etiqueta de preço (base, esquerda)
    fp, fd = fonte("Inter-Black.otf", 46), fonte("Inter-Black.otf", 40)
    wp = d.textlength(preco, font=fp); wd = d.textlength(desc, font=fd)
    x0, y0, h_et = 60, H - 236, 92
    d.rounded_rectangle([x0, y0, x0 + 34 + wp + 34, y0 + h_et], 22, fill=AMARELO)
    d.text((x0 + 34, y0 + h_et / 2), preco, font=fp, fill=AZUL, anchor="lm")
    xs = x0 + 34 + wp + 34 + 14
    d.rounded_rectangle([xs, y0, xs + 28 + wd + 28, y0 + h_et], 22, fill=VERMELHO)
    d.text((xs + 28, y0 + h_et / 2), desc, font=fd, fill="white", anchor="lm")

    # aviso
    d.text((62, H - 104), "Preço sujeito a alteração", font=fonte("Inter-Medium.otf", 32),
           fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=AZUL + (255,))

    # pedido de ação (base, direita)
    if cta:
        fc = fonte("Inter-Black.otf", 34)
        wc = d.textlength(cta, font=fc)
        xc, yc, hc = W - 60 - (wc + 56), H - 118, 70
        d.rounded_rectangle([xc, yc, xc + wc + 56, yc + hc], 35, fill="white")
        d.text((xc + 28, yc + hc / 2), cta, font=fc, fill=AZUL, anchor="lm")

    # logo pequeno (círculo, topo direito, longe do produto)
    L = 150
    lg = Image.open("brand/logo-suzuki-ofertas.png").convert("RGB").resize((L, L), Image.LANCZOS)
    m = Image.new("L", (L, L), 0); ImageDraw.Draw(m).ellipse([0, 0, L - 1, L - 1], fill=255)
    im.paste(lg, (W - 60 - L, 56), m)
    im.convert("RGB").save(saida, quality=95)

if __name__ == "__main__":
    montar(*sys.argv[1:3])
