"""Voz da narração, grátis e local: Piper (https://github.com/rhasspy/piper). Sem chave, sem custo.
Configuração (no servidor, ~/.suzuki.env, nada secreto): PIPER_MODELO=/caminho/pt_BR-faber-medium.onnx
Se a voz não estiver instalada, levanta VozIndisponivel e o Reel sai só com legenda (sem voz).
ATENÇÃO: conferir a licença da voz escolhida antes de usar em conteúdo com comissão (uso comercial)."""
import os
import subprocess
import sys
import wave
from pathlib import Path

# Ritmo rápido e animado (voz da marca, decisão do dono em 02/12/2026; 06/12: "está muito pausada", subiu de 1.15 para 1.25 e as pausas entre frases ficaram curtas).
# 1.0 = velocidade normal do Piper. VOZ_VELOCIDADE ajusta (1.0 a 1.35).
VELOCIDADE_PADRAO = 1.25


class VozIndisponivel(RuntimeError):
    pass


def modelo() -> Path | None:
    m = os.environ.get("PIPER_MODELO", "")
    return Path(m) if m and Path(m).exists() else None


def duracao_wav(arq: Path) -> float:
    with wave.open(str(arq), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def velocidade() -> float:
    try:
        v = float(os.environ.get("VOZ_VELOCIDADE", VELOCIDADE_PADRAO))
    except ValueError:
        v = VELOCIDADE_PADRAO
    return min(max(v, 1.0), 1.35)      # acima de ~1,35 a fala perde clareza


def acelerar(wav: Path, fator: float) -> None:
    """Acelera o áudio mantendo o tom da voz (FFmpeg atempo). Se não conseguir, deixa o áudio como está."""
    if fator <= 1.001:
        return
    tmp = Path(wav).with_suffix(".rapido.wav")
    try:
        r = subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(wav), "-filter:a", f"atempo={fator:.3f}", str(tmp)],
                           capture_output=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        return
    if r.returncode == 0 and tmp.exists():
        tmp.replace(wav)


def _piper(texto: str, destino: Path) -> None:
    m = modelo()
    if not m:
        raise VozIndisponivel("voz Piper não instalada (PIPER_MODELO)")
    try:
        r = subprocess.run([sys.executable, "-m", "piper", "--model", str(m), "--output_file", str(destino),
                            "--length-scale", "0.92", "--sentence-silence", "0.08",
                            "--noise-scale", "0.75", "--noise-w-scale", "0.9"],     # mais variação de entonação (menos "lendo roteiro")
                           input=texto, text=True, capture_output=True, timeout=180)
    except (OSError, subprocess.SubprocessError) as e:
        raise VozIndisponivel(f"Piper falhou: {type(e).__name__}") from None
    if r.returncode != 0 or not Path(destino).exists():
        raise VozIndisponivel("Piper não gerou o áudio: " + (r.stderr or "")[-200:])


def sintetizar(texto: str, destino: Path) -> float:
    """Gera um .wav com a fala, no ritmo rápido da marca, e devolve a duração em segundos."""
    _piper(texto, Path(destino))
    acelerar(Path(destino), velocidade())
    return duracao_wav(Path(destino))
