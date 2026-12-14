"""Arte 'estúdio' para foto de loja com fundo branco liso (packshot): a foto REAL inteira dentro de um cartão branco
sobre o azul da marca, com nome, preço e desconto. Não recorta nem troca o produto."""
import re
from PIL import Image, ImageDraw, ImageFilter

from artes.estilos import nome_exibicao, selo_numero
from artes.original import _desvio_borda
from artes.render import LOGO, reais
from montar_post_cena import AMARELO, AZUL, VERMELHO, W, fonte

H = 1350
M = 56


def _fundo(H: int = 1350) -> Image.Image:
    img = Image.new("RGB", (W, H), (1, 45, 107))
    d = ImageDraw.Draw(img)
    for y in range(H):  # degradê do azul escuro (cima) para o azul vivo (baixo)
        t = y / H
        d.line([(0, y), (W, y)], fill=(round(1 + 2 * t), round(45 + 33 * t), round(107 + 124 * t)))
    return img


def _quebrar(d, texto, f, largura, max_linhas=2):
    linhas, atual = [], ""
    for pal in texto.split():
        t = (atual + " " + pal).strip()
        if d.textlength(t, font=f) <= largura:
            atual = t
        else:
            linhas.append(atual)
            atual = pal
    linhas.append(atual)
    if len(linhas) > max_linhas:  # nunca corta com "…": o nome já vem curto de nome_exibicao
        linhas = linhas[:max_linhas]
    return linhas


def arte_estudio(o: dict, foto: Image.Image, rotulo: str | None = None, altura: int = 1350, compacto: bool = False) -> Image.Image:
    """altura 1350 = feed 4:5; 1920 = Reels/Stories 9:16 (texto fora das faixas que a tela do Instagram cobre: ~250 px em cima e ~340 embaixo)."""
    H = altura
    vertical = H > 1350
    img = _fundo(H).convert("RGBA")
    # cartão com a cor do fundo da própria foto (assim o cinza/branco da loja não vira um retângulo dentro do cartão)
    desvio, cor_fundo = _desvio_borda(foto.convert("RGB"))
    cor_cartao = cor_fundo if desvio < 12 else (255, 255, 255)
    # cartão com sombra
    cx0, cy0, cx1, cy1 = (M, 340, W - M, 1010 if compacto else 1200) if vertical else (M, 150, W - M, 930)   # compacto: deixa a faixa de baixo para a legenda do Reel
    sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle([cx0, cy0 + 14, cx1, cy1 + 14], 52, fill=(0, 0, 0, 110))
    img = Image.alpha_composite(img, sombra.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([cx0, cy0, cx1, cy1], 52, fill=cor_cartao)
    # foto inteira, sem cortar, centralizada no cartão
    f = foto.convert("RGB")
    pad = 40
    s = min((cx1 - cx0 - 2 * pad) / f.width, (cy1 - cy0 - 2 * pad) / f.height, 1.6)  # no máximo 1,6x: foto pequena fica menor, não borrada
    f = f.resize((round(f.width * s), round(f.height * s)), Image.LANCZOS)
    img.paste(f, ((W - f.width) // 2, cy0 + (cy1 - cy0 - f.height) // 2))
    d = ImageDraw.Draw(img)
    # loja (etiqueta no topo) e contador
    fl = fonte("Inter-Black.otf", 36)
    loja = (o.get("marca") or o.get("loja") or "").replace(" BR", "").upper()
    if loja and not re.fullmatch(r"\s*\d+\s*/\s*\d+\s*", rotulo or ""):   # carrossel: só o selo com o número, sem nome da loja (dono, 13/12/2026)
        wl = d.textlength(loja, font=fl)
        ytop = 250 if vertical else 56
        xl = M
        d.rounded_rectangle([xl, ytop, xl + wl + 56, ytop + 68], 34, fill=AMARELO)
        d.text((xl + 28 + wl / 2, ytop + 34), loja, font=fl, fill=AZUL, anchor="mm")
    if rotulo and selo_numero(d, rotulo, M + 92, 250 if vertical else 40):   # canto superior esquerdo (o contador do Instagram cobre o direito)
        pass
    elif rotulo:
        fr = fonte("Inter-Black.otf", 34)
        wr = d.textlength(rotulo, font=fr)
        ytop = 250 if vertical else 56
        d.rounded_rectangle([W - M - wr - 44, ytop, W - M, ytop + 68], 34, fill=(1, 30, 80))
        d.text((W - M - wr / 2 - 22, ytop + 34), rotulo, font=fr, fill="white", anchor="mm")
    # nome do produto
    fn = fonte("Inter-Black.otf", 54)
    for i, l in enumerate(_quebrar(d, nome_exibicao(o), fn, W - 2 * M)):
        d.text((M, ((1050 if compacto else 1240) if vertical else 978) + i * 64), l, font=fn, fill="white")
    # preço e desconto
    fp = fonte("Inter-Black.otf", 96)
    preco = reais(o["preco"])
    wp = d.textlength(preco, font=fp)
    y0, hh = ((1160 if compacto else 1410), 140) if vertical else (1140, 140)
    d.rounded_rectangle([M, y0, M + wp + 70, y0 + hh], 36, fill=AMARELO)
    d.text((M + 35, y0 + hh / 2 + 2), preco, font=fp, fill=AZUL, anchor="lm")
    if o.get("desconto_pct", 0) >= 5:
        ft = fonte("Inter-Black.otf", 40)
        tx = f"-{o['desconto_pct']:.0f}%"
        wt = d.textlength(tx, font=ft)
        x0 = M + wp + 70 - wt - 20
        d.rounded_rectangle([x0, y0 - 38, x0 + wt + 36, y0 + 20], 18, fill=VERMELHO)
        d.text((x0 + 18 + wt / 2, y0 - 9), tx, font=ft, fill="white", anchor="mm")
    if o.get("obs_preco"):
        d.text((M + 6, y0 - 46), o["obs_preco"], font=fonte("Inter-Black.otf", 36), fill="white")
    L = 130
    lg = Image.open(LOGO).convert("RGB").resize((L, L), Image.LANCZOS)
    m = Image.new("L", (L, L), 0)
    ImageDraw.Draw(m).ellipse([0, 0, L - 1, L - 1], fill=255)
    img.paste(lg, (W - M - L, y0 + (hh - L) // 2), m)
    return img.convert("RGB")
