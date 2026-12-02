"""Legenda palavra por palavra (estilo dos Reels de achadinhos) em formato ASS, queimada no vídeo pelo FFmpeg.
Cada trecho falado vira grupos de até 3 palavras; a palavra dita no momento fica em amarelo."""
import re
from pathlib import Path

AMARELO_ASS = "&H18C6FE&"   # (254, 198, 24) em BGR
CABECALHO = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Inter,78,&H00FFFFFF,&H00FFFFFF,&H006B2D01,&H00000000,1,0,0,0,100,100,0,0,1,7,0,2,60,60,430,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def _tempo(s: float) -> str:
    cs = round(s * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def _limpo(p: str) -> str:
    return re.sub(r"[{}\\\n]", " ", p).strip()


def palavras_com_tempo(texto: str, inicio: float, fim: float) -> list[tuple[str, float, float]]:
    """Distribui o tempo entre as palavras na proporção do tamanho de cada uma."""
    pal = [_limpo(p) for p in texto.split() if _limpo(p)]
    if not pal or fim <= inicio:
        return []
    pesos = [len(p) + 2 for p in pal]
    total, t, saida = sum(pesos), inicio, []
    for p, w in zip(pal, pesos):
        d = (fim - inicio) * w / total
        saida.append((p, t, t + d))
        t += d
    return saida


def gerar_ass(segmentos: list[tuple[float, float, str]], destino: Path, por_grupo: int = 3) -> Path:
    """segmentos: [(início, fim, texto falado)] em segundos no tempo final do vídeo."""
    linhas = [CABECALHO.rstrip("\n")]
    for ini, fim, texto in segmentos:
        pal = palavras_com_tempo(texto, ini, fim)
        for g in range(0, len(pal), por_grupo):
            grupo = pal[g:g + por_grupo]
            for k, (_, t0, t1) in enumerate(grupo):
                partes = [(f"{{\\c{AMARELO_ASS}}}{p}{{\\c&HFFFFFF&}}" if j == k else p) for j, (p, _, _) in enumerate(grupo)]
                linhas.append(f"Dialogue: 0,{_tempo(t0)},{_tempo(t1)},Default,,0,0,0,,{' '.join(partes)}")
    Path(destino).write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return Path(destino)
