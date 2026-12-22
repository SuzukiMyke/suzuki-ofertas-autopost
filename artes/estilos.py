"""Artes v4: 3 estilos, no máximo 5 elementos (logo, nome, produto, selo, preço) + aviso legal.

A) azul da marca com brilho e raios amarelos   B) estúdio claro, faixa de preço azul
C) degradê azul/vermelho de promoção
Sem texto sobre a foto do produto. O nome é sempre curto e nunca cortado com "…".
"""
import json
import math
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

from artes.render import (AMARELO, AVISO, AZUL, AZUL_VIVO, BRANCO, H, K, VERMELHO, W, _brilho, _centro,
                          _gradiente_v, _larg, _logo, _pilula, _s, _sombra_chao, _texto, fonte, nome_curto,
                          reais)

NOMES = Path(__file__).parent.parent / "nomes.json"
CONTAGEM = {"peças", "peça", "pçs", "pcs", "unidades", "und", "pç"}
LIGACAO = {"de", "da", "do", "das", "dos", "com", "para", "e", "em", "sem", "a", "o", "1x", "kit", "por"}


def _fonte_inter(tam: int):
    from montar_post_cena import fonte as f   # (nome, tamanho); o `fonte` deste módulo é outro (tamanho, título)
    return f("Inter-Black.otf", tam)


def selo_numero(d, rotulo: str, direita: int, topo: int, tam: int = 92, cor=(246, 2, 19)) -> bool:
    """Carrossel '3 / 6': mostra só o NÚMERO do produto num círculo vermelho (é o que a pessoa comenta: "QUERO 3"; relatório de 08/12/2026). Devolve False se o rótulo não é desse tipo."""
    m = re.fullmatch(r"\s*(\d+)\s*/\s*\d+\s*", rotulo or "")
    if not m:
        return False
    d.ellipse([direita - tam, topo, direita, topo + tam], fill=cor, outline="white", width=5)
    d.text((direita - tam / 2, topo + tam / 2 + 2), m.group(1), font=_fonte_inter(int(tam * 0.6)), fill="white", anchor="mm")
    return True


def nome_exibicao(o: dict, max_palavras: int = 4, max_chars: int = 30) -> str:
    """Nome curto: o que foi escrito à mão em nomes.json; senão, as primeiras palavras inteiras."""
    escritos = json.loads(NOMES.read_text(encoding="utf-8")) if NOMES.exists() else {}
    if o.get("nome") or o.get("id") in escritos:
        return o.get("nome") or escritos[o["id"]]
    palavras = nome_curto(o["titulo"]).split()
    # tira contagens do começo do título da loja ("40 Peças / 46 Peças Jogo De Chave...")
    while len(palavras) > 1 and (re.fullmatch(r"[\d/.,xX+\-]+", palavras[0]) or palavras[0].lower() in CONTAGEM):
        palavras.pop(0)
    vistos, limpas = set(), []   # "KNUT Hair Care Knut Ultra Silver": tira palavra repetida e "Hair Care" genérico (revisão do Reel, 08/12/2026)
    for p in palavras:
        if p.lower() in vistos or (p.lower() in ("hair", "care") and len(palavras) > 4):
            continue
        vistos.add(p.lower()); limpas.append(p)
    palavras = limpas or palavras
    nome = []
    for p in palavras[:max_palavras]:
        if len(" ".join(nome + [p])) > max_chars:
            break
        nome.append(p)
    while nome and nome[-1].lower() in LIGACAO:
        nome.pop()
    return " ".join(nome) or palavras[0]


def _ajustar(d, texto, tam, largura, titulo=False, minimo=34):
    """Maior fonte (até `tam`) em que o texto cabe na largura. Nunca corta o texto."""
    while tam > minimo and _larg(d, texto, fonte(tam, titulo)) > largura:
        tam -= 2
    return fonte(tam, titulo)


def _de_riscado(img, x, y, valor, tam, cor, cor_linha=VERMELHO, centro=None):
    """'DE R$ x' grande e legível; a risca é fina e cruza o texto sem apagá-lo."""
    d = ImageDraw.Draw(img)
    f = fonte(tam)
    t = f"DE {reais(valor)}"
    w = _larg(d, t, f)
    x = centro - w / 2 if centro is not None else x
    _texto(d, x, y, t, f, cor)
    yl = y + tam * 0.62
    d.line([(_s(x - 8), _s(yl)), (_s(x + w + 8), _s(yl))], fill=cor_linha, width=max(_s(tam * 0.085), 2))


