"""Lâminas do carrossel 1080x1350: capa (foto de um produto + título), produtos (foto original + preço) e
último slide chamando para os canais. O 'Comente QUERO' aparece só no último slide."""
from PIL import Image, ImageDraw, ImageFilter

from artes.estudio import arte_estudio
from artes.original import arte_original, tem_cenario
from artes.render import LOGO
from montar_post_cena import AMARELO, AZUL, VERMELHO, W, fonte

H = 1350
M = 72


def _gradiente(img, y0, y1, cor, a_max):
    cam = Image.new("RGBA", (W, y1 - y0))
    d = ImageDraw.Draw(cam)
    for y in range(y1 - y0):
        d.line([(0, y), (W, y)], fill=cor + (int(a_max * (y / (y1 - y0)) ** 1.5),))
    img.alpha_composite(cam, (0, y0))


def _quebrar(d, texto, f, largura):
    linhas, atual = [], ""
    for pal in texto.split():
        t = (atual + " " + pal).strip()
        if d.textlength(t, font=f) <= largura:
            atual = t
        else:
            linhas.append(atual)
            atual = pal
    return linhas + [atual]


def _logo(img, x, y, L):
    lg = Image.open(LOGO).convert("RGB").resize((L, L), Image.LANCZOS)
    m = Image.new("L", (L, L), 0)
    ImageDraw.Draw(m).ellipse([0, 0, L - 1, L - 1], fill=255)
    img.paste(lg, (x, y), m)


def slide_capa(o: dict, foto: Image.Image, titulo: str, n: int) -> Image.Image:
    """Capa = produto nº 1 (foto original + preço) com o título sobre um degradê escuro em cima e o convite para arrastar."""
    img = arte_original(o, foto, "feed", rotulo=f"1 / {n}").convert("RGBA")
    topo = Image.new("RGBA", (W, 520))
    d0 = ImageDraw.Draw(topo)
    for y in range(520):
        d0.line([(0, y), (W, y)], fill=(1, 30, 80, int(240 * (1 - y / 520) ** 1.4)))
    img.alpha_composite(topo, (0, 0))
    d = ImageDraw.Draw(img)
    f = fonte("Inter-Black.otf", 84)
    linhas = _quebrar(d, titulo, f, W - 2 * M - 160)[:3]
    for i, l in enumerate(linhas):
        d.text((M, 120 + i * 96), l, font=f, fill="white", stroke_width=2, stroke_fill=(1, 30, 80))
    yb = 120 + len(linhas) * 96 + 12
    fa = fonte("Inter-Black.otf", 34)
    t = "ARRASTE PARA O LADO  >"
    wt = d.textlength(t, font=fa)
    d.rounded_rectangle([M, yb, M + wt + 56, yb + 68], 34, fill=VERMELHO)
    d.text((M + 28 + wt / 2, yb + 34), t, font=fa, fill="white", anchor="mm")
    return img.convert("RGB")


def slide_produto(o: dict, foto: Image.Image, i: int, n: int) -> Image.Image:
    """Foto com cenário: a original da loja + preço. Foto de fundo branco (estúdio): cartão da marca."""
    if tem_cenario(foto) and min(foto.size) >= 700:   # foto pequena não é esticada até 1080: vai no cartão, sem borrar
        return arte_original(o, foto, "feed", rotulo=f"{i} / {n}")
    return arte_estudio(o, foto, f"{i} / {n}")


def _estrela(d, cx, cy, r_ext, r_int, pontas, cor):
    import math
    pts = []
    for i in range(pontas * 2):
        ang = math.pi * i / pontas - math.pi / 2
        r = r_ext if i % 2 == 0 else r_int
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=cor)


