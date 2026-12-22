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


def test_prefere_embaixo_a_direita_e_so_muda_para_nao_tapar_o_produto(tmp_path):
    from PIL import ImageDraw

    def onde(produto):
        base = Image.new("RGB", (1000, 1000), "white")
        d = ImageDraw.Draw(base)
        if produto:
            for x in range(produto[0], produto[2], 8):
                d.line((x, produto[1], x, produto[3]), fill="black", width=3)
        x, y = marca._canto(base, 250, 85, 20, 100)
        return ("baixo" if y > 500 else "cima", "direita" if x > 500 else "esquerda")

    assert onde(None) == ("baixo", "direita")
    assert onde((200, 200, 600, 900)) == ("baixo", "direita")       # produto longe do canto: não muda
    assert onde((550, 700, 990, 950)) == ("baixo", "esquerda")      # taparia o produto: vai para o lado livre
    assert onde((0, 700, 1000, 950)) == ("cima", "direita")
