"""Troca a chave do Instagram no servidor. Quem cola a chave é o dono; ela não aparece na tela nem em log.

Uso (no servidor, com terminal): python3 trocar_chave_instagram.py
Só grava se a chave tiver todas as permissões e for do usuário do sistema (que não vence). Guarda cópia do
arquivo anterior e reinicia o serviço (o systemd sobe de novo sozinho, Restart=always).
"""
import getpass
import json
import os
import re
import signal
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ARQUIVO = Path.home() / ".suzuki.env"
NECESSARIAS = {"instagram_basic", "instagram_content_publish", "instagram_manage_messages",
               "instagram_manage_comments", "pages_read_engagement", "pages_show_list"}


def consultar(caminho: str, chave: str, **params) -> dict:
    url = f"https://graph.facebook.com/v23.0/{caminho}?" + urllib.parse.urlencode({**params, "access_token": chave})
    try:
        return json.load(urllib.request.urlopen(url, timeout=30))
    except urllib.error.HTTPError as e:   # nunca mostra a URL: ela leva a chave
        raise SystemExit(f"A Meta recusou a chave (HTTP {e.code}). Nada foi alterado.") from None
    except urllib.error.URLError:
        raise SystemExit("Sem resposta da Meta. Nada foi alterado.") from None


def problema(chave: str, ig_id: str) -> str | None:
    tem = {p["permission"] for p in consultar("me/permissions", chave)["data"] if p["status"] == "granted"}
    if NECESSARIAS - tem:
        return "faltam permissões: " + ", ".join(sorted(NECESSARIAS - tem))
    if "System User" not in consultar("me", chave, fields="name").get("name", ""):
        return "essa chave é de uma pessoa, não do usuário do sistema (ela vence)"
    paginas = consultar("me/accounts", chave, fields="instagram_business_account").get("data", [])
    if not any((p.get("instagram_business_account") or {}).get("id") == ig_id for p in paginas):
        return "a chave não enxerga a Página ligada ao @suzukiofertas"
    return None


def trocar(texto: str, chave: str) -> str:
    novo, n = re.subn(r"(?m)^INSTAGRAM_TOKEN=.*$", lambda _: f'INSTAGRAM_TOKEN="{chave}"', texto)
    if n != 1:
        raise SystemExit("Não achei a linha da chave no arquivo. Nada foi alterado.")
    return novo


def main():
    chave = getpass.getpass("Cole a chave nova (não aparece na tela) e aperte Enter: ").strip().strip('"')
    if not re.fullmatch(r"[A-Za-z0-9_-]{50,}", chave):
        raise SystemExit("Isso não parece uma chave. Nada foi alterado.")
    texto = ARQUIVO.read_text()
    ig = re.search(r'(?m)^INSTAGRAM_USER_ID=["\']?(\d+)', texto)
    if not ig:
        raise SystemExit("Não achei o id do Instagram no arquivo. Nada foi alterado.")
    motivo = problema(chave, ig[1])
    if motivo:
        raise SystemExit(f"Não troquei: {motivo}.")
    for arq, conteudo in ((Path(f"{ARQUIVO}.bak-chave"), texto), (ARQUIVO, trocar(texto, chave))):
        with open(os.open(arq, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
            f.write(conteudo)
    pid = int(subprocess.run(["systemctl", "show", "suzuki-autopost", "-p", "MainPID", "--value"],
                             capture_output=True, text=True, check=True).stdout or 0)
    if pid > 1:
        os.kill(pid, signal.SIGTERM)
    print("Pronto: chave nova gravada com todas as permissões; o serviço está reiniciando.")


if __name__ == "__main__":
    main()
