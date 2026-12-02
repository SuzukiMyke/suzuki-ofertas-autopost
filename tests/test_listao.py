import shutil
import subprocess
import wave
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

from reels import legenda, roteiro, voz
from reels.listao import montar_listao
from reels.reel import duracao

pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="sem ffmpeg")


def _foto():
    f = Image.new("RGB", (900, 900), (236, 239, 240))
    ImageDraw.Draw(f).rectangle([300, 100, 600, 800], fill=(240, 90, 150))
    return f


def _ofertas():
    return [{"id": "a", "titulo": "Mini Liquidificador Portátil", "loja": "Shopee", "preco": 49.9, "desconto_pct": 40, "uso": "para bater vitaminas e sucos"},
            {"id": "b", "titulo": "Escova Secadora", "loja": "Polishop BR", "marca": "Polishop", "preco": 59.5, "desconto_pct": 5},
            {"id": "c", "titulo": "Fruteira com Tampa", "loja": "Shopee", "preco": 29.0, "desconto_pct": 30}]


def _voz_falsa(texto: str, destino: Path) -> float:
    d = 0.3 * len(texto.split())
    with wave.open(str(destino), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050)
        w.writeframes(b"\x00\x00" * int(22050 * d))
    return d


def _sem_voz(texto, destino):
    raise voz.VozIndisponivel("sem voz")


def test_gancho_so_diz_numeros_verdadeiros():
    ofs = _ofertas()
    assert roteiro.gancho(ofs) == "3 achados por menos de R$ 60"
    assert roteiro.teto_redondo([60.0]) == 70 and roteiro.teto_redondo([9.9]) == 10      # sempre acima do maior preço
    seg = roteiro.montar(ofs, "OFERTA")
    assert [t for t, _ in seg] == ["gancho", "produto", "produto", "produto", "final"]
    assert seg[1][1].endswith("para bater vitaminas e sucos.") and "5 por cento" not in seg[2][1]   # desconto pequeno não é falado
    assert "30 por cento" in seg[3][1] and seg[4][1].startswith("Comente OFERTA")


def test_legenda_palavra_por_palavra(tmp_path):
    arq = legenda.gerar_ass([(1.0, 3.0, "Mini liquidificador portátil para sucos")], tmp_path / "l.ass")
    t = arq.read_text(encoding="utf-8")
    assert t.count("Dialogue:") == 5 and "PlayResY: 1920" in t and "&H18C6FE&" in t     # uma linha por palavra, a dita em amarelo
    assert legenda._limpo("a{b}\\c") == "a b  c".replace("  ", " ") or "{" not in legenda._limpo("a{b}\\c")


def test_listao_com_voz_sai_vertical_com_audio_e_duracao_coerente(tmp_path):
    out, com_voz = montar_listao(_ofertas(), [_foto()] * 3, "OFERTA", tmp_path / "l.mp4", sintetizar=_voz_falsa)
    assert com_voz and out.exists()
    info = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height", "-of", "csv=p=0", str(out)],
                          capture_output=True, text=True).stdout
    assert "h264,1080,1920" in info and "aac" in info and 8 < duracao(out) < 30


def test_listao_sem_voz_instalada_ainda_sai_com_legenda(tmp_path):
    out, com_voz = montar_listao(_ofertas(), [_foto()] * 3, "LINK", tmp_path / "s.mp4", sintetizar=_sem_voz)
    assert not com_voz and out.exists() and duracao(out) > 8


def test_listao_aceita_clipe_de_video_do_produto(tmp_path):
    clipe = tmp_path / "clipe.mp4"      # clipe de teste (qualquer vídeo, qualquer tamanho): fica no lugar da foto
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=duration=2:size=640x360:rate=30", "-pix_fmt", "yuv420p", str(clipe)], check=True)
    out, _ = montar_listao(_ofertas(), [_foto()] * 3, "OFERTA", tmp_path / "c.mp4", clipes={"b": clipe}, sintetizar=_voz_falsa)
    assert out.exists() and duracao(out) > 8
