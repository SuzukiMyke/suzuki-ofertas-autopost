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


def _publicar(ag):
    if ag.get("tipo") == "carrossel":
        return instagram.publicar_carrossel(ag["urls_imagens"], ag["legenda"])
    return instagram.publicar_foto(ag["url_imagem"], ag["legenda"])


def publicar_aprovados():
    agora = pl.agora_brt()
    for id_post in pl.listar_agendas(agora.date() - timedelta(days=1)):
        ag = pl.ler_dados(pl.caminho_agenda(id_post))
        if not ag or not pl.deve_publicar(ag, agora):
            continue
        try:
            r = _publicar(ag)
        except Exception as e:  # avisa uma vez e para (não repete a cada rodada)
            ag["status"] = "falhou"
            pl.salvar_dados({pl.caminho_agenda(id_post): ag}, f"Falha ao publicar {id_post}")
            tg.avisar_dono(f"⚠️ Não consegui publicar o post {id_post}: {e}")
            continue
        ag.update({"status": "publicado", "instagram_id": r["id"], "instagram_link": r["link"]})
        pl.salvar_dados({pl.caminho_agenda(id_post): ag}, f"Post {id_post} publicado")
        tg.avisar_dono(f"✅ Post publicado no Instagram: {r['link']}")
        if ag.get("tipo") == "carrossel":  # os produtos (com link de afiliado) vão para o canal do Telegram
            for o, url in zip(ag["ofertas"], ag["urls_produtos"]):
                try:
                    tg.publicar_canal(o, url)
                except Exception as e:
                    tg.avisar_dono(f"⚠️ Falhou ao postar no canal: {e}")


if __name__ == "__main__":
    registrar_cliques()
    publicar_aprovados()