def _selo(img, cx, cy, texto, r, fundo=VERMELHO, cor_texto=BRANCO, borda=BRANCO, tam_fonte=84, giro=-8):
    n = 18
    pts = [(_s(cx + (r if i % 2 == 0 else r * 0.86) * math.cos(i * math.pi / n)),
            _s(cy + (r if i % 2 == 0 else r * 0.86) * math.sin(i * math.pi / n))) for i in range(2 * n)]
    sombra = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sombra).polygon([(x + 6, y + 12) for x, y in pts], fill=(0, 0, 0, 110))
    img.paste(sombra.filter(ImageFilter.GaussianBlur(_s(7))), (0, 0), sombra.filter(ImageFilter.GaussianBlur(_s(7))))
    cam = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(cam)
    d.polygon(pts, fill=borda)
    d.ellipse([_s(cx - r * 0.84), _s(cy - r * 0.84), _s(cx + r * 0.84), _s(cy + r * 0.84)], fill=fundo)
    f = _ajustar(d, texto, tam_fonte, r * 1.45, titulo=True)
    w = _larg(d, texto, f)
    d.text((_s(cx - w / 2), _s(cy) - f.size * 0.58), texto, font=f, fill=cor_texto)
    cam = cam.rotate(giro, center=(_s(cx), _s(cy)), resample=Image.BICUBIC)
    img.paste(cam, (0, 0), cam)


def _camada(img, alfa, x, y, cor, blur, mult, dx=0, dy=0):
    """Sombra/brilho a partir da silhueta `alfa`, com margem para o borrão não ser cortado reto."""
    pad = _s(blur * 3)
    L = Image.new("L", (alfa.width + 2 * pad, alfa.height + 2 * pad), 0)
    L.paste(alfa, (pad, pad))
    L = L.filter(ImageFilter.GaussianBlur(_s(blur))).point(lambda v: min(255, int(v * mult)))
    img.paste(Image.new("RGB", L.size, cor), (x - pad + dx, y - pad + dy), L)


def _produto(img, rec, cx, base_y, caixa_w, caixa_h, halo=None):
    """Produto em pé: sombra no chão e sombra projetada. `halo`=(cor, forca) cria contorno luminoso."""
    p = ImageOps.contain(rec, (_s(caixa_w), _s(caixa_h)), Image.LANCZOS)
    x, y = _s(cx) - p.width // 2, _s(base_y) - p.height
    _sombra_chao(img, cx, base_y, p.width / K * 0.85)
    alfa = p.getchannel("A")
    if halo:
        _camada(img, alfa, x, y, halo[0], 18, halo[1])
    _camada(img, alfa, x, y, (0, 0, 0), 10, 0.30, dx=_s(8), dy=_s(12))
    img.paste(p, (x, y), p)
    return y / K  # topo do produto (coordenadas 1080)


def _raios(img, cx, cy, cor, alfa, n=22, raio=1300):
    cam = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(cam)
    passo = 360 / n
    for i in range(n):
        a0, a1 = math.radians(i * passo), math.radians(i * passo + passo / 2)
        d.polygon([(_s(cx), _s(cy)), (_s(cx + raio * math.cos(a0)), _s(cy + raio * math.sin(a0))),
                   (_s(cx + raio * math.cos(a1)), _s(cy + raio * math.sin(a1)))], fill=cor + (alfa,))
    cam = cam.filter(ImageFilter.GaussianBlur(_s(1.5)))
    yy, xx = np.mgrid[0:cam.height, 0:cam.width]
    fade = np.clip(1 - np.sqrt((xx - _s(cx)) ** 2 + (yy - _s(cy)) ** 2) / _s(raio * 0.62), 0, 1)
    cam.putalpha(ImageChops.multiply(cam.getchannel("A"), Image.fromarray((fade * 255).astype("uint8"), "L")))
    img.paste(cam, (0, 0), cam)


def _fim(img):
    return img.resize((W, H), Image.LANCZOS)


