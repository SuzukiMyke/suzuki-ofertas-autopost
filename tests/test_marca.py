"""Marca d'água do Instagram nas fotos do canal."""
from PIL import Image

from ofertas import marca


def test_marca_entra_no_canto_de_baixo_sem_encostar_na_borda(tmp_path):
    foto = tmp_path / "p.jpg"
    Image.new("RGB", (650, 800), "white").save(foto)
    saida = marca.aplicar(str(foto))
    assert saida != str(foto)
    im = Image.open(saida).convert("L")
    assert max(im.size) == marca.LADO_MINIMO
    mancha = im.point(lambda v: 255 if v < 200 else 0).getbbox()
    w, h = im.size
    assert mancha[1] > h * 0.7 and mancha[3] < h * 0.93 and (mancha[2] - mancha[0]) < w * 0.27
    marca.apagar(saida)


def test_sem_foto_ou_foto_ruim_segue_sem_marca(tmp_path):
    ruim = tmp_path / "x.jpg"
    ruim.write_bytes(b"nao e imagem")
    assert marca.aplicar(str(ruim)) == str(ruim)
    assert marca.aplicar(None) is None
