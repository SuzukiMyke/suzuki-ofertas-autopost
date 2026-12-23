"""Automação do servidor (pedido do dono, 03/12/2026: "automatizar até o impossível"). Duas coisas, sem o dono rodar comando nenhum:

1) FILA DE PEDIDOS: as sessões (local ou nuvem) escrevem um pedido no arquivo `fila_servidor.json` da branch de dados; o servidor, que já consulta o GitHub
   a cada minuto, executa e grava o resultado. Só existe UMA ação permitida (gerar um carrossel, `postar_carrossel.py`, com argumentos de uma lista fechada)
   e ela só manda a PRÉVIA ao Telegram do dono: nada é publicado sem o toque em Aprovar. Sem `--forcar` (não sobrescreve post aprovado), sem comando livre.
2) ATUALIZAÇÃO DO CÓDIGO: a cada poucos minutos o servidor traz a `main` (só avanço simples, `--ff-only`); a `main` só recebe código por pull request com testes.
   Se algum arquivo .py mudou, confere que o código novo importa sem erro e reinicia o próprio processo (se não importar, avisa e continua com o antigo).

Nada aqui abre porta: o servidor só faz conexões de saída (git/Telegram), como antes."""
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pipeline as pl

FILA = "fila_servidor.json"
RAIZ = Path(__file__).resolve().parent
ARGS_COM_VALOR = {            # opção -> regra do valor
    "--turno": r"[a-z0-9-]{1,20}",
    "--hora": r"(?:[0-9]|1[0-9]|2[0-3])",
    "--tema": r"[a-z0-9_]{1,30}",
    "--produtos": r"(?:[1-9]|1[0-9]|20)",
}


ARGS_REEL = r"\d{4}-\d{2}-\d{2}-reel"   # pedido {"script": "reel", "args": ["--id", "2026-12-23-reel"]}: só manda a prévia


def comando(pedido: dict) -> list[str] | None:
    """Script e argumentos do pedido, ou None se não estiver na lista fechada."""
    args = pedido.get("args")
    if pedido.get("script") == "reel":
        ok = isinstance(args, list) and len(args) == 2 and args[0] == "--id" and re.fullmatch(ARGS_REEL, str(args[1]))
        return ["postar_reel.py", *args] if ok else None
    return ["postar_carrossel.py", *args] if args_validos(args) else None


def args_validos(args) -> bool:
    """Lista fechada de argumentos do `postar_carrossel.py`. Recusa tudo o mais (inclusive --forcar, --agora e qualquer coisa fora do padrão)."""
    if not isinstance(args, list) or not 0 < len(args) <= 8 or not all(isinstance(a, str) for a in args):
        return False
    i = 0
    while i < len(args):
        regra = ARGS_COM_VALOR.get(args[i])
        if regra is None or i + 1 >= len(args) or not re.fullmatch(regra, args[i + 1]):
            return False
        i += 2
    return True


def processar_fila(log=print, avisar=lambda msg: None, executar=subprocess.run) -> int:
    """Executa, no máximo, UM pedido pendente por chamada. Devolve quantos executou (0 ou 1)."""
    fila = pl.ler_dados(FILA, [])
    for pedido in fila:
        if pedido.get("status") != "pendente":
            continue
        pedido_id = str(pedido.get("id", "?"))[:60]
        cmd = comando(pedido)
        if not cmd:
            pedido.update(status="recusado", saida="argumentos fora da lista permitida")
            log(f"fila: pedido {pedido_id} recusado")
        else:
            try:
                r = executar([sys.executable, *cmd], capture_output=True, text=True, timeout=pl.LIMITE_GERACAO_S, cwd=str(RAIZ))
                pedido.update(status="feito" if r.returncode == 0 else "erro", saida=(r.stdout + r.stderr).strip()[-300:])
            except Exception as e:   # timeout ou falha ao iniciar
                pedido.update(status="erro", saida=f"{type(e).__name__}: {e}"[:300])
            log(f"fila: pedido {pedido_id} {pedido['status']}")
            if pedido["status"] == "erro":
                avisar(f"⚠️ Pedido {pedido_id} do servidor deu erro: {pedido['saida'][-150:]}")
        pedido["terminado"] = datetime.now().isoformat(timespec="seconds")
        pl.salvar_dados({FILA: fila}, f"Fila do servidor: pedido {pedido_id} {pedido['status']}")
        return 1
    return 0


def _git(*args, timeout=120):
    return subprocess.run(["git", *args], cwd=str(RAIZ), capture_output=True, text=True, timeout=timeout)


def atualizar_codigo(log=print, avisar=lambda msg: None) -> bool:
    """Traz a main (só avanço simples). Devolve True se o processo deve reiniciar (algum .py mudou e o código novo importa sem erro)."""
    if _git("fetch", "-q", "origin", "main").returncode != 0:
        return False
    atual, novo = _git("rev-parse", "HEAD").stdout.strip(), _git("rev-parse", "origin/main").stdout.strip()
    if not atual or atual == novo:
        return False
    mudou = [f for f in _git("diff", "--name-only", "HEAD", "origin/main").stdout.split() if f.endswith(".py")]
    if _git("pull", "--ff-only", "-q").returncode != 0:
        log("atualização: pull recusado (não é avanço simples); segue com o código atual")
        return False
    log(f"atualização: código atualizado ({len(mudou)} arquivo(s) .py)")
    if not mudou:
        return False
    teste = subprocess.run([sys.executable, "-c", "import servidor"], cwd=str(RAIZ), capture_output=True, text=True, timeout=120)
    if teste.returncode != 0:
        log("atualização: o código novo NÃO importa; mantém o processo atual")
        avisar("⚠️ O servidor trouxe código novo que não importa; segui com o antigo. Preciso de ajuda para conferir.")
        return False
    return True


def reiniciar() -> None:
    """Reinicia o próprio processo (mesmo Python, mesmos argumentos e variáveis de ambiente)."""
    os.execv(sys.executable, [sys.executable, *sys.argv])
