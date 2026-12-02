"""Voz da narração, grátis e local: Piper (https://github.com/rhasspy/piper). Sem chave, sem custo.
Configuração (no servidor, ~/.suzuki.env, nada secreto): PIPER_MODELO=/caminho/pt_BR-faber-medium.onnx
Se a voz não estiver instalada, levanta VozIndisponivel e o Reel sai só com legenda (sem voz).
ATENÇÃO: conferir a licença da voz escolhida antes de usar em conteúdo com comissão (uso comercial)."""
import os
import subprocess
import sys
import wave
from pathlib import Path


class VozIndisponivel(RuntimeError):
    pass


def modelo() -> Path | None:
    m = os.environ.get("PIPER_MODELO", "")
    return Path(m) if m and Path(m).exists() else None


def duracao_wav(arq: Path) -> float:
    with wave.open(str(arq), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def sintetizar(texto: str, destino: Path) -> float:
    """Gera um .wav com a fala e devolve a duração em segundos."""
    m = modelo()
    if not m:
        raise VozIndisponivel("voz Piper não instalada (PIPER_MODELO)")
    try:
        r = subprocess.run([sys.executable, "-m", "piper", "--model", str(m), "--output_file", str(destino)],
                           input=texto, text=True, capture_output=True, timeout=180)
    except (OSError, subprocess.SubprocessError) as e:
        raise VozIndisponivel(f"Piper falhou: {type(e).__name__}") from None
    if r.returncode != 0 or not Path(destino).exists():
        raise VozIndisponivel("Piper não gerou o áudio: " + (r.stderr or "")[-200:])
    return duracao_wav(Path(destino))
