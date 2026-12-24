"""Reels "convite" (estilo anúncio de grupo de ofertas, sem anúncio pago): 10 dinâmicas diferentes com 3 produtos reais
do mesmo patamar de preço. Cada vídeo tem UM convite só: canal do WhatsApp OU seguir o perfil (alternados).
Só monta o MP4; não publica nada nem está ligado ao servidor.

Uso: python -m reels.convite --dados dados.json --saida saida/convite [--so 1,4]
dados.json = [{"nome": "...", "preco": 29.9, "foto": "caminho.jpg"}, ...] (3 itens)"""
import argparse
import json
import math
import subprocess
import tempfile
import wave
from array import array
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

from artes.render import reais
from montar_post_cena import AMARELO, fonte
from reels.roteiro import problemas_listao

W, H, FPS = 1080, 1920, 30
RAIZ = Path(__file__).parent.parent
AZUL, VIVO, VERMELHO, VERDE = (1, 45, 107), (3, 78, 231), (246, 2, 19), (18, 140, 75)
CINZA, ESCURO, PAPEL = (110, 116, 128), (22, 28, 38), (233, 236, 242)
AVISO = "Preço sujeito a alteração"
SEG_PRODUTOS, SEG_CONVITE = 9.6, 3.2
TOTAL = SEG_PRODUTOS + SEG_CONVITE


def titulo_f(tam: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(RAIZ / "brand/fontes/Anton-Regular.ttf"), tam)


def texto_f(tam: int, peso: str = "Black"):
    return fonte(f"Inter-{peso}.otf", tam)


