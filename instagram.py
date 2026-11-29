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


def limite_restante() -> int:
    d = _chamar("GET", f"{_uid()}/content_publishing_limit", fields="quota_usage,config")["data"][0]
    return d["config"]["quota_total"] - d["quota_usage"]
