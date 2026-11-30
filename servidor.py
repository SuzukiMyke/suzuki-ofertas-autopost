"""Servidor 24h (roda no servidor do dono): botões do Telegram na hora, publicação no horário e geração diária.

- Ouve o Telegram (espera longa): ao tocar em Aprovar/Cancelar, registra e troca os botões na hora.
- A cada minuto publica o que está APROVADO e cuja hora chegou (nunca sem aprovação; nunca republica).
- Todo dia às 21h07 (Brasília) gera o carrossel e manda a prévia ao dono (`python3 postar_carrossel.py`).
- Links de vídeo mandados ao bot entram numa fila: o servidor assiste (videos.py), guarda um relatório pequeno e apaga o vídeo.
  Às 4h10 apaga os relatórios com mais de 14 dias.
Segredos só por variável de ambiente (arquivo do systemd). Os logs NUNCA mostram segredos.
"""
import os
import subprocess
import sys
import time

import aprovar_e_publicar as ap
import pipeline as pl
import videos

HORA_GERAR, MINUTO_GERAR = 21, 7
SEGREDOS = ("TELEGRAM_BOT_TOKEN", "TELEGRAM_DONO_CHAT_ID", "INSTAGRAM_TOKEN", "INSTAGRAM_USER_ID", "SHOPEE_SECRET")


def limpar(texto: str) -> str:
    for nome in SEGREDOS:
        v = os.environ.get(nome)
        if v:
            texto = texto.replace(v, "***")
    return texto


def log(msg: str):
    print(f"[{pl.agora_brt():%d/%m %H:%M:%S}] {limpar(str(msg))}", flush=True)


def gerar_do_dia() -> None:
    """Atualiza o código (git pull só se for avanço simples) e gera o carrossel. Falhas só vão para o log."""
    subprocess.run(["git", "pull", "--ff-only", "-q"], capture_output=True, timeout=120)
    r = subprocess.run([sys.executable, "postar_carrossel.py"], capture_output=True, text=True, timeout=900)
    log(f"gerar carrossel (código {r.returncode}): {(r.stdout + r.stderr).strip()[-400:]}")


def deve_gerar(agora, ultimo_dia) -> bool:
    return (agora.hour, agora.minute) >= (HORA_GERAR, MINUTO_GERAR) and ultimo_dia != agora.date()


def main():
    log("servidor iniciado")
    proxima_publicacao, ultimo_gerar, ultima_limpeza = 0.0, None, None
    videos.iniciar()
    while True:
        try:
            ap.registrar_cliques(espera=25, ao_receber_mensagens=videos.enfileirar)
            if time.time() >= proxima_publicacao:
                ap.publicar_aprovados()
                proxima_publicacao = time.time() + 60
            agora = pl.agora_brt()
            if (agora.hour, agora.minute) >= (4, 10) and ultima_limpeza != agora.date():
                ultima_limpeza = agora.date()
                log(f"limpeza de vídeos antigos: {videos.limpar_antigos()} removido(s)")
            if deve_gerar(agora, ultimo_gerar):
                ultimo_gerar = agora.date()  # marca antes: se falhar, não tenta de novo em loop (o dono é avisado pelo log)
                gerar_do_dia()
        except Exception as e:  # nunca cai: espera um pouco e tenta de novo
            log(f"erro: {type(e).__name__}: {e}")
            time.sleep(15)


if __name__ == "__main__":
    main()
