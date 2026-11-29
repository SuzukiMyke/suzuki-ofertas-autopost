"""Rotina diária, passo 2 (30 min antes de publicar): confere o preço e manda a cola ao dono.

Uso: python3 verificar_preco.py [AAAA-MM-DD]     (padrão: hoje, horário de Brasília)
Regras (decididas pelo dono): variação até 5% mantém; acima disso refaz ou cancela; depois que o post
saiu, ninguém mexe. Cancelar/refazer são aplicados aqui mesmo; refazer pede nova aprovação ao dono.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

import pipeline as pl
import telegram_bot as tg
from artes.legenda import legenda_oferta
from artes.destaque import arte_destaque
from artes.render import recortar_produto
from ofertas import shopee

TMP = Path("saida/rotina")


def main(dia):
    ag = pl.ler_dados(pl.caminho_agenda(dia))
    if not ag:
        return {"acao": "nada", "motivo": f"sem post agendado para {dia}"}
    if pl.agora_brt() >= datetime.fromisoformat(ag["data_post"]):
        return {"acao": "nada", "motivo": "hora de publicar já passou: não mexer depois de postado"}
    if ag["status"] in ("cancelado", "rejeitado", "publicado", "falhou") or ag.get("preco_verificado"):
        return {"acao": "nada", "motivo": f"já tratado ({ag['status']})"}

    o = ag["oferta"]
    atual = shopee.buscar_por_id(o["id"])
    acao, motivo = pl.decidir(ag["preco_arte"], atual)
    res = {"acao": acao, "motivo": motivo, "dia": dia}

    if acao == "cancelar":
        ag["status"] = "cancelado"
        pl.salvar_dados({pl.caminho_agenda(dia): ag}, f"Post de {dia} cancelado: {motivo}")
        tg.avisar_dono(f"⚠️ O post de hoje às {pl.HORA_POST}h foi CANCELADO: {motivo}.\n📦 {tg.nome_curto(o)}")
        return res

    img_rel = ag["imagem"]
    if acao == "refazer":
        TMP.mkdir(parents=True, exist_ok=True)
        img_local = TMP / f"{dia}-v2.jpg"
        arte_destaque(atual, recortar_produto(atual["foto"], Path("saida/fotos")), ag.get("gancho")).save(
            img_local, quality=94)
        img_rel = f"posts/{dia}/post-v2.jpg"
        ag.update({"oferta": atual, "preco_arte": atual["preco"], "imagem": img_rel,
                   "url_imagem": pl.url_publica(img_rel),
                   "legenda": legenda_oferta(atual, ag["legenda"].splitlines()[0], pl.HASHTAGS)})
        pl.salvar_dados({img_rel: img_local}, f"Arte refeita para {dia}")
        ag["status"] = "aguardando"  # arte mudou: precisa de novo OK do dono
        tg.pedir_aprovacao(dia, atual, img_local, f"{dia} às {pl.HORA_POST}h — ARTE REFEITA: {motivo}")
        o = atual
    else:
        img_local = pl.baixar_dados(img_rel, TMP / f"{dia}.jpg")

    # Telegram com o preço de agora: cola ao dono (foto + botão copiar) e post no canal de teste
    res["telegram_cola"] = tg.enviar_cola(o, imagem=img_local)["message_id"]
    res["telegram_canal"] = tg.publicar_canal(o, img_local)["message_id"]
    if ag["status"] == "aguardando" and acao == "manter":
        tg.avisar_dono(f"⏰ O post das {pl.HORA_POST}h ainda não foi aprovado. Toque em ✅ Aprovar na prévia acima.")
    ag["preco_verificado"] = True
    pl.salvar_dados({pl.caminho_agenda(dia): ag}, f"Preço verificado para {dia}: {acao}")
    return res


if __name__ == "__main__":
    print(json.dumps(main(sys.argv[1] if len(sys.argv) > 1 else pl.agora_brt().date().isoformat()),
                     ensure_ascii=False, indent=1))