def ease(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def pulo(x: float) -> float:
    """Entrada com pequeno exagero (passa de 1 e volta)."""
    x = min(max(x, 0.0), 1.0)
    return 1 + 2.7 * (x - 1) ** 3 + 1.7 * (x - 1) ** 2


def fundo(cima, baixo) -> Image.Image:
    g = Image.new("RGB", (1, 2))
    g.putpixel((0, 0), cima)
    g.putpixel((0, 1), baixo)
    return g.resize((W, H), Image.BILINEAR).convert("RGBA")


def colar(img, peca, cx, cy, escala=1.0, giro=0.0, alfa=1.0):
    """Cola `peca` centrada em (cx, cy), com escala, giro e transparência."""
    if escala <= 0.02 or alfa <= 0.02:
        return
    p = peca
    if abs(escala - 1) > 0.002:
        p = p.resize((max(1, round(p.width * escala)), max(1, round(p.height * escala))), Image.BILINEAR)
    if abs(giro) > 0.05:
        p = p.rotate(giro, Image.BICUBIC, expand=True)
    if alfa < 0.999:
        p = p.copy()
        p.putalpha(p.getchannel("A").point(lambda v: int(v * alfa)))
    camada = Image.new("RGBA", img.size, (0, 0, 0, 0))
    camada.paste(p, (round(cx - p.width / 2), round(cy - p.height / 2)))
    img.alpha_composite(camada)


def quebrar(d, texto, f, largura, maximo=3):
    linhas, atual = [], ""
    for p in texto.split():
        t = f"{atual} {p}".strip()
        if atual and d.textlength(t, font=f) > largura:
            linhas.append(atual)
            atual = p
        else:
            atual = t
    linhas.append(atual)
    return linhas[:maximo]


def manchete(img, texto, y, cor="white", contorno=AZUL, tam=112, escala=1.0):
    peca = Image.new("RGBA", (W, 420), (0, 0, 0, 0))
    d = ImageDraw.Draw(peca)
    f = titulo_f(tam)
    linhas = quebrar(d, texto.upper(), f, W - 140)
    alt = round(tam * 1.22)
    for i, l in enumerate(linhas):
        d.text((W / 2, 210 + (i - (len(linhas) - 1) / 2) * alt), l, font=f, fill=cor, anchor="mm", stroke_width=6, stroke_fill=contorno)
    colar(img, peca, W / 2, y, escala)


def foto_q(foto, lado, raio=28) -> Image.Image:
    """Foto INTEIRA do produto num quadrado branco (sem cortar nem deformar)."""
    f = ImageOps.contain(foto.convert("RGB"), (lado, lado), Image.LANCZOS)
    q = Image.new("RGB", (lado, lado), "white")
    q.paste(f, ((lado - f.width) // 2, (lado - f.height) // 2))
    m = Image.new("L", (lado, lado), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, lado - 1, lado - 1], raio, fill=255)
    q = q.convert("RGBA")
    q.putalpha(m)
    return q


def circulo_mao(d, caixa, progresso, cor=VERMELHO, esp=11):
    """Círculo "feito à mão" em volta do preço, desenhado aos poucos."""
    if progresso <= 0:
        return
    x0, y0, x1, y1 = caixa
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    pts = []
    for i in range(int(90 * min(progresso, 1)) + 1):
        a = math.radians(-160 + i * 4.3)
        folga = 1 + 0.05 * math.sin(i / 9) + i * 0.0006
        pts.append((cx + rx * folga * math.cos(a), cy + ry * folga * math.sin(a)))
    if len(pts) > 1:
        d.line(pts, fill=cor, width=esp, joint="curve")


def etiqueta(preco_txt, tam=110, fundo_cor=VERMELHO, cor="white") -> Image.Image:
    f = titulo_f(tam)
    w = int(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(preco_txt, font=f)) + tam
    h = int(tam * 1.5)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w - 1, h - 1], h // 4, fill=fundo_cor)
    d.text((w / 2, h / 2), preco_txt, font=f, fill=cor, anchor="mm")
    return img


def cartao(o, foto, w=860, h=1020, preco=True, circulo=0.0) -> Image.Image:
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 48, fill="white")
    lado = min(w - 70, h - 365)
    img.alpha_composite(foto_q(foto, lado), ((w - lado) // 2, 30))
    f = texto_f(46 if w > 600 else 34)
    for i, l in enumerate(quebrar(d, o["nome"], f, w - (80 if w > 600 else 36), 2)):
        d.text((w / 2, lado + 75 + i * 58), l, font=f, fill=ESCURO, anchor="mm")
    if preco:
        fp = titulo_f(116)
        t = reais(o["preco"])
        y = h - 92
        d.text((w / 2, y), t, font=fp, fill=AZUL, anchor="mm")
        wp = d.textlength(t, font=fp)
        circulo_mao(d, (w / 2 - wp / 2 - 50, y - 80, w / 2 + wp / 2 + 50, y + 80), circulo)
    return img


def balao(o, foto, circulo=0.0) -> Image.Image:
    """Mensagem de oferta como aparece num canal."""
    w, h = 900, 500
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 34, fill="white")
    img.alpha_composite(foto_q(foto, 420, 22), (30, 40))
    d.text((480, 66), "Suzuki Ofertas", font=texto_f(34), fill=VERDE, anchor="lm")
    f = texto_f(42, "Bold")
    for i, l in enumerate(quebrar(d, o["nome"], f, 390, 3)):
        d.text((480, 140 + i * 54), l, font=f, fill=ESCURO, anchor="lm")
    fp = titulo_f(92)
    t = reais(o["preco"])
    d.text((485, 370), t, font=fp, fill=AZUL, anchor="lm")
    circulo_mao(d, (462, 305, 510 + d.textlength(t, font=fp), 440), circulo, esp=9)
    return img


def topo_canal(img):
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 250], fill=AZUL)
    logo = Image.open(RAIZ / "brand/logo-suzuki-ofertas.png").convert("RGBA")
    img.alpha_composite(ImageOps.contain(logo, (150, 150), Image.LANCZOS), (50, 70))
    d.text((225, 118), "Suzuki Ofertas", font=texto_f(54), fill="white", anchor="lm")
    d.text((225, 180), "canal de ofertas", font=texto_f(34, "Bold"), fill=(200, 215, 245), anchor="lm")


def rodape(img, cor="white"):
    ImageDraw.Draw(img).text((W / 2, 1560), AVISO, font=texto_f(34, "Bold"), fill=cor, anchor="mm")


