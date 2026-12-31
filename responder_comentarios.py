"""Responde quem comenta QUERO nos posts e manda o link na DM, pela API oficial da Meta.

DESLIGADO por padrão: só roda com RESPOSTA_AUTOMATICA=1 no servidor (ligar depende do ok do dono).
`python responder_comentarios.py --simular` mostra o que faria, sem enviar nem gravar nada.
Permissões que a chave precisa além das atuais: instagram_manage_comments, pages_read_engagement, pages_show_list.
A Meta aceita UMA mensagem privada por comentário, até 7 dias depois dele.
No repositório (público) só ficam os ids dos comentários já tratados: nada de nome ou texto de quem comentou.
"""
import argparse
import json
import os
import re
import unicodedata
from datetime import datetime, timedelta, timezone

import requests

import instagram
import pipeline as pl
import telegram_bot as tg
from ofertas import shopee

PERFIL = "suzukiofertas"
DIAS = 7
MAXIMO_POR_RODADA = 20
ARQ_INICIO = "respostas/inicio.json"
ENVIADO = "Te mandei no direct 📩"
NAO_CHEGOU = "Não consegui te mandar no direct. Me chama lá que eu envio o link 😉"
QUAL_NUMERO = "Qual número você quer? Comenta QUERO + o número 😉"


def ligado() -> bool:
    return os.environ.get("RESPOSTA_AUTOMATICA") == "1"


def pedido(texto: str) -> tuple[bool, int | None]:
    """(pediu?, número do item). Vale "quero", "QUERO 3", "quero o 3", "3 quero"."""
    t = unicodedata.normalize("NFKD", texto or "").encode("ascii", "ignore").decode().lower()
    if not re.search(r"(?<![a-z])quero(?![a-z])", t) or "comenta quero" in t:
        return False, None
    m = re.search(r"(?<!\d)(\d{1,2})(?!\d)", t)
    return True, int(m[1]) if m else None


def _data(s: str) -> datetime:
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%S%z")


def comentarios(media_id: str) -> list[dict]:
    return instagram._chamar("GET", f"{media_id}/comments", fields="id,text,timestamp,from", limit=50).get("data", [])


def responder(comentario_id: str, texto: str):
    instagram._chamar("POST", f"{comentario_id}/replies", message=texto)


def mandar_dm(comentario_id: str, texto: str):
    """Mensagem privada ao autor do comentário. Exige o token da Página, obtido com o token do sistema."""
    uid = os.environ["INSTAGRAM_USER_ID"]
    paginas = instagram._chamar("GET", "me/accounts", fields="access_token,instagram_business_account").get("data", [])
    token = next((p["access_token"] for p in paginas
                  if (p.get("instagram_business_account") or {}).get("id") == uid), None)
    if not token:
        raise RuntimeError("Página do Instagram não encontrada na chave")
    r = requests.post(f"{instagram.BASE}/{uid}/messages", headers={"Authorization": f"Bearer {token}"}, timeout=60,
                      json={"recipient": {"comment_id": comentario_id}, "message": {"text": texto}})
    if r.status_code != 200:
        try:
            motivo = r.json()["error"]["message"]
        except (ValueError, KeyError):
            motivo = f"HTTP {r.status_code}"
        raise RuntimeError(f"DM falhou: {motivo}")


def oferta_do_post(ag: dict, numero: int | None) -> dict | None:
    """Produto que a pessoa pediu; None quando é carrossel e falta (ou não existe) o número."""
    ofertas = ag.get("ofertas")
    if ofertas:
        return ofertas[numero - 1] if numero and 1 <= numero <= len(ofertas) else None
    if not ag.get("link"):
        return None
    try:
        o = shopee.converter(ag["link"])
    except Exception:
        o = {}
    if not (o.get("nome") or o.get("titulo") or "").strip():
        o = {"nome": "produto do Reel"}
    return {**o, "link_afiliado": ag["link"]}


def _posts(agora: datetime):
    for id_post in pl.listar_agendas(agora.date() - timedelta(days=DIAS)):
        ag = pl.ler_dados(pl.caminho_agenda(id_post))
        if ag and ag.get("status") == "publicado" and ag.get("instagram_id") and (ag.get("ofertas") or ag.get("link")):
            yield id_post, ag


def rodar(simular: bool = False, log=print) -> int:
    """Uma rodada. Devolve quantos comentários tratou (ou trataria)."""
    if not simular and not ligado():
        return 0
    agora = datetime.now(timezone.utc)
    inicio = pl.ler_dados(ARQ_INICIO)
    if not inicio:   # ao ligar, não sai respondendo comentário antigo (o dono já pode ter respondido)
        inicio = {"desde": agora.isoformat()}
        if not simular:
            pl.salvar_dados({ARQ_INICIO: inicio}, "Resposta automática ligada")
    desde = max(datetime.fromisoformat(inicio["desde"]), agora - timedelta(days=DIAS))
    feitos = 0
    for id_post, ag in _posts(pl.agora_brt()):
        arq = f"respostas/{id_post}.json"
        tratados = (pl.ler_dados(arq) or {}).get("ids", [])
        for c in comentarios(ag["instagram_id"]):
            autor = c.get("from") or {}
            if feitos >= MAXIMO_POR_RODADA:
                return feitos
            if c["id"] in tratados or autor.get("username") == PERFIL or (autor.get("id") and autor["id"] == os.environ.get("INSTAGRAM_USER_ID")):
                continue
            quis, numero = pedido(c.get("text", ""))
            if not quis or _data(c["timestamp"]) < desde:
                continue
            oferta = oferta_do_post(ag, numero)
            feitos += 1
            if simular:
                log(f"{id_post}: " + (f"mandaria o item {numero or 1}" if oferta else "perguntaria o número"))
                continue
            tratados.append(c["id"])   # grava antes de enviar: na dúvida, não manda duas vezes
            pl.salvar_dados({arq: {"ids": tratados}}, f"Comentário tratado em {id_post}")
            try:
                if not oferta:
                    responder(c["id"], QUAL_NUMERO)
                    continue
                try:
                    mandar_dm(c["id"], tg.texto_dm(oferta))
                except Exception as e:
                    responder(c["id"], NAO_CHEGOU)
                    tg.avisar_dono(f"⚠️ {id_post}: a DM automática não saiu ({e}). Responda essa pessoa pelo Instagram.")
                    continue
                responder(c["id"], ENVIADO)
            except Exception as e:
                log(f"resposta em {id_post}: erro {type(e).__name__}")
    return feitos


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--simular", action="store_true")
    a = p.parse_args()
    print(json.dumps({"comentarios": rodar(simular=a.simular), "ligado": ligado()}))
