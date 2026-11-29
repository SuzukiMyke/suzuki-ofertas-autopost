"""Roda a cada poucos minutos: registra os toques do dono (Aprovar/Cancelar) e publica o que está aprovado.

Nada vai ao Instagram sem o toque em "Aprovar". Depois de publicado, nunca mexe de novo.
"""
from datetime import timedelta

import instagram
import pipeline as pl
import telegram_bot as tg


def registrar_cliques():
    for acao, dia, id_clique, _msg in tg.ler_cliques():
        ag = pl.ler_dados(pl.caminho_agenda(dia))
        if not ag:
            tg.responder_clique(id_clique, "Post não encontrado.")
        elif ag["status"] in ("publicado", "cancelado"):
            tg.responder_clique(id_clique, f"Esse post já está '{ag['status']}'.")
        else:
            ag["status"] = "aprovado" if acao == "ap" else "rejeitado"
            pl.salvar_dados({pl.caminho_agenda(dia): ag}, f"Dono {ag['status']} o post de {dia}")
            tg.responder_clique(id_clique, "Aprovado ✅ Vai ao ar às %dh." % pl.HORA_POST if acao == "ap"
                                else "Cancelado ❌")


def publicar_aprovados():
    agora = pl.agora_brt()
    for dia in (agora.date(), agora.date() - timedelta(days=1)):
        ag = pl.ler_dados(pl.caminho_agenda(dia))
        if not ag or not pl.deve_publicar(ag, agora):
            continue
        try:
            r = instagram.publicar_foto(ag["url_imagem"], ag["legenda"])
        except Exception as e:  # avisa uma vez e para (não repete a cada rodada)
            ag["status"] = "falhou"
            pl.salvar_dados({pl.caminho_agenda(dia): ag}, f"Falha ao publicar {dia}")
            tg.avisar_dono(f"⚠️ Não consegui publicar o post de {dia}: {e}")
            continue
        ag.update({"status": "publicado", "instagram_id": r["id"], "instagram_link": r["link"]})
        pl.salvar_dados({pl.caminho_agenda(dia): ag}, f"Post de {dia} publicado")
        tg.avisar_dono(f"✅ Post publicado no Instagram: {r['link']}")


if __name__ == "__main__":
    registrar_cliques()
    publicar_aprovados()