def vez(t, n=3):
    """(índice do produto, segundos dentro da vez dele)."""
    cada = SEG_PRODUTOS / n
    i = min(int(t // cada), n - 1)
    return i, t - i * cada


# ---------- as 10 dinâmicas ----------
def rolagem(t, ofs, fotos):
    img = Image.new("RGBA", (W, H), PAPEL + (255,))
    total = [(o, f) for o, f in zip(ofs, fotos)]
    y0 = 1050 - ease(t / 0.9) * 480 - max(t - 0.9, 0) * 105
    for k, (o, f) in enumerate(total):
        y = y0 + k * 540
        foco = min(max((1150 - y) / 250, 0), 1)     # circula o preço quando o balão sobe para o meio
        if -520 < y < H:
            img.alpha_composite(balao(o, f, foco), (90, int(y))) if y >= 0 else colar(img, balao(o, f, foco), W / 2, y + 250)
    topo_canal(img)
    ImageDraw.Draw(img).rectangle([0, 1590, W, H], fill=PAPEL)
    colar(img, etiqueta("OLHA OS PREÇOS DE HOJE", 66, AZUL), W / 2, 1690, pulo(t / 0.5))
    ImageDraw.Draw(img).text((W / 2, 1800), AVISO, font=texto_f(34, "Bold"), fill=CINZA, anchor="mm")
    return img


def chegando(t, ofs, fotos):
    img = Image.new("RGBA", (W, H), PAPEL + (255,))
    topo_canal(img)
    quando = [0.7, 3.5, 6.3]
    for k, (o, f) in enumerate(zip(ofs, fotos)):
        y = 510 + k * 495
        dt = t - quando[k]
        if dt < 0:
            if dt > -0.6:    # "digitando"
                d = ImageDraw.Draw(img)
                d.rounded_rectangle([90, y - 200, 330, y - 90], 55, fill="white")
                for j in range(3):
                    r = 13 + 5 * max(math.sin(t * 12 - j), 0)
                    d.ellipse([150 + j * 60 - r, y - 145 - r, 150 + j * 60 + r, y - 145 + r], fill=CINZA)
            continue
        colar(img, balao(o, f, ease((dt - 0.5) / 0.7)), W / 2, y, 0.3 + 0.7 * pulo(dt / 0.45))
    ImageDraw.Draw(img).text((W / 2, 1800), AVISO, font=texto_f(34, "Bold"), fill=CINZA, anchor="mm")
    return img


def cascata(t, ofs, fotos):
    img = fundo(ESCURO, AZUL)
    manchete(img, "Caiu oferta nova", 330, AMARELO, ESCURO, 120, pulo(t / 0.5))
    for k, (o, f) in enumerate(zip(ofs, fotos)):
        dt = t - (0.6 + k * 2.6)
        if dt < 0:
            continue
        empurra = sum(ease((t - (0.6 + j * 2.6)) / 0.4) for j in range(k + 1, 3))
        y = -300 + ease(dt / 0.45) * 870 + empurra * 340
        aviso = Image.new("RGBA", (940, 300), (0, 0, 0, 0))
        d = ImageDraw.Draw(aviso)
        d.rounded_rectangle([0, 0, 939, 299], 44, fill=(255, 255, 255, 245))
        aviso.alpha_composite(foto_q(f, 250), (25, 25))
        d.text((300, 60), "Suzuki Ofertas", font=texto_f(32), fill=VERDE, anchor="lm")
        for i, l in enumerate(quebrar(d, o["nome"], texto_f(38, "Bold"), 610, 2)):
            d.text((300, 112 + i * 46), l, font=texto_f(38, "Bold"), fill=ESCURO, anchor="lm")
        d.text((300, 240), reais(o["preco"]), font=titulo_f(70), fill=VERMELHO, anchor="lm")
        colar(img, aviso, W / 2, y)
    rodape(img)
    return img


def arrasta(t, ofs, fotos):
    img = fundo(VIVO, AZUL)
    manchete(img, "Arrasta e escolhe", 320)
    i, s = vez(t)
    cada = SEG_PRODUTOS / 3
    for k in (i - 1, i, i + 1):
        if not 0 <= k < 3:
            continue
        desl = 0.0
        if k == i:
            desl = (1 - ease(s / 0.35)) * W - (ease((s - cada + 0.3) / 0.3) * W if i < 2 else 0)
            x, giro = W / 2 + desl, -desl / 90
            colar(img, cartao(ofs[k], fotos[k], circulo=ease((s - 0.9) / 0.8)), x, 1000, 1.0, giro)
    d = ImageDraw.Draw(img)
    for k in range(3):
        d.ellipse([W / 2 - 62 + k * 50, 1610, W / 2 - 38 + k * 50, 1634], fill=AMARELO if k == i else (255, 255, 255, 120))
    ImageDraw.Draw(img).text((W / 2, 1690), AVISO, font=texto_f(34, "Bold"), fill="white", anchor="mm")
    return img


def caneta(t, ofs, fotos):
    i, s = vez(t)
    img = fundo((255, 255, 255), PAPEL)
    manchete(img, "Repara nesse preço", 290, AZUL, (255, 255, 255), 108)
    lado = 960
    colar(img, foto_q(fotos[i], lado, 40), W / 2, 930, 1.0 + 0.05 * s)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([40, 1290, W - 40, 1650], 40, fill="white", outline=AZUL, width=6)
    d.text((W / 2, 1350), quebrar(d, ofs[i]["nome"], texto_f(44), W - 160, 1)[0], font=texto_f(44), fill=ESCURO, anchor="mm")
    fp = titulo_f(150)
    tx = reais(ofs[i]["preco"])
    d.text((W / 2, 1500), tx, font=fp, fill=AZUL, anchor="mm")
    wp = d.textlength(tx, font=fp)
    circulo_mao(d, (W / 2 - wp / 2 - 70, 1400, W / 2 + wp / 2 + 70, 1600), ease((s - 0.6) / 0.9), esp=16)
    d.text((W / 2, 1720), AVISO, font=texto_f(34, "Bold"), fill=CINZA, anchor="mm")
    return img


def adivinha(t, ofs, fotos):
    i, s = vez(t)
    img = fundo(AZUL, ESCURO)
    manchete(img, "Chuta o preço", 300, AMARELO, ESCURO, 140)
    colar(img, cartao(ofs[i], fotos[i], h=930, preco=False), W / 2, 920, 0.85 + 0.15 * pulo(s / 0.4))
    if s < 1.8:
        n = 3 - int(s / 0.6)
        frac = (s % 0.6) / 0.6
        colar(img, etiqueta(str(n), 170, AMARELO, AZUL), W / 2, 1440, 1.3 - 0.3 * ease(frac * 2))
    else:
        colar(img, etiqueta(reais(ofs[i]["preco"]), 160), W / 2, 1440, 2.0 - pulo((s - 1.8) / 0.35), -3)
    ImageDraw.Draw(img).text((W / 2, 1650), AVISO, font=texto_f(34, "Bold"), fill="white", anchor="mm")
    return img


def vitrine(t, ofs, fotos):
    img = fundo(AMARELO, (255, 160, 20))
    manchete(img, "Qual você levava?", 320, AZUL, (255, 255, 255), 122)
    pos = [(300, 800), (780, 800), (540, 1270)]
    for k in range(3):
        colar(img, cartao(ofs[k], fotos[k], 450, 560, preco=False), *pos[k], pulo((t - 0.15 - k * 0.2) / 0.4))
    if t > 1.5:
        cada = (SEG_PRODUTOS - 1.5) / 3
        i = min(int((t - 1.5) // cada), 2)
        s = t - 1.5 - i * cada
        veu = Image.new("RGBA", img.size, (1, 20, 50, int(190 * ease(s / 0.25))))
        img.alpha_composite(veu)
        manchete(img, "Qual você levava?", 320, AMARELO, ESCURO, 122)
        z = ease(s / 0.4)
        x = pos[i][0] + (W / 2 - pos[i][0]) * z
        y = pos[i][1] + (960 - pos[i][1]) * z
        colar(img, cartao(ofs[i], fotos[i], circulo=ease((s - 0.8) / 0.8)), x, y, 0.52 + 0.48 * z)
        ImageDraw.Draw(img).text((W / 2, 1600), AVISO, font=texto_f(34, "Bold"), fill="white", anchor="mm")
    return img


def roleta(t, ofs, fotos):
    img = fundo(VERMELHO, (130, 0, 15))
    manchete(img, "Roda das ofertas", 300, "white", (110, 0, 10), 124)
    i, s = vez(t)
    passo = 960
    posicao = i + 3 * (1 - ease(s / 1.1)) * 1.0      # gira 3 casas e para no produto da vez
    base = math.floor(posicao)
    for k in range(base - 1, base + 3):
        y = 970 + (k - posicao) * passo
        if -500 < y < H + 500:
            j = k % 3
            colar(img, cartao(ofs[j], fotos[j], h=900, circulo=ease((s - 1.3) / 0.7) if abs(k - posicao) < 0.01 else 0), W / 2, y)
    d = ImageDraw.Draw(img)
    for x, sinal in ((55, 1), (W - 55, -1)):
        d.polygon([(x - 35 * sinal, 920), (x + 35 * sinal, 970), (x - 35 * sinal, 1020)], fill=AMARELO)
    d.rectangle([0, 1500, W, H], fill=(130, 0, 15))
    rodape(img)
    return img


def baralho(t, ofs, fotos):
    img = fundo((10, 110, 70), (3, 55, 40))
    manchete(img, "Uma por uma", 300, "white", (3, 55, 40), 140)
    i, s = vez(t)
    cada = SEG_PRODUTOS / 3
    for k in (2, 1, 0):
        if k < i:
            continue
        fundo_k = k - i
        if fundo_k == 0:
            sai = ease((s - cada + 0.35) / 0.35) if i < 2 else 0
            colar(img, cartao(ofs[k], fotos[k], circulo=ease((s - 0.8) / 0.8)), W / 2 - sai * 1100, 990 - sai * 180, 1.0, sai * 28)
        else:
            colar(img, cartao(ofs[k], fotos[k]), W / 2 + fundo_k * 35, 990 - fundo_k * 55, 1 - fundo_k * 0.05, -fundo_k * 4)
    rodape(img)
    return img


def carimbo(t, ofs, fotos):
    i, s = vez(t)
    img = fundo((245, 238, 222), (224, 210, 180))
    manchete(img, "Separei pra você", 290, AZUL, (255, 255, 255), 116)
    tremor = 14 * math.sin(s * 70) * max(0, 1 - (s - 1.0) * 4) if s > 1.0 else 0
    colar(img, cartao(ofs[i], fotos[i], preco=False), W / 2 + tremor, 930 + (1 - ease(s / 0.35)) * 1400, 1.0, 2 if i % 2 else -2)
    if s > 0.75:
        colar(img, etiqueta(reais(ofs[i]["preco"]), 150), W / 2 + 90 + tremor, 1405, 3.0 - 2.0 * ease((s - 0.75) / 0.25), 9, ease((s - 0.75) / 0.2))
    ImageDraw.Draw(img).text((W / 2, 1640), AVISO, font=texto_f(34, "Bold"), fill=CINZA, anchor="mm")
    return img


# nome -> (função, convite): alternados canal / perfil
TEMPLATES = [
    ("rolagem", rolagem, "zap"), ("chegando", chegando, "insta"), ("cascata", cascata, "zap"), ("arrasta", arrasta, "insta"),
    ("caneta", caneta, "zap"), ("adivinha", adivinha, "insta"), ("vitrine", vitrine, "zap"), ("roleta", roleta, "insta"),
    ("baralho", baralho, "zap"), ("carimbo", carimbo, "insta"),
]
CONVITES = {
    "zap": {"topo": "Quer mais ofertas assim?", "acao": "ENTRA NO CANAL DO WHATSAPP", "como": "Link na bio do perfil", "cor": VERDE},
    "insta": {"topo": "Quer ver as próximas?", "acao": "SEGUE O PERFIL", "como": "@suzukiofertas", "cor": VERMELHO},
}


def convite(t, tipo):
    """Tela final com UM pedido só."""
    c = CONVITES[tipo]
    img = fundo(VIVO, AZUL)
    logo = Image.open(RAIZ / "brand/logo-suzuki-ofertas.png").convert("RGBA")
    colar(img, ImageOps.contain(logo, (420, 420), Image.LANCZOS), W / 2, 520, pulo(t / 0.45))
    manchete(img, c["topo"], 930, "white", AZUL, 112, pulo((t - 0.2) / 0.4))
    pulsa = 1 + 0.04 * math.sin(max(t - 1.0, 0) * 8)
    colar(img, etiqueta(c["acao"], 66, c["cor"]), W / 2, 1200, pulo((t - 0.5) / 0.4) * pulsa)
    d = ImageDraw.Draw(img)
    if t > 0.9:
        d.text((W / 2, 1340), c["como"], font=texto_f(52), fill=AMARELO, anchor="mm")
        y = 1430 + 14 * math.sin(t * 7)
        if tipo == "zap":   # seta para cima: a bio fica no perfil
            d.polygon([(W / 2, y), (W / 2 - 45, y + 55), (W / 2 + 45, y + 55)], fill=AMARELO)
    return img


def sons(caminho: Path, instantes: list[float]) -> None:
    """Trilha própria e grátis: um "pop" curto em cada mudança de cena (sem música de terceiros)."""
    taxa = 44100
    buf = array("h", [0]) * int(TOTAL * taxa)
    for ini in instantes:
        base = int(ini * taxa)
        for n in range(int(0.12 * taxa)):
            if base + n >= len(buf):
                break
            x = n / taxa
            buf[base + n] = int(9000 * math.sin(2 * math.pi * (520 + 2600 * x) * x) * math.exp(-x * 38))
    with wave.open(str(caminho), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(taxa)
        w.writeframes(buf.tobytes())


INSTANTES = {"chegando": [0.7, 3.5, 6.3], "cascata": [0.6, 3.2, 5.8], "vitrine": [0.15, 0.35, 0.55, 1.5, 4.2, 6.9],
             "adivinha": [0, 0.6, 1.2, 1.8, 3.2, 3.8, 4.4, 5.0, 6.4, 7.0, 7.6, 8.2]}


def montar(nome: str, ofs: list[dict], fotos: list[Image.Image], destino: Path) -> Path:
    if len(ofs) != 3:
        raise ValueError("o Reel convite usa exatamente 3 produtos")
    erros = problemas_listao(ofs)
    if erros:
        raise ValueError("; ".join(erros))
    funcao, tipo = next((f, c) for n, f, c in TEMPLATES if n == nome)
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "s.wav"
        sons(wav, INSTANTES.get(nome, [0, 3.2, 6.4]) + [SEG_PRODUTOS, SEG_PRODUTOS + 0.5])
        p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                              "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-movflags", "+faststart", str(destino)],
                             stdin=subprocess.PIPE)
        for k in range(round(TOTAL * FPS)):
            t = k / FPS
            q = funcao(t, ofs, fotos) if t < SEG_PRODUTOS else convite(t - SEG_PRODUTOS, tipo)
            p.stdin.write(q.convert("RGB").tobytes())
        p.stdin.close()
        if p.wait(timeout=600) != 0:
            raise RuntimeError("ffmpeg não gerou o Reel convite")
    return destino


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--dados", required=True)
    a.add_argument("--saida", default="saida/convite")
    a.add_argument("--so", help="números dos templates, ex.: 1,4")
    args = a.parse_args()
    ofs = json.loads(Path(args.dados).read_text(encoding="utf-8"))
    fotos = [Image.open(o["foto"]).convert("RGB") for o in ofs]
    escolhidos = {int(x) for x in args.so.split(",")} if args.so else set(range(1, len(TEMPLATES) + 1))
    for i, (nome, _, tipo) in enumerate(TEMPLATES, 1):
        if i in escolhidos:
            print(montar(nome, ofs, fotos, Path(args.saida) / f"{i:02d}-{nome}-{tipo}.mp4"), flush=True)


if __name__ == "__main__":
    main()