# ---------------- A: azul da marca, brilho e raios ----------------
def arte_a(o, rec):
    img = _gradiente_v(_s(W), _s(H), (1, 36, 90), (1, 45, 107))
    _raios(img, 540, 560, (254, 198, 24), 70)
    _brilho(img, 540, 560, 560, (254, 198, 24), 210)
    _brilho(img, 540, 560, 300, (255, 232, 140), 150)
    d = ImageDraw.Draw(img)
    _logo(img, 48, 40, 110)
    f = _ajustar(d, nome_exibicao(o), 60, 700, titulo=True)
    _texto(d, 186, 62, nome_exibicao(o), f, BRANCO, sombra=True)
    _produto(img, rec, 540, 930, 860, 760)
    _selo(img, 900, 330, f"-{o['desconto_pct']:.0f}%", 118)
    d = ImageDraw.Draw(img)
    if o["preco_original"]:
        _de_riscado(img, 0, 975, o["preco_original"], 56, "#E6EEFF", centro=540)
    fp = _ajustar(d, reais(o["preco"]), 200, 940, titulo=True)
    _centro(d, 1030, reais(o["preco"]), fp, AMARELO, sombra=True)
    _centro(d, 1300, AVISO, fonte(30), "#BFD0F5")
    return _fim(img)


# ---------------- B: estúdio claro, faixa de preço azul ----------------
def arte_b(o, rec):
    img = _gradiente_v(_s(W), _s(H), (255, 255, 255), (226, 233, 244))
    _brilho(img, 540, 600, 560, (255, 255, 255), 255)
    d = ImageDraw.Draw(img)
    _logo(img, 48, 40, 110)
    f = _ajustar(d, nome_exibicao(o), 60, 700, titulo=True)
    _texto(d, 186, 62, nome_exibicao(o), f, AZUL)
    _produto(img, rec, 540, 880, 880, 700)
    _selo(img, 905, 330, f"-{o['desconto_pct']:.0f}%", 112)
    topo = 960
    faixa = _gradiente_v(_s(W), _s(H - topo), (1, 45, 107), (3, 70, 200))
    m = Image.new("L", faixa.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, faixa.width, faixa.height + _s(80)], _s(56), fill=255)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([0, _s(topo) - 8, _s(W), _s(H) + _s(80)], _s(56), fill=(1, 45, 107, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(_s(14)))
    img.paste(sh, (0, 0), sh)
    img.paste(faixa, (0, _s(topo)), m)
    d = ImageDraw.Draw(img)
    if o["preco_original"]:
        _de_riscado(img, 0, topo + 38, o["preco_original"], 56, "#E6EEFF", centro=540)
    fp = _ajustar(d, reais(o["preco"]), 200, 940, titulo=True)
    _centro(d, topo + 84, reais(o["preco"]), fp, AMARELO, sombra=True)
    _centro(d, 1302, AVISO, fonte(30), "#BFD0F5")
    return _fim(img)


# ---------------- C: degradê vibrante azul/vermelho, promoção ----------------
def arte_c(o, rec):
    ys, xs = np.mgrid[0:_s(H), 0:_s(W)]
    t = np.clip((xs / _s(W) * 0.45 + ys / _s(H) * 0.75 - 0.18) / 0.66, 0, 1) ** 1.3
    azul, verm = np.array([3, 78, 231]), np.array([246, 2, 19])
    img = Image.fromarray((azul + (verm - azul) * t[..., None]).astype("uint8"), "RGB")
    _raios(img, 540, 620, (255, 255, 255), 26, n=26)
    _brilho(img, 540, 600, 520, (255, 255, 255), 120)
    d = ImageDraw.Draw(img)
    _logo(img, 48, 40, 110)
    f = _ajustar(d, nome_exibicao(o), 60, 700, titulo=True)
    _texto(d, 186, 62, nome_exibicao(o), f, BRANCO, sombra=True)
    _produto(img, rec, 520, 930, 800, 650, halo=((255, 255, 255), 3.0))
    _selo(img, 890, 380, f"-{o['desconto_pct']:.0f}%", 165, fundo=AMARELO, cor_texto=VERMELHO, borda=BRANCO,
          tam_fonte=120, giro=-10)
    topo = 985
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([_s(50), _s(topo) + 12, _s(W - 50), _s(1262) + 12], _s(48), fill=(0, 0, 0, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(_s(12)))
    img.paste(sh, (0, 0), sh)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([_s(50), _s(topo), _s(W - 50), _s(1262)], _s(48), fill=BRANCO)
    if o["preco_original"]:
        _de_riscado(img, 0, topo + 16, o["preco_original"], 52, AZUL, centro=540)
    d = ImageDraw.Draw(img)
    fp = _ajustar(d, reais(o["preco"]), 200, 880, titulo=True)
    _centro(d, topo + 64, reais(o["preco"]), fp, VERMELHO)
    _centro(d, 1292, AVISO, fonte(30), BRANCO, sombra=True)
    return _fim(img)
