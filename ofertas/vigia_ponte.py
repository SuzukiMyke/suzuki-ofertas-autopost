"""Registro de eventos da ponte Telegram-WhatsApp (container Docker no servidor).

Pedido do dono em 10/12/2026: a ponte caiu duas vezes na mesma noite e o log do container se perde nos reinícios e não diz
a hora nem o contexto. Aqui, de minuto em minuto, o servidor copia só os eventos relevantes do log (parada, envio incerto,
reconexão, estado do WhatsApp) para um arquivo permanente, junto com o estado do container e um teste de rede, para
descobrir a causa depois. Não alerta nada (a ponte já tem o próprio alerta) e não mexe na ponte: só lê.

Ver o resumo no servidor:  .venv/bin/python -m ofertas.vigia_ponte [horas]
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import requests

CONTAINER = os.environ.get("PONTE_CONTAINER", "hideki-bridge-amfhaoie-bridge-1")
INTERVALO = 60
MAX_BYTES = 5_000_000
RUINS = {"PARADO", "ENVIO_INCERTO", "TELEGRAM_RECONEXAO_AGENDADA", "TELEGRAM_REVALIDACAO_AGENDADA",
         "PREPARACAO_RETENTATIVA_AGENDADA", "WHATSAPP_DESCONECTADO", "WHATSAPP_AUTH_FALHA", "WHATSAPP_ESTADO"}
CAMPOS = ("code", "valor", "messageId", "attempt", "httpStatus", "causeCode", "motivo", "waitSeconds")


def _arquivo() -> Path:
    return Path(os.environ.get("VIGIA_PONTE_ARQ", str(Path.home() / ".suzuki-ponte-eventos.jsonl")))


def _estado_arquivo() -> Path:
    return _arquivo().with_suffix(".estado.json")


def _aviso_arquivo() -> Path:
    """Estado do aviso de QR em arquivo PRÓPRIO: `registrar` reescreve o estado principal a cada minuto e apagava o marcador (aviso repetido, 21/12/2026)."""
    return _arquivo().with_suffix(".aviso.json")


def interpretar(linha: str) -> dict | None:
    """Uma linha de `docker logs -t` -> evento enxuto, ou None se for rotina (publicação, fila, etc.)."""
    ts, _, resto = linha.partition(" ")
    try:
        d = json.loads(resto)
    except ValueError:
        return None
    if not isinstance(d, dict) or d.get("state") not in RUINS:
        return None
    ev = {"ts": ts, "estado": d["state"]}
    for c in CAMPOS:
        if d.get(c) is not None:
            ev[c] = d[c]
    diag = d.get("diagnostic") or {}
    for c in ("signature", "recoveryAction", "causeCode", "httpStatus", "stage", "outcome"):
        if diag.get(c) is not None and c not in ev:
            ev[c] = diag[c]
    return ev


def _docker(*args, tempo=30) -> str:
    return subprocess.run(["docker", *args], capture_output=True, text=True, timeout=tempo).stdout


def _rede() -> dict:
    """Teste rápido de rede do servidor até o Telegram e o WhatsApp (tempo em segundos ou o erro)."""
    r = {}
    for nome, url in (("telegram", "https://api.telegram.org/"), ("whatsapp", "https://web.whatsapp.com/")):
        t = time.time()
        try:
            r[nome] = f"{requests.get(url, timeout=8).status_code} em {time.time() - t:.1f}s"
        except requests.RequestException as e:
            r[nome] = type(e).__name__
    return r


def registrar(agora: float | None = None) -> int:
    """Copia os eventos novos para o arquivo. Devolve quantos gravou."""
    try:
        est = json.loads(_estado_arquivo().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        est = {}
    desde = est.get("desde") or time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime((agora or time.time()) - 300))
    saida = _docker("logs", "-t", "--since", desde, CONTAINER)   # o docker junta stdout e stderr aqui
    saida += ""
    novos, ultimo = [], est.get("ultimo") or {}
    ultimo_ts = desde
    for linha in saida.splitlines():
        if linha[:4].isdigit():
            ultimo_ts = linha.split(" ", 1)[0]
        ev = interpretar(linha)
        if not ev:
            continue
        chave = (ev["estado"], ev.get("code"), ev.get("valor"))
        if ultimo.get("chave") == list(chave) and ev["ts"][:19] <= (ultimo.get("ts") or "")[:19].replace("T", "T"):
            continue
        # parada repetida a cada 10 s (laço de reinício): grava a primeira e uma por minuto
        if ultimo.get("chave") == list(chave) and ev["ts"][:16] == (ultimo.get("ts") or "")[:16]:
            continue
        ultimo = {"chave": list(chave), "ts": ev["ts"]}
        novos.append(ev)
    if novos:
        insp = _docker("inspect", CONTAINER, "-f", "{{.State.Status}}|{{.RestartCount}}|{{.State.StartedAt}}|{{.State.ExitCode}}").strip()
        status, reinicios, iniciou, saiu = (insp.split("|") + ["", "", "", ""])[:4]
        contexto = {"container": status, "reinicios": reinicios, "iniciou": iniciou, "ultimo_codigo_de_saida": saiu, "rede": _rede()}
        with _arquivo().open("a", encoding="utf-8") as f:
            for ev in novos:
                ev["ctx"] = contexto
                f.write(json.dumps(ev, ensure_ascii=False) + "\n")
        if _arquivo().stat().st_size > MAX_BYTES:
            linhas = _arquivo().read_text(encoding="utf-8").splitlines()
            _arquivo().write_text("\n".join(linhas[len(linhas) // 2:]) + "\n", encoding="utf-8")
    _estado_arquivo().write_text(json.dumps({"desde": ultimo_ts, "ultimo": ultimo}), encoding="utf-8")
    return len(novos)


AVISO_QR = ("⚠️ A ponte do WhatsApp foi desconectada pelo próprio WhatsApp (motivo: LOGOUT) e só volta lendo um QR no celular. "
            "Os posts continuam sendo gerados e aprovados normalmente, mas NÃO estão indo para o canal do WhatsApp. "
            "Peça no chat do projeto: \"reconectar a ponte do WhatsApp\" e deixe o celular na mão (Aparelhos conectados > Conectar aparelho).")
REAVISAR_S = 6 * 3600


def avisar_se_precisa_qr(avisar, agora: float | None = None) -> bool:
    """Se a ponte pede QR (sessão do WhatsApp caiu), avisa o dono UMA vez (de novo só depois de 6 h se seguir parada).
    Quando o WhatsApp volta (CONNECTED), zera o aviso para o próximo incidente. Devolve True se avisou."""
    agora = agora or time.time()
    try:
        ultimo = json.loads(_arquivo().read_text(encoding="utf-8").splitlines()[-1])
        quando = time.mktime(time.strptime(ultimo["ts"][:19], "%Y-%m-%dT%H:%M:%S")) - time.timezone
    except (OSError, ValueError, KeyError, IndexError):
        return False
    try:
        est = json.loads(_aviso_arquivo().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        est = {}
    if ultimo.get("estado") == "WHATSAPP_ESTADO" and ultimo.get("valor") == "CONNECTED":
        if est.pop("aviso_qr", None) is not None:
            _aviso_arquivo().write_text(json.dumps(est), encoding="utf-8")
        return False
    precisa = str(ultimo.get("code", "")).startswith("WHATSAPP_QR_NECESSARIO") and agora - quando < 900
    if not precisa or agora - float(est.get("aviso_qr", 0)) < REAVISAR_S:
        return False
    avisar(AVISO_QR)
    est["aviso_qr"] = agora
    _aviso_arquivo().write_text(json.dumps(est), encoding="utf-8")
    return True


def resumo(horas: float = 6) -> str:
    """Linha do tempo legível dos últimos N horas (hora de Brasília aproximada: UTC-3)."""
    corte = time.time() - horas * 3600
    linhas = []
    try:
        brutas = _arquivo().read_text(encoding="utf-8").splitlines()
    except OSError:
        return "(sem registros ainda)"
    for b in brutas:
        try:
            ev = json.loads(b)
            t = time.mktime(time.strptime(ev["ts"][:19], "%Y-%m-%dT%H:%M:%S")) - time.timezone
        except (ValueError, KeyError):
            continue
        if t < corte:
            continue
        hora = time.strftime("%d/%m %H:%M:%S", time.localtime(t))
        extra = " ".join(f"{k}={ev[k]}" for k in ("code", "valor", "messageId", "httpStatus", "causeCode", "signature", "attempt") if k in ev)
        rede = (ev.get("ctx") or {}).get("rede") or {}
        linhas.append(f"{hora}  {ev['estado']} {extra}   [reinícios={ (ev.get('ctx') or {}).get('reinicios')} rede: tg {rede.get('telegram')}, wa {rede.get('whatsapp')}]")
    return "\n".join(linhas) or "(nada no período)"


if __name__ == "__main__":
    print(resumo(float(sys.argv[1]) if len(sys.argv) > 1 else 6))
