"""Servidor 24h (roda no servidor do dono): botões do Telegram na hora, publicação no horário e geração diária.

- Ouve o Telegram (espera longa): ao tocar em Aprovar/Cancelar, registra e troca os botões na hora.
- A cada minuto publica o que está APROVADO e cuja hora chegou (nunca sem aprovação; nunca republica).
- Todo dia às 21h07 (Brasília) gera o carrossel e manda a prévia ao dono (`python3 postar_carrossel.py`).
- A cada minuto executa 1 pedido da FILA do repositório (gerar prévia de carrossel; lista fechada) e a cada 5 min atualiza o código da `main`, reiniciando
  sozinho se algum .py mudou (`automacao.py`): ninguém precisa rodar comando no servidor.
- Links de vídeo mandados ao bot entram numa fila: o servidor assiste (videos.py), guarda um relatório pequeno e apaga o vídeo.
  Às 4h10 apaga os relatórios com mais de 14 dias.
Segredos só por variável de ambiente (arquivo do systemd). Os logs NUNCA mostram segredos.
"""
import os
import subprocess
import sys
import time

import aprovar_e_publicar as ap
import responder_comentarios
import automacao
import monitor
import pipeline as pl
import telegram_bot as tg
import videos
from ofertas import vigia_amazon, vigia_ponte

HORA_GERAR, MINUTO_GERAR = 21, 7
SEGREDOS = ("TELEGRAM_BOT_TOKEN", "TELEGRAM_DONO_CHAT_ID", "INSTAGRAM_TOKEN", "INSTAGRAM_USER_ID", "SHOPEE_SECRET",
            "ML_COOKIE", "AMAZON_SITESTRIPE_COOKIE", "TG_API_HASH")


def limpar(texto: str) -> str:
    for nome in SEGREDOS:
        v = os.environ.get(nome)
        if v:
            texto = texto.replace(v, "***")
    return texto


def log(msg: str):
    print(f"[{pl.agora_brt():%d/%m %H:%M:%S}] {limpar(str(msg))}", flush=True)


# Dois carrosséis por dia (decisão do dono, 30/11 a 01/12): o das 18h (principal, com o tema do dia) e o das 10h do dia seguinte.
# Rodam um depois do outro: o segundo já enxerga o histórico do primeiro e não repete produto.
EXECUCOES = [("carrossel 18h", []), ("carrossel 10h", ["--turno", "10h", "--hora", "10"])]


def gerar_do_dia() -> None:
    """Atualiza o código (git pull só se for avanço simples) e gera os carrosséis do dia seguinte. Falhas só vão para o log."""
    subprocess.run(["git", "pull", "--ff-only", "-q"], capture_output=True, timeout=120)
    for nome, args in EXECUCOES:
        try:
            r = subprocess.run([sys.executable, "postar_carrossel.py", *args], capture_output=True, text=True, timeout=pl.LIMITE_GERACAO_S)
            log(f"gerar {nome} (código {r.returncode}): {(r.stdout + r.stderr).strip()[-400:]}")
        except Exception as e:   # uma falha não impede a outra
            log(f"gerar {nome}: erro {type(e).__name__}: {e}")


def deve_gerar(agora, ultimo_dia) -> bool:
    return (agora.hour, agora.minute) >= (HORA_GERAR, MINUTO_GERAR) and ultimo_dia != agora.date()


def main():
    log("servidor iniciado")
    proxima_publicacao, ultimo_gerar, ultima_limpeza, proxima_atualizacao = 0.0, None, None, time.time() + 300
    proxima_ponte = time.time() + 150   # registro de eventos da ponte do WhatsApp (só lê, não alerta)
    proxima_resposta = time.time() + 90   # resposta a quem comenta QUERO (desligada sem RESPOSTA_AUTOMATICA=1)
    proxima_vigia = time.time() + 120   # vigia do link curto da Amazon (serviço do PC do dono)
    videos.iniciar()
    monitor.iniciar(log)   # monitor de canais (thread); desligado até ter conta, login e canais
    while True:
        try:
            ap.registrar_cliques(espera=25, ao_receber_mensagens=videos.enfileirar)
            if time.time() >= proxima_publicacao:
                ap.publicar_aprovados()
                automacao.processar_fila(log, tg.avisar_dono)
                proxima_publicacao = time.time() + 60
            if time.time() >= proxima_atualizacao:
                proxima_atualizacao = time.time() + 300
                if automacao.atualizar_codigo(log, tg.avisar_dono):
                    log("reiniciando para usar o código novo")
                    automacao.reiniciar()
            if time.time() >= proxima_resposta:
                proxima_resposta = time.time() + 180
                try:
                    n = responder_comentarios.rodar(log=log)
                    if n:
                        log(f"comentários respondidos: {n}")
                except Exception as e:   # nunca derruba o servidor
                    log(f"resposta a comentários: erro {type(e).__name__}")
            if time.time() >= proxima_vigia:
                proxima_vigia = time.time() + vigia_amazon.INTERVALO
                try:
                    r = vigia_amazon.verificar(tg.avisar_dono)
                    if r:
                        log(f"vigia amazon: {r}")
                except Exception as e:   # o vigia nunca derruba o servidor
                    log(f"vigia amazon: erro {type(e).__name__}")
            if time.time() >= proxima_ponte:
                proxima_ponte = time.time() + vigia_ponte.INTERVALO
                try:
                    vigia_ponte.registrar()
                    vigia_ponte.avisar_se_precisa_qr(tg.avisar_dono)   # sessão do WhatsApp caiu: aviso único ao dono (21/12/2026)
                except Exception as e:   # nunca derruba o servidor
                    log(f"registro da ponte: erro {type(e).__name__}")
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
