"""Arte 'original': a foto REAL da loja inteira, sem recorte e sem trocar o fundo, só com o preço em destaque.
Foto quadrada vira 4:5 completando o fundo (cor lisa da borda, ou a própria foto borrada)."""
from PIL import Image, ImageDraw, ImageFilter, ImageStat

from artes.estilos import selo_numero
from artes.render import LOGO, reais
from montar_post_cena import AMARELO, AZUL, VERMELHO, W, fonte

H_FEED, H_STORY = 1350, 1920  # feed 4:5 (1080x1350) e story/reels 9:16 (1080x1920)

M = 56


def _desvio_borda(foto: Image.Image):
    pq = foto.copy()
    pq.thumbnail((200, 200))
    w, h = pq.size
    borda = [pq.getpixel((x, y)) for x in range(w) for y in (0, h - 1)] + [pq.getpixel((x, y)) for y in range(h) for x in (0, w - 1)]
    media = tuple(int(sum(c[i] for c in borda) / len(borda)) for i in range(3))
    return max(sum(abs(c[i] - media[i]) for c in borda) / len(borda) for i in range(3)), media


BRANCO_MAX = 0.33  # acima disso a foto é de estúdio (fundo branco), mesmo com ícones ou texto na borda


def _fracao_branca(foto: Image.Image) -> float:
    px = foto.convert("RGB").resize((200, 200)).getdata()
    return sum(1 for r, g, b in px if min(r, g, b) > 232) / 40000


def tem_cenario(foto: Image.Image) -> bool:
    """True se a foto da loja já tem cenário/ambiente. False = fundo liso/branco (estúdio): precisa de cenário por IA."""
    return _desvio_borda(foto)[0] >= 12 and _fracao_branca(foto) < BRANCO_MAX


def _fundo(foto: Image.Image, H: int) -> Image.Image:
    """Preenche 1080x1350: se a borda da foto é de uma cor só (fundo de estúdio), usa essa cor; senão, a foto borrada."""
    pq = foto.copy()
    pq.thumbnail((200, 200))
    w, h = pq.size
    borda = [pq.getpixel((x, y)) for x in range(w) for y in (0, h - 1)] + [pq.getpixel((x, y)) for y in range(h) for x in (0, w - 1)]
    media = tuple(int(sum(c[i] for c in borda) / len(borda)) for i in range(3))
    desvio = max(sum(abs(c[i] - media[i]) for c in borda) / len(borda) for i in range(3))
    if desvio < 12:
        return Image.new("RGB", (W, H), media)
    s = max(W / foto.width, H / foto.height)
    big = foto.resize((round(foto.width * s), round(foto.height * s)), Image.LANCZOS)
    x, y = (big.width - W) // 2, (big.height - H) // 2
    return big.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(40))


def arte_original(o: dict, foto: Image.Image, formato: str = "feed", rotulo: str | None = None) -> Image.Image:
    """formato: 'feed' (1080x1350, 4:5) ou 'story' (1080x1920, 9:16; texto fora das faixas de cima e de baixo)."""
    H = H_STORY if formato == "story" else H_FEED
    img = _fundo(foto, H)
    s = W / foto.width
    f = foto.resize((W, round(foto.height * s)), Image.LANCZOS)
    sobe = 40 if formato == "story" else 90  # no feed a foto sobe mais, para a etiqueta de preço não cobrir o produto
    img.paste(f, (0, (H - f.height) // 2 - sobe))
    d = ImageDraw.Draw(img)

    # etiqueta de preço (única informação em destaque)
    preco = reais(o["preco"])
    fp = fonte("Inter-Black.otf", 92)
    wp = d.textlength(preco, font=fp)
    base = 420 if formato == "story" else 190  # no story, o preço sobe para sair da área coberta pela interface
    y0, hh = H - base, 128
    sombra = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle([M + 6, y0 + 10, M + wp + 76, y0 + hh + 10], 34, fill=(0, 0, 0, 90))
    img = Image.alpha_composite(img.convert("RGBA"), sombra.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([M, y0, M + wp + 70, y0 + hh], 34, fill=AZUL)
    d.text((M + 35, y0 + hh / 2 + 2), preco, font=fp, fill=AMARELO, anchor="lm")
    if o["desconto_pct"] >= 5:
        ft = fonte("Inter-Black.otf", 38)
        tx = f"-{o['desconto_pct']:.0f}%"
        wt = d.textlength(tx, font=ft)
        x0 = M + wp + 70 - wt - 18
        d.rounded_rectangle([x0, y0 - 34, x0 + wt + 34, y0 + 22], 16, fill=VERMELHO)
        d.text((x0 + 17 + wt / 2, y0 - 6), tx, font=ft, fill="white", anchor="mm")

    if o.get("obs_preco"):  # ex.: "no Pix", quando o preço do anúncio vale só nessa forma de pagamento
        d.text((M + 6, y0 - 50), o["obs_preco"], font=fonte("Inter-Black.otf", 38), fill="white", stroke_width=4, stroke_fill=(1, 30, 80))
    # logo pequeno no canto
    L = 120
    lg = Image.open(LOGO).convert("RGB").resize((L, L), Image.LANCZOS)
    m = Image.new("L", (L, L), 0)
    ImageDraw.Draw(m).ellipse([0, 0, L - 1, L - 1], fill=255)
    img.paste(lg, (W - M - L, y0 + (hh - L) // 2), m)
    if rotulo and selo_numero(ImageDraw.Draw(img), rotulo, M + 92, 30):   # canto SUPERIOR ESQUERDO: o contador '2/8' do Instagram cobre o direito (dono, 13/12/2026)
        pass
    elif rotulo:  # contador do carrossel, discreto, no canto de cima
        d = ImageDraw.Draw(img)
        fr = fonte("Inter-Black.otf", 34)
        wr = d.textlength(rotulo, font=fr)
        d.rounded_rectangle([W - M - wr - 44, 36, W - M, 100], 32, fill=(1, 45, 107, 215))
        d.text((W - M - wr / 2 - 22, 68), rotulo, font=fr, fill="white", anchor="mm")
    return img.convert("RGB")
