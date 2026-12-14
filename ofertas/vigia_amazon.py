"""Vigia do link curto da Amazon (serviço do PC do dono, pc/amazon_curto_pc.py).

Pedido do dono em 08/12/2026: se o serviço parar (PC desligado, sessão da Amazon caída), ele não pode descobrir só quando vir o
link completo no canal. Roda no servidor, de 5 em 5 minutos: 2 falhas seguidas abrem um INCIDENTE no Telegram do dono; quando
volta, avisa RECUPERADO. O estado fica em arquivo (o servidor reinicia a cada código novo).
"""
import json
import os
import time
from pathlib import Path

import requests

INTERVALO = 300      # segundos entre verificações
FALHAS_PARA_ALERTA = 2


def _arquivo() -> Path:
    return Path(os.environ.get("VIGIA_AMAZON_ARQ", str(Path.home() / ".suzuki-vigia-amazon.json")))


def _no_servidor() -> bool:
    """O serviço roda no próprio servidor (contêiner, desde 13/12/2026) ou no PC do dono?"""
    return any(h in os.environ.get("AMAZON_CURTO_PC_URL", "") for h in ("127.0.0.1", "localhost"))


def _checar() -> tuple[bool, str]:
    base, token = os.environ.get("AMAZON_CURTO_PC_URL", ""), os.environ.get("AMAZON_CURTO_PC_TOKEN", "")
    try:
        r = requests.get(base.rstrip("/") + "/saude", params={"token": token}, timeout=45)
        corpo = r.json() if r.status_code == 200 else {}
    except (requests.RequestException, ValueError):
        if _no_servidor():
            return False, "o serviço do link curto no servidor não respondeu (contêiner parado ou travado)"
        return False, "o PC não respondeu (desligado, sem rede ou o serviço não está rodando)"
    if corpo.get("ok"):
        return True, ""
    motivo = str(corpo.get("motivo") or f"http {r.status_code}")
    if "sessão caiu" in motivo or "sessao" in motivo:
        return False, "o login da conta de afiliados caiu (é preciso entrar de novo)"
    return False, f"o serviço respondeu com erro ({motivo})"


def verificar(avisar, agora=None) -> str | None:
    """Uma rodada. Devolve o que aconteceu (para o log): None, 'incidente' ou 'recuperado'."""
    if not (os.environ.get("AMAZON_CURTO_PC_URL") and os.environ.get("AMAZON_CURTO_PC_TOKEN")):
        return None
    agora = agora or time.time()
    try:
        est = json.loads(_arquivo().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        est = {}
    est = {"falhas": int(est.get("falhas") or 0), "incidente_desde": est.get("incidente_desde") or 0}
    ok, motivo = _checar()
    r = None
    if ok:
        if est["incidente_desde"]:
            minutos = int((agora - est["incidente_desde"]) / 60)
            avisar(f"🟢 RECUPERADO | Link curto Amazon | voltou a funcionar (ficou fora cerca de {minutos} min). "
                   "Os posts da Amazon voltam a sair com o link curto.")
            r = "recuperado"
        est = {"falhas": 0, "incidente_desde": 0}
    else:
        est["falhas"] += 1
        if est["falhas"] >= FALHAS_PARA_ALERTA and not est["incidente_desde"]:
            est["incidente_desde"] = agora
            como = ("o contêiner religa sozinho; se o login caiu, peça ao Claude para refazer o login da Amazon no servidor."
                    if _no_servidor() else "ligue o PC e confira se o serviço está rodando; se o login caiu, rode o comando de "
                    "login do pc/amazon_curto_pc.py e entre de novo na conta de afiliados.")
            avisar(f"🔴 INCIDENTE | Link curto Amazon | {motivo}. Enquanto isso os posts da Amazon saem com o link completo "
                   f"(a comissão é a mesma, só fica mais longo). Para voltar: {como}")
            r = "incidente"
    _arquivo().write_text(json.dumps(est), encoding="utf-8")
    return r
