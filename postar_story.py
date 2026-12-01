"""Stories de oferta 1080x1920: um por produto (foto real da loja + preço da API + 'Preço sujeito a alteração').
Uso: python3 postar_story.py --prever [--produtos 4]
Por enquanto só gera as imagens e manda a prévia ao dono no Telegram. NÃO agenda nem publica nada.
O link vai no sticker de link, que se coloca à mão no app do Instagram (a API não coloca sticker)."""
import os
import sys
from pathlib import Path

import pipeline as pl
import telegram_bot as tg
from PIL import ImageDraw

from artes.carrossel import _quebrar
from artes.estilos import nome_exibicao
from artes.original import arte_original
from artes.render import baixar_foto
from montar_post_cena import AMARELO, AZUL, VERMELHO, W, fonte
from postar_carrossel import escolher

M0 = 72   # mesma margem esquerda da etiqueta de preço
SAIDA = Path("saida/story")


def _moldura(img, o):
    """Faixa azul da marca em cima com o nome do produto, e embaixo o aviso de preço e o convite ao link (sticker)."""
    img = img.convert("RGB")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 400], fill=AZUL)
    d.rectangle([0, 0, W, 16], fill=VERMELHO)
    f = fonte("Inter-Black.otf", 74)
    linhas = _quebrar(d, nome_exibicao(o), f, W - 140)[:3]
    y = 210 - len(linhas) * 44
    for l in linhas:
        d.text((W / 2, y), l, font=f, fill="white", anchor="mm")
        y += 90
    fa = fonte("Inter-Black.otf", 46)
    t = "TOQUE NO LINK"
    wt = d.textlength(t, font=fa)
    d.rounded_rectangle([W / 2 - wt / 2 - 44, 1700, W / 2 + wt / 2 + 44, 1800], 50, fill=VERMELHO)
    d.text((W / 2, 1750), t, font=fa, fill="white", anchor="mm")
    d.text((M0, 1668), "Preço sujeito a alteração", font=fonte("Inter-Black.otf", 32), fill=AZUL, anchor="lm")
    return img


def gerar_stories(n: int = 4) -> list[Path]:
    historico = pl.ler_dados("historico.json", {})
    recentes = pl.ler_dados("titulos_recentes.json", [])
    ofertas = escolher(n, historico, recentes)
    SAIDA.mkdir(parents=True, exist_ok=True)
    caminhos = []
    for i, o in enumerate(ofertas, 1):
        img = _moldura(arte_original(o, baixar_foto(o["foto"], Path("saida/fotos")), "story"), o)
        c = SAIDA / f"story-{i:02d}.jpg"
        img.convert("RGB").save(c, quality=92)
        caminhos.append(c)
        print(f"{c} | {o['id']} | R$ {o['preco']:.2f} | {o['titulo'][:60]}")
    return caminhos


if __name__ == "__main__":
    n = int(sys.argv[sys.argv.index("--produtos") + 1]) if "--produtos" in sys.argv else 4
    arqs = gerar_stories(n)
    if "--prever" in sys.argv and "--telegram" in sys.argv:
        for i, a in enumerate(arqs, 1):
            tg._chamar("sendPhoto", {"chat_id": os.environ["TELEGRAM_DONO_CHAT_ID"],
                                     "caption": f"🧪 PRÉVIA de STORY {i}/{len(arqs)}. Nada será publicado."}, {"photo": open(a, "rb")})
