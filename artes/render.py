"""Artes do feed 1080x1350 com Pillow. A foto do produto é sempre a real da loja."""
import io
import re
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H = 1080, 1350
AZUL, AZUL_VIVO, VERMELHO, AMARELO, BRANCO = "#012D6B", "#034EE7", "#F60213", "#FEC618", "#FFFFFF"
LOGO = Path(__file__).parent.parent / "brand" / "logo-suzuki-ofertas.png"
FONTE = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
AVISO = "Preço sujeito a alteração"


def fonte(tam: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONTE, tam)


def reais(v: float) -> str:
    return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def nome_curto(titulo: str) -> str:
    """Só encurta o título da loja (corta penduricalhos); não inventa nada."""
    t = re.split(r"\s[-–|]\s|\s/\s|,", titulo)[0].strip()
    return t if len(t) >= 12 else titulo.strip()


def baixar_foto(url: str, cache: Path) -> Image.Image:
    cache.mkdir(parents=True, exist_ok=True)
    arq = cache / (re.sub(r"\W+", "_", url[-40:]) + ".img")
    if not arq.exists():
        r = requests.get(url, timeout=30)
        r.raise_for_status()
        arq.write_bytes(r.content)
    return ImageOps.exif_transpose(Image.open(io.BytesIO(arq.read_bytes()))).convert("RGB")


def _fundo() -> Image.Image:
    img = Image.new("RGB", (W, H), AZUL)
    d = ImageDraw.Draw(img)
    for y in range(H):  # degradê azul escuro -> azul vivo no rodapé
        k = (y / H) ** 2
        cor = tuple(int(a + (b - a) * k) for a, b in zip((1, 45, 107), (3, 78, 231)))
        d.line([(0, y), (W, y)], fill=cor)
    return img


def _logo(img: Image.Image, x: int, y: int, tam: int) -> None:
    logo = Image.open(LOGO).convert("RGB").resize((tam, tam), Image.LANCZOS)
    mascara = Image.new("L", (tam, tam), 0)
    ImageDraw.Draw(mascara).rounded_rectangle([0, 0, tam, tam], tam // 5, fill=255)
    img.paste(logo, (x, y), mascara)


def _quebrar(d, texto, f, largura, max_linhas):
    palavras, linhas, atual = texto.split(), [], ""
    for p in palavras:
        teste = f"{atual} {p}".strip()
        if d.textlength(teste, font=f) <= largura:
            atual = teste
        else:
            linhas.append(atual)
            atual = p
    linhas.append(atual)
    if len(linhas) > max_linhas:
        linhas = linhas[:max_linhas]
        while d.textlength(linhas[-1] + "…", font=f) > largura:
            linhas[-1] = linhas[-1].rsplit(" ", 1)[0]
        linhas[-1] += "…"
    return linhas


def _centro(d, y, texto, f, cor, x0=0, x1=W):
    w = d.textlength(texto, font=f)
    d.text((x0 + (x1 - x0 - w) / 2, y), texto, font=f, fill=cor)


def _foto_no_cartao(img, foto, box, raio=48):
    x0, y0, x1, y1 = box
    cartao = Image.new("RGB", (x1 - x0, y1 - y0), BRANCO)
    f = ImageOps.contain(foto, (cartao.width - 40, cartao.height - 40), Image.LANCZOS)  # sem deformar
    cartao.paste(f, ((cartao.width - f.width) // 2, (cartao.height - f.height) // 2))
    m = Image.new("L", cartao.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, *cartao.size], raio, fill=255)
    img.paste(cartao, (x0, y0), m)


def _selo(d, cx, cy, texto, r=105):
    d.ellipse([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], fill=BRANCO)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=VERMELHO)
    f = fonte(78)
    w = d.textlength(texto, font=f)
    d.text((cx - w / 2, cy - 48), texto, font=f, fill=BRANCO)


def arte_oferta(o: dict, foto: Image.Image, posicao: int | None = None) -> Image.Image:
    img = _fundo()
    d = ImageDraw.Draw(img)
    _logo(img, 48, 40, 170)
    f_topo = fonte(44)
    topo = f"ACHADINHO #{posicao}" if posicao else "OFERTA DO DIA"
    d.rounded_rectangle([W - 48 - 420, 70, W - 48, 150], 40, fill=AMARELO)
    _centro(d, 86, topo, f_topo, AZUL, W - 48 - 420, W - 48)

    _foto_no_cartao(img, foto, (70, 250, W - 70, 810))
    if o["desconto_pct"] >= 5:
        _selo(d, W - 130, 275, f"-{o['desconto_pct']:.0f}%")

    f_nome = fonte(46)
    y = 835
    for linha in _quebrar(d, nome_curto(o["titulo"]), f_nome, W - 140, 2):
        _centro(d, y, linha, f_nome, BRANCO)
        y += 56

    y = 985
    if o["preco_original"]:
        f_de = fonte(46)
        texto = f"DE {reais(o['preco_original'])}"
        w = d.textlength(texto, font=f_de)
        x = (W - w) / 2
        d.text((x, y), texto, font=f_de, fill="#C9D6F2")
        d.line([(x - 6, y + 30), (x + w + 6, y + 30)], fill=VERMELHO, width=7)
    y += 62
    prefixo = "A PARTIR DE " if o.get("preco_a_partir_de") else "POR "
    f_por, f_val = fonte(52), fonte(150)
    val = reais(o["preco"])
    wp, wv = d.textlength(prefixo, font=f_por), d.textlength(val, font=f_val)
    x = (W - wp - wv - 14) / 2
    d.text((x, y + 82), prefixo, font=f_por, fill=BRANCO)
    d.text((x + wp + 14, y), val, font=f_val, fill=AMARELO)

    _centro(d, H - 100, AVISO, fonte(36), "#C9D6F2")
    _centro(d, H - 55, "@suzukiofertas  •  link na bio", fonte(30), BRANCO)
    return img


def arte_capa(titulo_linhas: list[str], subtitulo: str) -> Image.Image:
    img = _fundo()
    d = ImageDraw.Draw(img)
    _logo(img, (W - 420) // 2, 70, 420)
    y = 560
    for i, linha in enumerate(titulo_linhas):
        f = fonte(120 if i == 0 else 96)
        _centro(d, y, linha, f, AMARELO if i == 0 else BRANCO)
        y += 150 if i == 0 else 120
    d.rounded_rectangle([90, y + 40, W - 90, y + 150], 55, fill=VERMELHO)
    _centro(d, y + 66, subtitulo, fonte(52), BRANCO)
    _centro(d, H - 90, "Arraste para o lado  ➜".replace("➜", ">>"), fonte(44), BRANCO)
    return img


def arte_final() -> Image.Image:
    img = _fundo()
    d = ImageDraw.Draw(img)
    _logo(img, (W - 340) // 2, 70, 340)
    _centro(d, 450, "GOSTOU?", fonte(130), AMARELO)
    _centro(d, 600, "Siga @suzukiofertas", fonte(70), BRANCO)
    _centro(d, 685, "e não perca nenhuma oferta", fonte(50), BRANCO)
    for i, (txt, cor) in enumerate((("Grupo no WhatsApp: link na bio", "#1FA855"),
                                    ("Canal no Telegram: link na bio", "#229ED9"))):
        y = 820 + i * 150
        d.rounded_rectangle([90, y, W - 90, y + 120], 60, fill=cor)
        _centro(d, y + 32, txt, fonte(48), BRANCO)
    _centro(d, H - 100, AVISO, fonte(36), "#C9D6F2")
    _centro(d, H - 55, "#publi  •  links de afiliado", fonte(30), BRANCO)
    return img
