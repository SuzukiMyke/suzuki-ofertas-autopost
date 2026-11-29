"""Arte 'destaque' 1080x1350: gancho grande no topo, produto REAL enorme sobre fundo na cor do produto,
selo de desconto, etiqueta de preço e 'Comente QUERO'. Poucos elementos, feita para parar o dedo no feed."""
import math

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from artes.estilos import nome_exibicao
from artes.render import AVISO, LOGO, reais
from montar_post_cena import AMARELO, AZUL, H, VERMELHO, W, fonte

M = 76  # margem lateral de segurança (a grade do perfil corta as bordas)
MAX_PALAVRAS_GANCHO = 10


def _cor_dominante(rec: Image.Image) -> tuple:
    pq = rec.copy()
    pq.thumbnail((80, 80))
    px = [p[:3] for p in pq.getdata() if p[3] > 200]
    if not px:
        return (1, 78, 231)
    r, g, b = (sum(c[i] for c in px) / len(px) for i in range(3))
    m = (r + g + b) / 3
    # realça a cor (saturação) e evita cinza/preto: mistura com azul vivo da marca
    r, g, b = (max(0, min(255, m + (c - m) * 1.7)) for c in (r, g, b))
    return tuple(int(0.55 * c + 0.45 * a) for c, a in zip((r, g, b), (3, 78, 231)))


def _fundo_claro(cor) -> Image.Image:
    topo, base = (252, 250, 246), (222, 228, 240)
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(topo, base)))
    halo = Image.new("RGB", (W, H), (0, 0, 0))
    ImageDraw.Draw(halo).ellipse([140, 380, W - 140, 1100], fill=tuple(int(c * 0.35) for c in cor))
    halo = halo.filter(ImageFilter.GaussianBlur(170))
    return ImageChops.screen(img, halo)


def _fundo(cor) -> Image.Image:
    topo, base = (2, 22, 66), tuple(int(c * 0.55) for c in cor)
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * t) for a, b in zip(topo, base)))
    brilho = Image.new("RGB", (W, H), (0, 0, 0))
    ImageDraw.Draw(brilho).ellipse([90, 330, W - 90, 1130], fill=tuple(min(255, int(c * 1.5)) for c in cor))
    brilho = brilho.filter(ImageFilter.GaussianBlur(150))
    return ImageChops.screen(img, brilho)


def _quebrar(d, texto, largura):
    """Quebra o gancho em no máximo 2 linhas que caibam na largura (encolhe a fonte até caber)."""
    for tam in range(84, 47, -4):
        f = fonte("Inter-Black.otf", tam)
        linhas, atual = [], ""
        for pal in texto.replace("\n", " ").split():
            teste = (atual + " " + pal).strip()
            if d.textlength(teste, font=f) <= largura:
                atual = teste
            else:
                linhas.append(atual)
                atual = pal
        linhas.append(atual)
        if len(linhas) <= 2 and all(d.textlength(l, font=f) <= largura for l in linhas):
            return linhas, f
    raise ValueError(f"Gancho não cabe em 2 linhas: {texto!r}")


def _selo(img, cx, cy, texto):
    d = ImageDraw.Draw(img)
    pts = []
    for i in range(36):
        r = 118 if i % 2 == 0 else 98
        a = math.pi * 2 * i / 36 - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill="white")
    d.ellipse([cx - 92, cy - 92, cx + 92, cy + 92], fill=VERMELHO)
    d.text((cx, cy + 2), texto, font=fonte("Inter-Black.otf", 62), fill="white", anchor="mm")