def slide_capa_simples(titulo: str, n: int) -> Image.Image:
    """CAPA CHAMATIVA (pedido do dono, 02/12/2026): o carrossel não começa já com uma oferta. Sem foto de produto nem preço: selo amarelo
    com o número de achados, título grande e convite vermelho para arrastar."""
    img = Image.new("RGBA", (W, H), (1, 36, 90, 255))
    _gradiente(img, 0, H, (3, 78, 231), 150)
    faixas = Image.new("RGBA", (W, H), (0, 0, 0, 0))   # faixas diagonais discretas ao fundo (movimento sem atrapalhar o texto)
    df = ImageDraw.Draw(faixas)
    for k in range(-2, 6):
        x = k * 300
        df.polygon([(x, H), (x + 70, H), (x + 520, 0), (x + 450, 0)], fill=(254, 198, 24, 34))
    img.alpha_composite(faixas)
    d = ImageDraw.Draw(img)
    _logo(img, M, 70, 130)
    d.text((M + 160, 135), "@suzukiofertas", font=fonte("Inter-Black.otf", 40), fill=(190, 208, 245), anchor="lm")
    cx, cy = W - 250, 330   # selo com o número
    _estrela(d, cx, cy, 190, 150, 14, AMARELO)
    d.text((cx, cy - 30), str(n), font=fonte("Inter-Black.otf", 180), fill=AZUL, anchor="mm")
    d.text((cx, cy + 82), "ACHADOS" if "achad" in titulo.lower() else "OFERTAS", font=fonte("Inter-Black.otf", 34), fill=VERMELHO, anchor="mm")
    f = fonte("Inter-Black.otf", 112)
    linhas = _quebrar(d, titulo, f, W - 2 * M)[:3]
    y0 = 680
    for i, l in enumerate(linhas):
        d.text((M, y0 + i * 130), l, font=f, fill="white", anchor="lm", stroke_width=3, stroke_fill=(1, 30, 80))
    d.rectangle([M, y0 + len(linhas) * 130 - 20, M + 220, y0 + len(linhas) * 130 - 10], fill=AMARELO)
    fa = fonte("Inter-Black.otf", 46)
    t = "ARRASTE PARA O LADO  >"
    wt = d.textlength(t, font=fa)
    yb = H - 210
    d.rounded_rectangle([M, yb, M + wt + 80, yb + 104], 52, fill=VERMELHO)
    d.text((M + 40 + wt / 2, yb + 52), t, font=fa, fill="white", anchor="mm")
    return img.convert("RGB")


def slide_capa_natal(teto: int, n: int) -> Image.Image:
    """Capa de Natal (dono, 02/12/2026): sem produto nem preço de produto; imagem festiva e mensagem de impacto "PRESENTES DE NATAL / ATÉ R$ X"."""
    import math
    import random
    rnd = random.Random(2412)
    img = Image.new("RGBA", (W, H), (110, 0, 12, 255))
    cam = Image.new("RGBA", (W, H))
    dc = ImageDraw.Draw(cam)
    for y in range(H):   # degradê vermelho: mais claro no centro-alto, escuro nas bordas
        t = abs(y - 520) / 830
        dc.line([(0, y), (W, y)], fill=(215, 20, 38, int(255 * (1 - 0.55 * t))))
    img.alpha_composite(cam)
    bok = Image.new("RGBA", (W, H), (0, 0, 0, 0))   # luzinhas douradas desfocadas (bokeh)
    db = ImageDraw.Draw(bok)
    for _ in range(26):
        r = rnd.randint(18, 70)
        x, y = rnd.randint(0, W), rnd.randint(0, H)
        db.ellipse([x - r, y - r, x + r, y + r], fill=(255, 205, 90, rnd.randint(40, 95)))
    img.alpha_composite(bok.filter(ImageFilter.GaussianBlur(7)))
    neve = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dn = ImageDraw.Draw(neve)
    for _ in range(90):
        r = rnd.choice([3, 4, 5, 7, 9])
        x, y = rnd.randint(0, W), rnd.randint(0, H)
        dn.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, rnd.randint(150, 235)))
    img.alpha_composite(neve)
    d = ImageDraw.Draw(img)
    # bolas de Natal penduradas no topo
    for x, y, r, cor in [(150, 150, 70, (254, 198, 24)), (330, 100, 48, (255, 255, 255)), (760, 120, 58, (254, 198, 24)), (940, 190, 74, (255, 255, 255)), (570, 70, 34, (254, 198, 24))]:
        d.line([(x, 0), (x, y - r)], fill=(255, 225, 150), width=3)
        d.ellipse([x - r, y - r, x + r, y + r], fill=cor)
        d.ellipse([x - r * 0.55, y - r * 0.6, x - r * 0.15, y - r * 0.25], fill=(255, 255, 255, 255) if cor != (255, 255, 255) else (240, 240, 240))
        d.rectangle([x - r * 0.28, y - r - 14, x + r * 0.28, y - r + 4], fill=(150, 110, 20))
    cx = W / 2
    f1 = fonte("Inter-Black.otf", 136)
    f2 = fonte("Inter-Black.otf", 124)
    for texto, f, y in (("PRESENTES", f1, 390), ("DE NATAL", f2, 530)):
        d.text((cx + 5, y + 7), texto, font=f, fill=(70, 0, 8), anchor="mm")
        d.text((cx, y), texto, font=f, fill="white", anchor="mm")
    fb = fonte("Inter-Black.otf", 128)
    tb = f"ATÉ R$ {teto}"
    wb = d.textlength(tb, font=fb)
    d.rounded_rectangle([cx - wb / 2 - 70, 640, cx + wb / 2 + 70, 800], 80, fill=AMARELO)
    d.text((cx, 722), tb, font=fb, fill=(120, 0, 12), anchor="mm")
    # caixa de presente verde com laço dourado
    bx, by, bw, bh = cx - 190, 900, 380, 250
    d.rectangle([bx, by + 60, bx + bw, by + bh], fill=(0, 120, 70))
    d.rectangle([bx - 14, by + 30, bx + bw + 14, by + 90], fill=(0, 150, 88))
    d.rectangle([cx - 36, by + 30, cx + 36, by + bh], fill=(254, 198, 24))
    for lado in (-1, 1):   # laço
        d.ellipse([cx + lado * 120 - 90, by - 70, cx + lado * 120 + 90, by + 40], outline=(254, 198, 24), width=26)
    d.ellipse([cx - 34, by - 18, cx + 34, by + 50], fill=(254, 198, 24))
    fa = fonte("Inter-Black.otf", 42)
    ta = f"{n} IDEIAS  ·  ARRASTE  >"
    wa = d.textlength(ta, font=fa)
    d.rounded_rectangle([cx - wa / 2 - 44, 1195, cx + wa / 2 + 44, 1285], 45, fill=(0, 0, 0, 150) if False else (60, 0, 8))
    d.text((cx, 1240), ta, font=fa, fill="white", anchor="mm")
    return img.convert("RGB")


