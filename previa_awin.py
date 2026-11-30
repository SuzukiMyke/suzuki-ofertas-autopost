"""Prévia SÓ PARA O DONO VER: monta artes 'estúdio' com ofertas reais da Awin e manda para o Telegram dele.
Não agenda nem publica nada. Uso (no servidor, com ~/.suzuki.env carregado): python previa_awin.py [N]"""
import os
import sys
from pathlib import Path

import requests

import telegram_bot as tg
from artes.carrossel import resumo
from artes.estudio import arte_estudio
from artes.render import baixar_foto
from ofertas import awin


def main(n: int = 4) -> None:
    ofertas = awin.escolher_ofertas(awin.buscar_ofertas(), {}, por_loja=2)[:n]
    if not ofertas:
        sys.exit("Nenhuma oferta da Awin com desconto agora.")
    cache = Path("saida/fotos")
    lam = [arte_estudio(o, baixar_foto(o["foto"], cache), f"{i} / {len(ofertas)}") for i, o in enumerate(ofertas, 1)]
    Path("saida").mkdir(exist_ok=True)
    out = Path("saida/previa_awin.jpg")
    resumo(lam, colunas=2, largura_mini=500).save(out, quality=88)
    legenda = "🧪 PRÉVIA (nada será publicado) — estilo 'estúdio' para foto de fundo branco, produtos reais da Awin:\n" + \
              "\n".join(f"{i}. {o['loja']}: {o['titulo'][:50]} — R$ {o['preco']:.2f} (-{o['desconto_pct']:.0f}%)" for i, o in enumerate(ofertas, 1))
    with open(out, "rb") as f:
        tg._chamar("sendPhoto", {"chat_id": os.environ["TELEGRAM_DONO_CHAT_ID"], "caption": legenda[:1000]}, {"photo": f})
    print(f"Prévia enviada ao Telegram do dono ({len(ofertas)} artes).")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
