"""Publicação direta no Instagram pela API oficial da Meta (login unificado, token de usuário do sistema).

Variáveis de ambiente (nunca no código, no git nem em log):
  INSTAGRAM_TOKEN    token do usuário do sistema (não expira)
  INSTAGRAM_USER_ID  id numérico da conta do Instagram (@suzukiofertas)
"""
import os
import time

import requests

BASE = "https://graph.facebook.com/v23.0"


def _uid() -> str:
    return os.environ["INSTAGRAM_USER_ID"]


def _chamar(metodo, caminho, **params):
    params["access_token"] = os.environ["INSTAGRAM_TOKEN"]
    r = requests.request(metodo, f"{BASE}/{caminho}", params=params if metodo == "GET" else None,
                         data=params if metodo == "POST" else None, timeout=60)
    try:
        j = r.json()
    except ValueError:
        j = {"error": {"message": f"HTTP {r.status_code}"}}
    if "error" in j:
        # nunca devolve a URL (tem o token): só a mensagem da Meta
        raise RuntimeError(f"Instagram {caminho} falhou: {j['error'].get('message', 'erro')}")
    return j


def publicar_foto(url_imagem: str, legenda: str, espera_max: int = 60) -> dict:
    """Cria o container, espera ficar pronto e publica. Devolve {'id', 'link'}."""
    cont = _chamar("POST", f"{_uid()}/media", image_url=url_imagem, caption=legenda)["id"]
    for _ in range(espera_max // 3):
        estado = _chamar("GET", cont, fields="status_code").get("status_code")
        if estado == "FINISHED":
            break
        if estado in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram recusou a imagem (status {estado})")
        time.sleep(3)
    else:
        raise RuntimeError("Instagram não terminou de processar a imagem a tempo")
    midia = _chamar("POST", f"{_uid()}/media_publish", creation_id=cont)["id"]
    link = _chamar("GET", midia, fields="permalink").get("permalink")
    return {"id": midia, "link": link}


def _esperar(container: str, espera_max: int = 90):
    for _ in range(espera_max // 3):
        estado = _chamar("GET", container, fields="status_code").get("status_code")
        if estado == "FINISHED":
            return
        if estado in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram recusou a mídia (status {estado})")
        time.sleep(3)
    raise RuntimeError("Instagram não terminou de processar a mídia a tempo")


def _container_reel(url_video: str, legenda: str) -> str:
    """Cria o container do Reel (marcado como feito com IA) e espera o Instagram processar o vídeo. Ainda não publica."""
    cont = _chamar("POST", f"{_uid()}/media", media_type="REELS", video_url=url_video, caption=legenda,
                   share_to_feed="true", is_ai_generated="true")["id"]
    _esperar(cont, espera_max=300)
    return cont


def testar_reel(url_video: str, legenda: str) -> None:
    """Só confere se o Instagram aceita o vídeo: o container não é publicado e expira sozinho em 24 h."""
    _container_reel(url_video, legenda)


def publicar_reel(url_video: str, legenda: str) -> dict:
    midia = _chamar("POST", f"{_uid()}/media_publish", creation_id=_container_reel(url_video, legenda))["id"]
    return {"id": midia, "link": _chamar("GET", midia, fields="permalink").get("permalink")}


LIMITE_CARROSSEL = 20


def publicar_carrossel(urls: list[str], legenda: str) -> dict:
    """Carrossel de 2 a 20 imagens (limite da documentação oficial da Meta, conferida em 02/12/2026): um container por imagem, junta num container-pai e publica."""
    if not 2 <= len(urls) <= LIMITE_CARROSSEL:
        raise ValueError(f"Carrossel precisa de 2 a {LIMITE_CARROSSEL} imagens")
    filhos = []
    for u in urls:
        c = _chamar("POST", f"{_uid()}/media", image_url=u, is_carousel_item="true")["id"]
        _esperar(c)
        filhos.append(c)
    pai = _chamar("POST", f"{_uid()}/media", media_type="CAROUSEL", children=",".join(filhos), caption=legenda)["id"]
    _esperar(pai)
    midia = _chamar("POST", f"{_uid()}/media_publish", creation_id=pai)["id"]
    return {"id": midia, "link": _chamar("GET", midia, fields="permalink").get("permalink")}


def limite_restante() -> int:
    d = _chamar("GET", f"{_uid()}/content_publishing_limit", fields="quota_usage,config")["data"][0]
    return d["config"]["quota_total"] - d["quota_usage"]
