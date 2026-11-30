import subprocess
import tempfile
from datetime import date
from pathlib import Path

import pytest

import videos

VTT = """WEBVTT

00:00:00.000 --> 00:00:02.000
Olá pessoal

00:00:02.000 --> 00:00:04.000
Olá pessoal
hoje eu vou mostrar

00:00:04.000 --> 00:00:06.000
<c>hoje eu vou mostrar</c>
um gancho forte
"""


def test_links_do_texto_sem_repetir_e_sem_pontuacao():
    t = ["olha isso https://youtu.be/abc123, e também (https://www.instagram.com/reel/XyZ/).", "https://youtu.be/abc123"]
    assert videos.extrair_links(t) == ["https://youtu.be/abc123", "https://www.instagram.com/reel/XyZ/"]
    assert videos.extrair_links(["sem link aqui"]) == []


def test_legenda_vtt_tira_etiquetas_e_repeticao():
    r = videos.ler_vtt(VTT)
    textos = [f for _, f in r]
    assert textos == ["Olá pessoal", "hoje eu vou mostrar", "um gancho forte"]
    assert "<c>" not in " ".join(textos)
    assert " ".join(textos).count("hoje eu vou mostrar") == 1  # legenda rolante não repete
    assert r[0][0] == 0.0 and r[-1][0] == 4.0


def test_quadros_espalhados_e_no_maximo_12():
    q = videos.instantes_quadros(600)
    assert len(q) == videos.MAX_QUADROS and q == sorted(q) and 0 < q[0] < q[-1] < 600
    assert len(videos.instantes_quadros(3)) == 1 and videos.instantes_quadros(0) == [0.0]


def test_limpeza_so_apaga_o_que_passou_de_14_dias():
    nomes = ["2026-11-01-abc", "2026-11-20-def", "2026-11-15-ghi", "2026-11-16-jkl", "estranho"]
    assert videos.pastas_vencidas(nomes, hoje=date(2026, 11, 30)) == ["2026-11-01-abc", "2026-11-15-ghi"]  # 14 dias exatos ainda fica


def test_relatorio_tem_titulo_link_fala_com_tempo_e_quadros(tmp_path):
    info = {"title": "Gancho em 3 segundos", "uploader": "Canal X", "duration": 125, "upload_date": "20261001"}
    q = [(5.0, tmp_path / "quadro_01_00m05s.jpg")]
    rel = videos.montar_relatorio(info, "https://youtu.be/x", [(3.0, "primeira frase")], "legenda pronta", q)
    assert rel.startswith("# Gancho em 3 segundos") and "https://youtu.be/x" in rel and "[00:03] primeira frase" in rel
    assert "quadro_01_00m05s.jpg" in rel and "02:05" in rel


def test_extrai_quadros_de_um_video_de_verdade(tmp_path):
    v = tmp_path / "t.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=10:duration=8",
                    "-pix_fmt", "yuv420p", str(v)], check=True)
    r = videos.extrair_quadros(v, 8, tmp_path / "q")
    assert len(r) == len(videos.instantes_quadros(8)) and all(p.exists() and p.stat().st_size > 0 for _, p in r)


def test_pasta_de_trabalho_some_mesmo_quando_da_erro(monkeypatch):
    antes = set(Path(tempfile.gettempdir()).glob("video-*"))
    monkeypatch.setattr(videos, "_yt", lambda args, timeout=0: subprocess.CompletedProcess(args, 1, "", "erro"))
    with pytest.raises(RuntimeError, match="não consegui abrir"):
        videos.processar("https://exemplo.com/video")
    assert set(Path(tempfile.gettempdir()).glob("video-*")) == antes


def test_mensagens_do_dono_viram_fila_e_aviso(monkeypatch):
    avisos = []
    monkeypatch.setattr(videos.tg, "avisar_dono", lambda t: avisos.append(t))
    while not videos.FILA.empty():
        videos.FILA.get_nowait()
    videos.enfileirar(["oi", "veja https://youtu.be/abc"])
    assert videos.FILA.get_nowait() == "https://youtu.be/abc" and len(avisos) == 1 and "fila" in avisos[0]
