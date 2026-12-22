from pathlib import Path

from artes import render
from artes.legenda import legenda_carrossel, legenda_oferta
from artes.render import AVISO, H, W, arte_capa, arte_final, arte_oferta, reais
from PIL import Image

OFERTA = {"titulo": "Fone Bluetooth - Sem Fio", "preco": 42.89, "preco_original": 194.95,
          "desconto_pct": 78.0, "link_afiliado": "https://s.shopee.com.br/abc"}
TAGS = ["#achadinhos", "#ofertas", "#promoção"]

# A fonte do servidor é do Linux; no Windows o teste usa a Arial Bold, que tem as mesmas medidas.
if not Path(render.TEXTO).exists():
    render.TEXTO = "C:/Windows/Fonts/arialbd.ttf"


def test_formato_preco():
    assert reais(42.89) == "R$ 42,89" and reais(1234.5) == "R$ 1.234,50"


def test_imagens_1080x1350():
    foto = Image.new("RGBA", (500, 300), (120, 120, 120, 255))  # recorte não quadrado: não pode quebrar nem deformar
    for img in (arte_oferta(OFERTA, foto), arte_oferta(OFERTA, foto, ("ACHADINHO", "#3")), arte_capa(["A", "B", "C"], "x", [foto] * 3), arte_final()):
        assert img.size == (W, H)


def test_legenda_tem_preco_link_e_aviso():
    t = legenda_oferta(OFERTA, "Gancho", TAGS)
    assert t.splitlines()[0] == "Gancho"
    assert "R$ 42,89" in t and "R$ 194,95" in t
    assert "#publi" not in t and "link de afiliado" not in t and AVISO in t
    assert "Comente QUERO" in t and OFERTA["link_afiliado"] not in t  # o link vai na DM, não na legenda


def test_legenda_carrossel():
    t = legenda_carrossel([OFERTA], "Gancho", TAGS)
    assert OFERTA["link_afiliado"] in t


def test_nome_curto_nunca_corta_com_reticencias():
    from artes.estilos import nome_exibicao
    o = {"id": "shopee:0", "titulo": "Fone de Ouvido Sem Fio Com Cancelamento De Ruído Bluetooth Pop-Up"}
    nome = nome_exibicao(o)
    assert "…" not in nome and "..." not in nome and len(nome) <= 30
    assert nome.split()[-1].lower() not in ("de", "com", "para", "e", "sem")
    assert o["titulo"].startswith(nome)  # só palavras inteiras do título original
    assert nome_exibicao({**o, "nome": "Fone Bluetooth"}) == "Fone Bluetooth"


def test_tres_estilos_1080x1350():
    from artes.estilos import arte_a, arte_b, arte_c
    o = {**OFERTA, "id": "shopee:0", "preco": 1234.56, "preco_original": 2999.99}
    foto = Image.new("RGBA", (400, 500), (120, 120, 120, 255))
    for fn in (arte_a, arte_b, arte_c):
        assert fn(o, foto).size == (W, H)


def test_arte_estudio_tem_formato_do_feed_e_nao_quebra_com_nome_longo():
    from PIL import Image
    from artes.estudio import arte_estudio
    o = {"titulo": "Camiseta Estampada Summer Romance Mulher adidas muito longa mesmo", "marca": "adidas", "loja": "adidas BR",
         "preco": 49.99, "desconto_pct": 67}
    im = arte_estudio(o, Image.new("RGB", (600, 900), "white"), "1 / 4")
    assert im.size == (1080, 1350)
