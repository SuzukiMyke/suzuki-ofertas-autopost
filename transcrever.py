"""Transcreve um áudio (wav 16 kHz) com faster-whisper, no processador, e imprime JSON [[segundo, frase], ...].
Roda em processo separado (a memória do modelo é devolvida ao terminar). Uso: python transcrever.py audio.wav"""
import json
import sys

MODELO = "small"  # entende bem português e cabe nos 7,6 GB do servidor; troque por "base" se ficar lento


def ler_audio(caminho: str):
    """Áudio como números (mono, 16 kHz) decodificado pelo ffmpeg: assim o faster-whisper não usa o `av`,
    cujas versões novas quebram a leitura de arquivo."""
    import subprocess
    import numpy as np
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", caminho, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                       capture_output=True)
    if r.returncode != 0:
        raise RuntimeError("ffmpeg não conseguiu ler o áudio")
    return np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768.0


def main(caminho: str) -> None:
    from faster_whisper import WhisperModel  # só aqui: o resto do projeto não precisa dele
    modelo = WhisperModel(MODELO, device="cpu", compute_type="int8")
    segmentos, _ = modelo.transcribe(ler_audio(caminho), vad_filter=True, beam_size=1)
    print(json.dumps([[round(s.start, 1), s.text.strip()] for s in segmentos if s.text.strip()], ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1])
