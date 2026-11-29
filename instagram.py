"""Publicação direta no Instagram pela API oficial da Meta (Instagram API com login do Instagram).

Segredo só por variável de ambiente: INSTAGRAM_TOKEN (nunca no código, no git nem em log).
`me` = a conta dona do token (@suzukiofertas), então não precisa de id.
"""
import os
import time

import requests

BASE = "https://graph.instagram.com/v23.0"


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
    cont = _chamar("POST", "me/media", image_url=url_imagem, caption=legenda)["id"]
    for _ in range(espera_max // 3):
        estado = _chamar("GET", cont, fields="status_code").get("status_code")
        if estado == "FINISHED":
            break
        if estado in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram recusou a imagem (status {estado})")
        time.sleep(3)
    else:
        raise RuntimeError("Instagram não terminou de processar a imagem a tempo")
    midia = _chamar("POST", "me/media_publish", creation_id=cont)["id"]
    link = _chamar("GET", midia, fields="permalink").get("permalink")
    return {"id": midia, "link": link}


def limite_restante() -> int:
    d = _chamar("GET", "me/content_publishing_limit", fields="quota_usage,config")["data"][0]
    return d["config"]["quota_total"] - d["quota_usage"]


def renovar_token() -> str:
    """Estende o token por mais 60 dias (vale se ele tem 24h+ e ainda não expirou). Devolve o token novo."""
    r = requests.get("https://graph.instagram.com/refresh_access_token", timeout=30,
                     params={"grant_type": "ig_refresh_token", "access_token": os.environ["INSTAGRAM_TOKEN"]})
    j = r.json()
    if "access_token" not in j:
        raise RuntimeError(f"Renovação falhou: {j.get('error', {}).get('message', 'erro')}")
    return j["access_token"]
