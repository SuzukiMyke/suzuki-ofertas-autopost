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


def slide_capa_simples(titulo: str, n: int) -> Image.Image:
    """Capa sem foto de produto (quando nenhuma foto do dia tem cenário): título grande, logo e convite para arrastar."""
    img = Image.new("RGBA", (W, H), (1, 36, 90, 255))
    _gradiente(img, 0, H, (3, 78, 231), 120)
    d = ImageDraw.Draw(img)
    _logo(img, (W - 220) // 2, 170, 220)
    f = fonte("Inter-Black.otf", 96)
    linhas = _quebrar(d, titulo, f, W - 2 * M)[:4]
    for i, l in enumerate(linhas):
        d.text((W / 2, 560 + i * 112), l, font=f, fill="white", anchor="mm")
    fa = fonte("Inter-Black.otf", 44)
    t = "ARRASTE PARA O LADO  >"
    wt = d.textlength(t, font=fa)
    yb = 560 + len(linhas) * 112 + 60
    d.rounded_rectangle([W / 2 - wt / 2 - 40, yb, W / 2 + wt / 2 + 40, yb + 96], 48, fill=VERMELHO)
    d.text((W / 2, yb + 48), t, font=fa, fill="white", anchor="mm")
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
