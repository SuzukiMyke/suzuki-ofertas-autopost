"""Roda a cada poucos minutos: registra os toques do dono (Aprovar/Cancelar) e publica o que está aprovado.

Nada vai ao Instagram sem o toque em "Aprovar". Depois de publicado, nunca mexe de novo.
"""
from datetime import datetime, timedelta

import instagram
import pipeline as pl
import postar_reel
import telegram_bot as tg
from ofertas import encaminhar


def _hora(ag):
    return f"{datetime.fromisoformat(ag['data_post']):%H:%M}"


def registrar_cliques(espera=0, ao_receber_mensagens=None):
    cliques, mensagens, ofertas = tg.ler_novidades(espera)
    if mensagens and ao_receber_mensagens:
        ao_receber_mensagens(mensagens)
    for m in ofertas:   # oferta encaminhada pelo dono: converte o link e posta no canal (ofertas/encaminhar.py)
        try:
            print(f"[encaminhada] {encaminhar.processar(m)}", flush=True)
        except Exception as e:
            print(f"[encaminhada] erro: {type(e).__name__}: {e}", flush=True)
    for acao, id_post, id_clique, msg, teclado in cliques:
        if acao in ("fs", "fn"):   # SIM/NÃO de oferta encaminhada com preço diferente
            encaminhar.decidir(acao, id_post, id_clique, msg, teclado)
            continue
        ag = pl.ler_dados(pl.caminho_agenda(id_post))
        if not ag:
            tg.responder_clique(id_clique, "Post não encontrado.")
            tg.fechar_botoes(msg, "Post não encontrado", teclado)
        elif ag["status"] in ("publicado", "cancelado"):
            tg.responder_clique(id_clique, f"Esse post já está '{ag['status']}'.")
            tg.fechar_botoes(msg, "✅ Já publicado" if ag["status"] == "publicado" else "❌ Cancelado", teclado)
        else:
            tg.fechar_botoes(msg, "⏳ Registrando…", teclado)  # resposta imediata; o rótulo final vem depois de gravar
            ag["status"] = "aprovado" if acao == "ap" else "rejeitado"
            pl.salvar_dados({pl.caminho_agenda(id_post): ag}, f"Dono {ag['status']} o post {id_post}")
            if acao == "ap":
                tg.responder_clique(id_clique, f"Aprovado ✅ Publica às {_hora(ag)}.")
                tg.fechar_botoes(msg, f"✅ Aprovado — publica às {_hora(ag)}", teclado)
            else:
                tg.responder_clique(id_clique, "Cancelado ❌")
                tg.fechar_botoes(msg, "❌ Cancelado", teclado)


def deve_postar_no_canal(o: dict) -> bool:
    """Só vai ao canal o produto que ainda não foi nele (dono, 07/12/2026)."""
    return not (o.get("fonte") == "canal" or o.get("ja_no_canal"))


ESPERA_PRECO = timedelta(hours=2)   # Reel: por quanto tempo insiste se a loja estiver fora


def _liberar_reel(ag, agora) -> bool:
    """Reel só sai se o link existe e o preço bate no momento de publicar (dono, 21/12/2026).

    Com `legenda_modelo` o preço está só na legenda: entra o valor de agora (dono, 02/01/2027)."""
    modelo, atual = ag.get("legenda_modelo"), None
    try:
        if modelo:
            atual, motivo = postar_reel.preco_para_legenda(ag["link"], ag["preco"])
        else:
            motivo = postar_reel.problema_de_preco(ag["link"], ag["preco"])
    except Exception as e:
        if agora - datetime.fromisoformat(ag["data_post"]) < ESPERA_PRECO:
            print(f"[reel] preço não conferido ({type(e).__name__}); tento de novo", flush=True)
            return False
        motivo = "não consegui conferir o preço na loja por 2 horas"
    if motivo:
        ag["status"] = "falhou"
        pl.salvar_dados({pl.caminho_agenda(ag["id"]): ag}, f"Reel {ag['id']} não publicado")
        tg.avisar_dono(f"⚠️ NÃO publiquei o Reel {ag['id']}: {motivo}.")
        return False
    if modelo:
        ag["legenda"] = modelo.replace(postar_reel.MARCA, postar_reel.reais(atual))
    return True


def _enviar_dm(ag):
    """A DM de quem comentar QUERO no Reel; sem o nome do produto, sai genérica em vez de não sair."""
    try:
        oferta = postar_reel.oferta_do_link(ag["link"])
    except Exception:
        oferta = {}
    if not (oferta.get("nome") or "").strip():
        oferta = {"nome": "produto do Reel"}
    try:
        tg.enviar_dm_reel({**oferta, "link_afiliado": ag["link"]})
    except Exception as e:
        print(f"[reel] DM não enviada ({type(e).__name__})", flush=True)


def _publicar(ag):
    if ag.get("tipo") == "reel":
        return instagram.publicar_reel(ag["url_video"], ag["legenda"])
    if ag.get("tipo") == "carrossel":
        return instagram.publicar_carrossel(ag["urls_imagens"], ag["legenda"])
    return instagram.publicar_foto(ag["url_imagem"], ag["legenda"])


def publicar_aprovados():
    agora = pl.agora_brt()
    for id_post in pl.listar_agendas(agora.date() - timedelta(days=1)):
        ag = pl.ler_dados(pl.caminho_agenda(id_post))
        if not ag or not pl.deve_publicar(ag, agora):
            continue
        if ag.get("tipo") == "reel" and not _liberar_reel(ag, agora):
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
        tg.avisar_dono(f"✅ Post publicado no Instagram: {r['link']}" + (f"\n{ag['lembrete']}" if ag.get("lembrete") else ""))
        if ag.get("tipo") == "reel":
            _enviar_dm(ag)
        if ag.get("tipo") == "carrossel":  # os produtos (com link de afiliado) vão para o canal do Telegram
            for o, url in zip(ag["ofertas"], ag["urls_produtos"]):
                if not deve_postar_no_canal(o):   # já está no canal (veio dele ou o mesmo produto foi postado lá): não repete
                    continue
                try:
                    tg.publicar_canal(o, url)
                except Exception as e:
                    tg.avisar_dono(f"⚠️ Falhou ao postar no canal: {e}")


if __name__ == "__main__":
    registrar_cliques()
    publicar_aprovados()
