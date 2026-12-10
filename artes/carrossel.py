"""Lâminas do carrossel 1080x1350: capa (foto de um produto + título), produtos (foto original + preço) e
último slide chamando para os canais. O 'Comente QUERO' aparece só no último slide."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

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


def _lapis(cor: tuple, comp: int = 360, larg: int = 46) -> Image.Image:
    """Lápis horizontal (ponta à direita) numa camada transparente; depois é girado e colado."""
    im = Image.new("RGBA", (comp + 40, larg + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    y0, y1 = 5, 5 + larg
    d.rectangle([40, y0, comp - 60, y1], fill=cor)
    d.rectangle([40, y0 + larg * 0.36, comp - 60, y0 + larg * 0.5], fill=tuple(min(255, c + 45) for c in cor))
    d.rectangle([14, y0, 40, y1], fill=(235, 130, 150))          # borracha
    d.rectangle([40, y0, 54, y1], fill=(190, 190, 200))          # metal
    d.polygon([(comp - 60, y0), (comp + 28, (y0 + y1) / 2), (comp - 60, y1)], fill=(244, 214, 170))   # madeira
    d.polygon([(comp + 2, (y0 + y1) / 2 - 8), (comp + 28, (y0 + y1) / 2), (comp + 2, (y0 + y1) / 2 + 8)], fill=cor)   # grafite/ponta
    return im


def _cola(img, camada, cx, cy, graus):
    r = camada.rotate(graus, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(r, (int(cx - r.width / 2), int(cy - r.height / 2)))


def slide_capa_tema(capa: str, kind: str, teto: int, n: int, linhas: tuple | None = None, selo: str | None = None, arvore: bool = False) -> Image.Image:
    """Capa de tema sazonal (dono, 02/12/2026): sem produto nem preço de produto; imagem festiva/temática e mensagem de impacto.
    capa = 'natal' | 'escolar'; kind = 'top' ("TOP 8", sem valor fixo) | 'ate' ("ATÉ R$ 50")."""
    import random
    rnd = random.Random(2412)
    natal = capa == "natal"
    img = Image.new("RGBA", (W, H), (110, 0, 12, 255) if natal else (1, 36, 90, 255))
    cam = Image.new("RGBA", (W, H))
    dc = ImageDraw.Draw(cam)
    cor_centro = (215, 20, 38) if natal else (3, 78, 231)
    for y in range(H):   # degradê: mais claro no centro-alto, escuro nas bordas
        dc.line([(0, y), (W, y)], fill=cor_centro + (int(255 * (1 - 0.55 * abs(y - 520) / 830)),))
    img.alpha_composite(cam)
    bok = Image.new("RGBA", (W, H), (0, 0, 0, 0))   # luzinhas desfocadas (bokeh)
    db = ImageDraw.Draw(bok)
    for _ in range(26):
        r = rnd.randint(18, 70)
        x, y = rnd.randint(0, W), rnd.randint(0, H)
        db.ellipse([x - r, y - r, x + r, y + r], fill=(255, 205, 90, rnd.randint(40, 95)))
    img.alpha_composite(bok.filter(ImageFilter.GaussianBlur(7)))
    neve = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dn = ImageDraw.Draw(neve)
    for _ in range(90 if natal else 40):
        r = rnd.choice([3, 4, 5, 7, 9])
        x, y = rnd.randint(0, W), rnd.randint(0, H)
        dn.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, rnd.randint(150, 235)) if natal else (254, 198, 24, rnd.randint(90, 160)))
    img.alpha_composite(neve)
    d = ImageDraw.Draw(img)
    cx = W / 2
    if natal:   # bolas de Natal penduradas no topo
        for x, y, r, cor in [(150, 150, 70, (254, 198, 24)), (330, 100, 48, (255, 255, 255)), (760, 120, 58, (254, 198, 24)), (940, 190, 74, (255, 255, 255)), (570, 70, 34, (254, 198, 24))]:
            d.line([(x, 0), (x, y - r)], fill=(255, 225, 150), width=3)
            d.ellipse([x - r, y - r, x + r, y + r], fill=cor)
            d.ellipse([x - r * 0.55, y - r * 0.6, x - r * 0.15, y - r * 0.25], fill=(255, 255, 255) if cor != (255, 255, 255) else (240, 240, 240))
            d.rectangle([x - r * 0.28, y - r - 14, x + r * 0.28, y - r + 4], fill=(150, 110, 20))
    else:       # lápis coloridos nos cantos do topo
        for cor, px, py, ang in [((254, 198, 24), 170, 130, -35), ((246, 2, 19), 930, 150, 215), ((0, 160, 90), 80, 330, -75), ((255, 255, 255), 1000, 360, 100)]:
            _cola(img, _lapis(cor, 300, 40), px, py, ang)
        d = ImageDraw.Draw(img)
    linhas = linhas or (("PRESENTES", "DE NATAL") if natal else ("MATERIAL", "ESCOLAR"))
    sombra = (70, 0, 8) if natal else (1, 20, 60)

    def _fit(texto, tam):   # reduz a fonte até o texto caber com folga nas laterais
        f = fonte("Inter-Black.otf", tam)
        while d.textlength(texto, font=f) > W - 170 and tam > 56:
            tam -= 4
            f = fonte("Inter-Black.otf", tam)
        return f
    if len(linhas) >= 3:   # frase longa: 3 linhas menores
        pos = [(linhas[0], 100, 335), (linhas[1], 100, 445), (linhas[2], 100, 555)]
    else:
        pos = [(linhas[0], 136, 390), (linhas[1], 124, 530)]
    for texto, tam, y in pos:
        f = _fit(texto, tam)
        d.text((cx + 5, y + 7), texto, font=f, fill=sombra, anchor="mm")
        d.text((cx, y), texto, font=f, fill="white", anchor="mm")
    tb = selo or (f"TOP {n}" if kind == "top" else f"ATÉ R$ {teto}")
    tam_b = 128
    fb = fonte("Inter-Black.otf", tam_b)
    while d.textlength(tb, font=fb) > W - 230 and tam_b > 50:   # frase do selo longa: reduz a fonte até caber
        tam_b -= 4
        fb = fonte("Inter-Black.otf", tam_b)
    wb = d.textlength(tb, font=fb)
    d.rounded_rectangle([cx - wb / 2 - 70, 640, cx + wb / 2 + 70, 800], 80, fill=AMARELO)
    d.text((cx, 722), tb, font=fb, fill=(120, 0, 12) if natal else AZUL, anchor="mm")
    if natal and arvore:   # árvore de Natal (tema de decoração), abaixo do selo
        for k, (larg, alt, linha) in enumerate([(370, 130, 1140), (290, 120, 1060), (210, 110, 980)]):
            d.polygon([(cx, linha - alt), (cx - larg / 2, linha), (cx + larg / 2, linha)], fill=(0, 125 + k * 16, 70))
        d.rectangle([cx - 34, 1138, cx + 34, 1180], fill=(120, 70, 20))
        _estrela(d, cx, 850, 40, 18, 5, AMARELO)
        for ox, oy, cor in [(-95, 1112, AMARELO), (80, 1118, (255, 255, 255)), (-50, 1040, (255, 255, 255)), (60, 1032, AMARELO), (0, 968, (246, 2, 19)), (-110, 1122, (246, 2, 19)), (120, 1108, (246, 2, 19))]:
            d.ellipse([cx + ox - 14, oy - 14, cx + ox + 14, oy + 14], fill=cor)
    elif natal:   # caixa de presente verde com laço dourado
        bx, by, bw, bh = cx - 190, 900, 380, 250
        d.rectangle([bx, by + 60, bx + bw, by + bh], fill=(0, 120, 70))
        d.rectangle([bx - 14, by + 30, bx + bw + 14, by + 90], fill=(0, 150, 88))
        d.rectangle([cx - 36, by + 30, cx + 36, by + bh], fill=(254, 198, 24))
        for lado in (-1, 1):
            d.ellipse([cx + lado * 120 - 90, by - 70, cx + lado * 120 + 90, by + 40], outline=(254, 198, 24), width=26)
        d.ellipse([cx - 34, by - 18, cx + 34, by + 50], fill=(254, 198, 24))
    else:       # caderno com espiral, linhas e dois lápis cruzados
        nx, ny, nw, nh = cx - 200, 880, 400, 290
        d.rounded_rectangle([nx, ny, nx + nw, ny + nh], 26, fill=(255, 255, 255))
        d.rounded_rectangle([nx, ny, nx + 70, ny + nh], 26, fill=(246, 2, 19))
        for k in range(7):
            d.ellipse([nx + 22, ny + 26 + k * 38, nx + 50, ny + 54 + k * 38], fill=(230, 230, 235))
        for k in range(6):
            d.line([(nx + 100, ny + 70 + k * 36), (nx + nw - 30, ny + 70 + k * 36)], fill=(170, 195, 245), width=4)
        d.text((nx + 100, ny + 36), "Volta às aulas", font=fonte("Inter-Black.otf", 34), fill=AZUL, anchor="lm")
        _cola(img, _lapis((254, 198, 24), 330, 44), cx + 215, ny + 190, 62)
        _cola(img, _lapis((0, 160, 90), 330, 44), cx - 215, ny + 190, 118)
        d = ImageDraw.Draw(img)
    fa = fonte("Inter-Black.otf", 42)
    unidade = "IDEIAS" if natal else "ITENS"
    ta = f"{n} {unidade}  ·  ARRASTE  >" if kind == "ate" else "ARRASTE PARA VER  >"
    wa = d.textlength(ta, font=fa)
    d.rounded_rectangle([cx - wa / 2 - 44, 1195, cx + wa / 2 + 44, 1285], 45, fill=(60, 0, 8) if natal else (0, 20, 60))
    d.text((cx, 1240), ta, font=fa, fill="white", anchor="mm")
    return img.convert("RGB")


FONTE_MARCA = Path(__file__).resolve().parent.parent / "brand" / "fontes" / "Anton-Regular.ttf"   # Anton (SIL OFL), condensada e forte; escolhida pelo dono em 03/12/2026


def fonte_marca(tam: int):
    """Fonte das capas: Anton (no repositório, igual no PC e no servidor); se faltar, cai na Inter/Arial de sempre."""
    try:
        return ImageFont.truetype(str(FONTE_MARCA), tam)
    except OSError:
        return fonte("Inter-Black.otf", tam)


CAPA_CREME = (255, 243, 222)   # cores da frase da capa (dono, 03/12/2026): creme e dourado, tirados da própria foto
CAPA_OURO = (255, 201, 60)


def slide_capa_foto(fundo, linha1: str, linha2: str, madeira_ate: int | None = None, altura_madeira: int = 330, tam_inicial: int = 132) -> Image.Image:
    """Capa com FOTO DE FUNDO feita pelo app do Gemini (sem texto) e frase curta por cima (dono, 02/12/2026: sem efeito que cubra a foto, texto pequeno).
    Se o fundo tem uma faixa de madeira no alto (`madeira_ate` = onde ela termina, em px na tela 1080x1350), ela é encurtada para `altura_madeira`:
    a cena sobe e fica maior, sobrando menos madeira abaixo da frase. NENHUM degradê sobre a foto."""
    bg = Image.open(fundo).convert("RGB")
    r = max(W / bg.width, H / bg.height)
    bg = bg.resize((int(bg.width * r) + 1, int(bg.height * r) + 1), Image.LANCZOS)
    x0, y0 = (bg.width - W) // 2, (bg.height - H) // 2
    img = bg.crop((x0, y0, x0 + W, y0 + H)).convert("RGBA")
    if madeira_ate and madeira_ate > altura_madeira:
        topo = img.crop((0, 0, W, altura_madeira))
        cena = img.crop((0, madeira_ate, W, H))
        s = (H - altura_madeira) / cena.height
        cena = cena.resize((int(W * s) + 1, H - altura_madeira), Image.LANCZOS)
        cena = cena.crop((cena.width - W, 0, cena.width, cena.height))   # ancora à direita (a árvore fica inteira)
        img = Image.new("RGBA", (W, H))
        img.paste(topo, (0, 0))
        img.paste(cena, (0, altura_madeira))
    d = ImageDraw.Draw(img)
    cx = W / 2
    if madeira_ate:   # com faixa de madeira curta o texto tem de caber nela
        tam_inicial = min(tam_inicial, 74)
    tam = tam_inicial
    margem = 240 if tam_inicial <= 74 else 150   # fundo liso: o texto pode crescer e ocupar mais a largura
    y1 = int(120 + tam_inicial * 0.45)
    y2 = int(y1 + tam_inicial * 1.3)
    f = fonte_marca(tam)

    def segmentos(linha: str):   # "*dourado*" = destaque; o resto é creme
        return [(p, CAPA_OURO if k % 2 else CAPA_CREME) for k, p in enumerate(linha.split("*")) if p]

    for linha, y in ((linha1, y1), (linha2, y2)):
        segs = segmentos(linha)
        while tam > 36:
            esp = d.textlength(" ", font=f)
            larg = sum(d.textlength(p.strip(), font=f) for p, _ in segs) + esp * (len(segs) - 1)
            if larg <= W - margem:
                break
            tam -= 2
            f = fonte_marca(tam)
        esp = d.textlength(" ", font=f)
        larg = sum(d.textlength(p.strip(), font=f) for p, _ in segs) + esp * (len(segs) - 1)
        x = cx - larg / 2
        for p, cor in segs:
            p = p.strip()
            d.text((x + 2, y + 3), p, font=f, fill=(25, 5, 5), anchor="lm")
            d.text((x, y), p, font=f, fill=cor, anchor="lm")
            x += d.textlength(p, font=f) + esp
    fa = fonte_marca(28)
    ta = "ARRASTE  >"
    wa = d.textlength(ta, font=fa)
    d.rounded_rectangle([W - 110 - wa - 46, H - 135, W - 110, H - 80], 27, fill=(120, 0, 12, 235))
    d.text((W - 110 - wa / 2 - 23, H - 107), ta, font=fa, fill="white", anchor="mm")
    return img.convert("RGB")


def _ajusta(d, texto: str, tam: int, largura: int, minimo: int = 40):
    """Fonte da marca (Anton) no maior tamanho, até `tam`, em que o texto cabe em `largura`."""
    f = fonte_marca(tam)
    while d.textlength(texto, font=f) > largura and tam > minimo:
        tam -= 2
        f = fonte_marca(tam)
    return f


def _logo_grande(img, cx: int, cy: int, lado: int, anel: int = 10):
    """Logo da marca em círculo grande, com anel branco e sombra (o dono achou o logo pequeno demais no último slide)."""
    sombra = Image.new("RGBA", (lado + 80, lado + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).ellipse([40, 54, 40 + lado, 54 + lado], fill=(0, 0, 0, 120))
    img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(14)), (cx - lado // 2 - 40, cy - lado // 2 - 40))
    ImageDraw.Draw(img).ellipse([cx - lado // 2 - anel, cy - lado // 2 - anel, cx + lado // 2 + anel, cy + lado // 2 + anel], fill=(255, 255, 255, 255))
    _logo(img, cx - lado // 2, cy - lado // 2, lado)


# Chamadas finais (CTA). PADRÃO = "pesquisa" (escolhida pelo dono em 03/12/2026); "dono" = texto ditado por ele antes. "pesquisa" = o que os perfis grandes de ofertas fazem (14 mil curtidas e 13 mil comentários):
# pedem "SEGUE ANTES DE COMENTAR" para o envio chegar certo. Texto próprio, sem copiar nenhum perfil.
VARIANTES_CTA = {
    "dono": ("pra receber o link", ["Atenção, já segue o perfil", "para economizar!"], None),
    "pesquisa": ("+ o número do achado", ["segue o perfil ANTES de comentar", "pro link chegar certinho"], "ATENÇÃO"),
}


def slide_final_forte(palavra: str = "QUERO", estilo: str = "marca", fundo=None, madeira_ate: int | None = None, variante: str = "pesquisa") -> Image.Image:
    """Último slide mais forte (dono, 03/12/2026: "muito fraquinho, logo pequenininho"): logo GRANDE, pergunta em letras grandes (Anton) e o
    'COMENTE ___' num botão enorme. estilo: 'marca' (azul da marca com faixas), 'amarelo' (fundo amarelo, alto contraste), 'foto' (foto de Natal como na capa)."""
    cx = W // 2
    if estilo == "foto" and fundo:
        bg = Image.open(fundo).convert("RGB")
        r = max(W / bg.width, H / bg.height)
        bg = bg.resize((int(bg.width * r) + 1, int(bg.height * r) + 1), Image.LANCZOS)
        x0, y0 = (bg.width - W) // 2, (bg.height - H) // 2
        img = bg.crop((x0, y0, x0 + W, y0 + H)).convert("RGBA")
        if madeira_ate and madeira_ate > 330:   # mesma madeira curta da capa
            topo, cena = img.crop((0, 0, W, 330)), img.crop((0, madeira_ate, W, H))
            s = (H - 330) / cena.height
            cena = cena.resize((int(W * s) + 1, H - 330), Image.LANCZOS)
            cena = cena.crop((cena.width - W, 0, cena.width, cena.height))
            img = Image.new("RGBA", (W, H))
            img.paste(topo, (0, 0))
            img.paste(cena, (0, 330))
        d = ImageDraw.Draw(img)
        for txt, y, cor in (("Quer receber", 150, CAPA_CREME), ("mais ideias assim?", 244, CAPA_OURO)):
            f = _ajusta(d, txt, 76, W - 260)
            d.text((cx + 2, y + 3), txt, font=f, fill=(25, 5, 5), anchor="mm")
            d.text((cx, y), txt, font=f, fill=cor, anchor="mm")
        _logo_grande(img, 215, 1150, 250)
        txt = f"COMENTE {palavra}"
        f = _ajusta(d, txt, 92, 540)
        wt = d.textlength(txt, font=f)
        d.rounded_rectangle([385, 1085, 385 + wt + 90, 1215], 65, fill=(200, 25, 40))
        d.text((385 + 45 + wt / 2, 1152), txt, font=f, fill="white", anchor="mm")
        d.text((385 + 45 + wt / 2, 1262), "e salve para ver depois", font=fonte_marca(40), fill=CAPA_CREME, anchor="mm")
        return img.convert("RGB")
    amarelo = estilo == "amarelo"
    img = Image.new("RGBA", (W, H), (254, 198, 24, 255) if amarelo else (1, 36, 90, 255))
    if not amarelo:
        _gradiente(img, 0, H, (3, 78, 231), 150)
    faixas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    df = ImageDraw.Draw(faixas)
    for k in range(-2, 6):
        x = k * 300
        df.polygon([(x, H), (x + 80, H), (x + 530, 0), (x + 450, 0)], fill=(246, 2, 19, 55) if amarelo else (254, 198, 24, 38))
    img.alpha_composite(faixas)
    d = ImageDraw.Draw(img)
    _logo_grande(img, cx, 305, 420)
    cor_texto, cor_dest = ((1, 45, 107), (246, 2, 19)) if amarelo else ("white", AMARELO)
    # Texto do dono (03/12/2026): COMENTE "PALAVRA" / que te envio o link / e segue o perfil para não perder ofertas assim (sem citar o @: a pessoa já está no perfil)
    f = _ajusta(d, "COMENTE", 130, W - 240)
    d.text((cx + 4, 636), "COMENTE", font=f, fill=(0, 0, 0, 90) if not amarelo else (120, 90, 0), anchor="mm")
    d.text((cx, 630), "COMENTE", font=f, fill=cor_texto, anchor="mm")
    txt = f"“{palavra}”"
    f = _ajusta(d, txt, 150, W - 260)
    wt = d.textlength(txt, font=f)
    d.rounded_rectangle([cx - wt / 2 - 70, 720, cx + wt / 2 + 70, 910], 90, fill=(246, 2, 19) if amarelo else AMARELO)
    d.text((cx, 818), txt, font=f, fill="white" if amarelo else (1, 45, 107), anchor="mm")
    pedido, linhas, etiqueta = VARIANTES_CTA.get(variante, VARIANTES_CTA["pesquisa"])
    f = _ajusta(d, pedido, 78, W - 240)
    d.text((cx, 1010), pedido, font=f, fill=cor_texto, anchor="mm")
    if not etiqueta:
        d.rectangle([cx - 90, 1075, cx + 90, 1083], fill=cor_dest)
    y0 = 1160
    if etiqueta:   # etiqueta vermelha "ATENÇÃO" acima das linhas
        fe = fonte_marca(40)
        we = d.textlength(etiqueta, font=fe)
        d.rounded_rectangle([cx - we / 2 - 30, 1092, cx + we / 2 + 30, 1152], 30, fill=(246, 2, 19))
        d.text((cx, 1122), etiqueta, font=fe, fill="white", anchor="mm")
        y0 = 1197
    for k, linha in enumerate(linhas):
        f = _ajusta(d, linha, 62, W - 200)
        d.text((cx, y0 + k * 72), linha, font=f, fill=cor_dest, anchor="mm")
    return img.convert("RGB")


def slide_final(palavra: str = "QUERO", variante: str = "pesquisa") -> Image.Image:
    """Último slide de todos os carrosséis: estilo 'marca' (azul, logo grande) com COMENTE "PALAVRA" / que te envio o link / e segue o perfil (texto do dono, 03/12/2026)."""
    return slide_final_forte(palavra, "marca", variante=variante)


def resumo(slides: list[Image.Image], colunas: int = 5, largura_mini: int = 300) -> Image.Image:
    """Todas as lâminas lado a lado numa imagem só (para o dono ver o conjunto no Telegram)."""
    h_mini = round(largura_mini * H / W)
    linhas = -(-len(slides) // colunas)
    folha = Image.new("RGB", (colunas * (largura_mini + 8) + 8, linhas * (h_mini + 8) + 8), (20, 24, 32))
    for k, im in enumerate(slides):
        mini = im.resize((largura_mini, h_mini), Image.LANCZOS)
        folha.paste(mini, (8 + (k % colunas) * (largura_mini + 8), 8 + (k // colunas) * (h_mini + 8)))
    return folha
