import shutil
import subprocess

import pytest
from PIL import Image, ImageDraw

from reels.reel import duracao, montar_reel, quadro_final, quadro_gancho

pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="sem ffmpeg")


def _foto(cor=(240, 90, 150)):
    f = Image.new("RGB", (900, 900), (236, 239, 240))
    ImageDraw.Draw(f).rectangle([300, 100, 600, 800], fill=cor)
    return f


def _oferta(i):
    return {"id": str(i), "titulo": f"Produto de teste {i}", "marca": "adidas", "loja": "adidas BR", "preco": 49.9 + i, "desconto_pct": 50}


def test_quadros_de_texto_tem_formato_vertical():
    assert quadro_gancho("Qual desses 4 achados você levaria?").size == (1080, 1920)
    assert quadro_final("OFERTA").size == (1080, 1920)


def test_reel_sai_em_mp4_vertical_com_duracao_certa(tmp_path):
    out = montar_reel([_oferta(i) for i in (1, 2, 3)], [_foto()] * 3, "Qual desses 3 você levaria?", "LINK", tmp_path / "r.mp4")
    assert out.exists() and out.stat().st_size > 50_000
    info = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height", "-of", "csv=p=0", str(out)],
                          capture_output=True, text=True).stdout
    assert "h264,1080,1920" in info and "aac" in info        # vídeo vertical H.264 + trilha de áudio (silenciosa)
    esperado = 2.2 + 3 * 2.8 + 2.6 - 0.4 * 4 + 0.4          # gancho + 3 produtos + final - transições + cauda
    assert abs(duracao(out) - esperado) < 1.0 and 8 < duracao(out) < 20
