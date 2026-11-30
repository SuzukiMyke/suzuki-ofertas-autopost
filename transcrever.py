"""Transcreve um áudio (wav 16 kHz) com faster-whisper, no processador, e imprime JSON [[segundo, frase], ...].
Roda em processo separado (a memória do modelo é devolvida ao terminar). Uso: python transcrever.py audio.wav"""
import json
import sys

MODELO = "small"  # entende bem português e cabe nos 7,6 GB do servidor; troque por "base" se ficar lento


def main(caminho: str) -> None:
    from faster_whisper import WhisperModel  # só aqui: o resto do projeto não precisa dele
    modelo = WhisperModel(MODELO, device="cpu", compute_type="int8")
    segmentos, _ = modelo.transcribe(caminho, vad_filter=True, beam_size=1)
    print(json.dumps([[round(s.start, 1), s.text.strip()] for s in segmentos if s.text.strip()], ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1])
