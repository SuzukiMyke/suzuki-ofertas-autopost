"""Prévia de Reel SÓ PARA O DONO VER: escolhe 4 ofertas do dia (mesmas fontes do carrossel), monta o vídeo e manda ao Telegram dele.
Não agenda nem publica nada. Uso (no servidor, com ~/.suzuki.env carregado): python previa_reel.py"""
from datetime import date
from pathlib import Path

import pipeline as pl
import postar_carrossel as pc
import telegram_bot as tg
from artes.render import baixar_foto
from reels.reel import duracao, montar_reel


def main() -> None:
    ofertas = pc.escolher(4, pl.ler_dados("historico.json", {}), pl.ler_dados("titulos_recentes.json", []))
    if len(ofertas) < 3:
        raise SystemExit(f"Só {len(ofertas)} ofertas boas agora: Reel não gerado.")
    cache = Path("saida/fotos")
    fotos = [baixar_foto(o["foto"], cache) for o in ofertas]
    hoje = date.today()
    titulo = (f"Qual desses {len(ofertas)} achados você levaria?" if max(o["preco"] for o in ofertas) <= 100
              else f"Qual dessas {len(ofertas)} ofertas você levaria?")   # "achado" só para coisa barata (até R$ 100)
    saida = montar_reel(ofertas, fotos, titulo, pc.palavra_do_post(hoje), Path("saida/previa_reel.mp4"))
    legenda = (f"🎬 PRÉVIA de REEL (sem voz e sem música, nada será publicado) — {duracao(saida):.0f} s\n" +
               "\n".join(f"{i}. {o['loja']}: {o['titulo'][:45]} — R$ {o['preco']:.2f}" for i, o in enumerate(ofertas, 1)))
    tg.enviar_video(saida, legenda)
    print(f"Prévia do Reel enviada ao Telegram do dono ({len(ofertas)} produtos, {duracao(saida):.0f} s).")


if __name__ == "__main__":
    main()