def arte_destaque(o: dict, rec: Image.Image, gancho: str | None = None, claro: bool = False) -> Image.Image:
    cor = _cor_dominante(rec)
    img = (_fundo_claro(cor) if claro else _fundo(cor)).convert("RGBA")
    d = ImageDraw.Draw(img)

    # produto grande, com sombra no chão
    box_w, box_h, base_y = 900, 720, 1085
    s = min(box_w / rec.width, box_h / rec.height)
    prod = rec.resize((round(rec.width * s), round(rec.height * s)), Image.LANCZOS)
    cx = W // 2
    sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).ellipse([cx - prod.width // 2 + 40, base_y - 22, cx + prod.width // 2 - 40, base_y + 38],
                                   fill=(0, 0, 0, 150))
    img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(26)))
    img.alpha_composite(prod, (cx - prod.width // 2, base_y - prod.height))

    # gancho (topo, até 2 linhas) + sublinhado amarelo
    gancho = gancho or f"{nome_exibicao(o)}\ncom {o['desconto_pct']:.0f}% OFF"
    if len(gancho.split()) > MAX_PALAVRAS_GANCHO:
        raise ValueError(f"Gancho com mais de {MAX_PALAVRAS_GANCHO} palavras: {gancho!r}")
    linhas, f = _quebrar(d, gancho, W - M - 190 - M)  # deixa o espaço do logo livre
    passo = f.size + 12
    for i, l in enumerate(linhas):
        d.text((M, 60 + i * passo), l, font=f, fill=(1, 45, 107) if claro else "white",
               stroke_width=0 if claro else 3, stroke_fill=(2, 22, 66))
    d.rectangle([M + 2, 60 + len(linhas) * passo + 4, M + 172, 60 + len(linhas) * passo + 12], fill=AMARELO)

    # logo (círculo, canto direito)
    L = 140
    lg = Image.open(LOGO).convert("RGB").resize((L, L), Image.LANCZOS)
    m = Image.new("L", (L, L), 0)
    ImageDraw.Draw(m).ellipse([0, 0, L - 1, L - 1], fill=255)
    img.paste(lg, (W - M - L, 52), m)

    # faixa de baixo: preço, CTA e aviso
    faixa = Image.new("RGBA", (W, 250), (0, 0, 0, 0))
    ImageDraw.Draw(faixa).rounded_rectangle([0, 0, W, 330], 46, fill=(1, 30, 80, 245))
    img.alpha_composite(faixa, (0, H - 250))
    d = ImageDraw.Draw(img)
    if o.get("preco_original"):
        t = f"DE {reais(o['preco_original'])}"
        fd = fonte("Inter-Medium.otf", 34)
        d.text((M, H - 226), t, font=fd, fill=(190, 208, 245))
        w = d.textlength(t, font=fd)
        d.line([(M - 4, H - 208), (M + 4 + w, H - 208)], fill=VERMELHO, width=5)
        if o["desconto_pct"] >= 5:  # etiqueta ao lado do "DE", fora do produto
            ft = fonte("Inter-Black.otf", 34)
            tx = f"-{o['desconto_pct']:.0f}%"
            wt = d.textlength(tx, font=ft)
            x0 = M + w + 24
            d.rounded_rectangle([x0, H - 244, x0 + wt + 36, H - 192], 14, fill=VERMELHO)
            d.text((x0 + 18 + wt / 2, H - 218), tx, font=ft, fill="white", anchor="mm")
    fc = fonte("Inter-Black.otf", 38)
    cta = "COMENTE QUERO"
    wc = d.textlength(cta, font=fc)
    xc = W - M - wc - 64
    tam = 124  # o preço encolhe até caber ao lado do botão (preços de 3 dígitos são mais largos)
    while tam > 70 and d.textlength(reais(o["preco"]), font=fonte("Inter-Black.otf", tam)) > xc - M - 24:
        tam -= 4
    d.text((M, H - 120), reais(o["preco"]), font=fonte("Inter-Black.otf", tam), fill=AMARELO, anchor="lm")
    d.rounded_rectangle([xc, H - 190, W - M, H - 108], 41, fill=VERMELHO)
    d.text(((xc + W - M) / 2, H - 149), cta, font=fc, fill="white", anchor="mm")
    d.text(((xc + W - M) / 2, H - 76), AVISO, font=fonte("Inter-Medium.otf", 28), fill=(190, 208, 245), anchor="mm")
    return img.convert("RGB")


def arte_minima(o: dict, rec: Image.Image, gancho: str | None = None, cta: bool = True,
                rotulo: str | None = None) -> Image.Image:
    """Versão enxuta: fundo claro, título curto, produto grande e uma etiqueta de preço.
    cta=True mostra 'Comente QUERO'; no carrossel só o último slide leva o pedido (cta=False, com `rotulo` tipo '1 / 8')."""
    cor = _cor_dominante(rec)
    img = _fundo_claro(cor).convert("RGBA")
    d = ImageDraw.Draw(img)
    gancho = gancho or f"{nome_exibicao(o)}\ncom {o['desconto_pct']:.0f}% OFF"
    if len(gancho.split()) > MAX_PALAVRAS_GANCHO:
        raise ValueError(f"Gancho com mais de {MAX_PALAVRAS_GANCHO} palavras: {gancho!r}")
    linhas, f = _quebrar(d, gancho, W - M - 190 - M)
    passo = f.size + 12
    for i, l in enumerate(linhas):
        d.text((M, 60 + i * passo), l, font=f, fill=(1, 45, 107))
    d.rectangle([M + 2, 60 + len(linhas) * passo + 4, M + 172, 60 + len(linhas) * passo + 12], fill=AMARELO)
    L = 130
    lg = Image.open(LOGO).convert("RGB").resize((L, L), Image.LANCZOS)
    m = Image.new("L", (L, L), 0)
    ImageDraw.Draw(m).ellipse([0, 0, L - 1, L - 1], fill=255)
    img.paste(lg, (W - M - L, 52), m)

    # produto grande, com sombra suave no chão
    box_w, box_h, base_y = 930, 790, 1120
    s = min(box_w / rec.width, box_h / rec.height)
    prod = rec.resize((round(rec.width * s), round(rec.height * s)), Image.LANCZOS)
    cx = W // 2
    sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).ellipse([cx - prod.width // 2 + 60, base_y - 16, cx + prod.width // 2 - 60, base_y + 30], fill=(0, 0, 0, 70))
    img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(22)))
    img.alpha_composite(prod, (cx - prod.width // 2, base_y - prod.height))

    # etiqueta de preço (esquerda) e pedido de ação (direita), em linha, no rodapé
    d = ImageDraw.Draw(img)
    preco = reais(o["preco"])
    fp = fonte("Inter-Black.otf", 74)
    wp = d.textlength(preco, font=fp)
    y0, hh = H - 190, 108
    d.rounded_rectangle([M, y0, M + wp + 64, y0 + hh], 30, fill=(1, 45, 107))
    d.text((M + 32, y0 + hh / 2), preco, font=fp, fill=AMARELO, anchor="lm")
    if o["desconto_pct"] >= 5:
        ft = fonte("Inter-Black.otf", 30)
        tx = f"-{o['desconto_pct']:.0f}%"
        wt = d.textlength(tx, font=ft)
        x0 = M + wp + 64 - wt - 30
        d.rounded_rectangle([x0, y0 - 24, x0 + wt + 28, y0 + 22], 12, fill=VERMELHO)
        d.text((x0 + 14 + wt / 2, y0 - 1), tx, font=ft, fill="white", anchor="mm")
    if cta:
        fc = fonte("Inter-Black.otf", 34)
        texto = "COMENTE QUERO"
        wc = d.textlength(texto, font=fc)
        d.rounded_rectangle([W - M - wc - 56, y0 + 14, W - M, y0 + hh - 14], 40, fill=VERMELHO)
        d.text((W - M - wc / 2 - 28, y0 + hh / 2), texto, font=fc, fill="white", anchor="mm")
    elif rotulo:
        fr = fonte("Inter-Black.otf", 34)
        wr = d.textlength(rotulo, font=fr)
        d.rounded_rectangle([W - M - wr - 56, y0 + 22, W - M, y0 + hh - 22], 34, outline=(1, 45, 107), width=4)
        d.text((W - M - wr / 2 - 28, y0 + hh / 2), rotulo, font=fr, fill=(1, 45, 107), anchor="mm")
    d.text((W // 2, H - 52), AVISO, font=fonte("Inter-Medium.otf", 26), fill=(80, 96, 130), anchor="mm")
    return img.convert("RGB")
