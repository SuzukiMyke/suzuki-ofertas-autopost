"""Prévia do mini-listão (voz + legenda palavra por palavra), SÓ PARA O DONO VER no Telegram. Não agenda nem publica nada.
Escolhe 3 ofertas (mesmas fontes do carrossel), gera a frase 'para que serve' (filtrada), monta o vídeo e envia.
Voz: Piper local (PIPER_MODELO). Sem a voz instalada, sai só com legenda. Sem custo: nenhuma IA paga é usada.
Uso (no servidor, com ~/.suzuki.env carregado): python previa_listao.py"""
from datetime import date
from pathlib import Path

import pipeline as pl
import postar_carrossel as pc
import telegram_bot as tg
from artes.render import baixar_foto
from ofertas import usos
from reels import roteiro
from reels.listao import montar_listao
from reels.reel import duracao


def main() -> None:
    candidatas = pc.escolher(12, pl.ler_dados("historico.json", {}), pl.ler_dados("titulos_recentes.json", []), patamar=False)
    ofertas = roteiro.escolher_listao(candidatas, 3)   # mesmo patamar de preço (o tema nasce do que existe)
    if len(ofertas) < 3:
        raise SystemExit(f"Só {len(ofertas)} ofertas da mesma faixa de preço agora: mini-listão não gerado.")
    mapa = usos.para_que_serve(ofertas)
    for o in ofertas:
        if o["id"] in mapa:
            o["uso"] = mapa[o["id"]]
    cache = Path("saida/fotos")
    fotos = [baixar_foto(o["foto"], cache) for o in ofertas]
    saida, com_voz = montar_listao(ofertas, fotos, pc.palavra_do_post(date.today()), Path("saida/previa_listao.mp4"))
    legenda = (f"🎬 PRÉVIA do MINI-LISTÃO ({duracao(saida):.0f} s, {'com voz Piper' if com_voz else 'SEM voz: voz não instalada'}, "
               "legenda palavra por palavra, ainda com a foto no lugar do produto em uso). Nada será publicado.\n" +
               "\n".join(f"{i}. {o['loja']}: {o['titulo'][:45]} — R$ {o['preco']:.2f}" + (f" — {o['uso']}" if o.get("uso") else "")
                         for i, o in enumerate(ofertas, 1)))
    tg.enviar_video(saida, legenda)
    print(f"Prévia enviada ao Telegram do dono ({len(ofertas)} produtos, {duracao(saida):.0f} s, voz={'sim' if com_voz else 'não'}).")


if __name__ == "__main__":
    main()