def slide_final(palavra: str = "QUERO") -> Image.Image:
    """Último slide: só o convite e o 'COMENTE QUERO' (o dono não quer explicar a DM nem listar os canais na imagem)."""
    img = Image.new("RGBA", (W, H), (1, 36, 90, 255))
    _gradiente(img, 0, H, (3, 78, 231), 120)
    d = ImageDraw.Draw(img)
    _logo(img, (W - 220) // 2, 250, 220)
    f = fonte("Inter-Black.otf", 100)
    for i, l in enumerate(("Quer não perder", "ofertas assim?")):
        d.text((W / 2, 640 + i * 116), l, font=f, fill="white", anchor="mm")
    d.rectangle([W / 2 - 100, 870, W / 2 + 100, 878], fill=AMARELO)
    fc = fonte("Inter-Black.otf", 80)
    t = f"COMENTE {palavra}"
    wt = d.textlength(t, font=fc)
    d.rounded_rectangle([W / 2 - wt / 2 - 56, 940, W / 2 + wt / 2 + 56, 1070], 65, fill=VERMELHO)
    d.text((W / 2, 1005), t, font=fc, fill="white", anchor="mm")
    d.text((W / 2, 1150), "SALVE PARA COMPRAR DEPOIS", font=fonte("Inter-Black.otf", 40), fill=AMARELO, anchor="mm")
    d.text((W / 2, H - 60), "@suzukiofertas", font=fonte("Inter-Medium.otf", 32), fill=(190, 208, 245), anchor="mm")
    return img.convert("RGB")


def resumo(slides: list[Image.Image], colunas: int = 5, largura_mini: int = 300) -> Image.Image:
    """Todas as lâminas lado a lado numa imagem só (para o dono ver o conjunto no Telegram)."""
    h_mini = round(largura_mini * H / W)
    linhas = -(-len(slides) // colunas)
    folha = Image.new("RGB", (colunas * (largura_mini + 8) + 8, linhas * (h_mini + 8) + 8), (20, 24, 32))
    for k, im in enumerate(slides):
        mini = im.resize((largura_mini, h_mini), Image.LANCZOS)
        folha.paste(mini, (8 + (k % colunas) * (largura_mini + 8), 8 + (k // colunas) * (h_mini + 8)))
    return folha
