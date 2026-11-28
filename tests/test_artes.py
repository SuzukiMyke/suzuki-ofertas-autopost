from artes.legenda import legenda_carrossel, legenda_oferta
from artes.render import AVISO, H, W, arte_capa, arte_final, arte_oferta, reais
from PIL import Image

OFERTA = {"titulo": "Fone Bluetooth - Sem Fio", "preco": 42.89, "preco_original": 194.95,
          "desconto_pct": 78.0, "link_afiliado": "https://s.shopee.com.br/abc"}
TAGS = ["#achadinhos", "#ofertas", "#promoção"]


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
    assert OFERTA["link_afiliado"] in t and "#publi | link de afiliado" in t and AVISO in t


def test_legenda_carrossel():
    t = legenda_carrossel([OFERTA], "Gancho", TAGS)
    assert OFERTA["link_afiliado"] in t and "#publi" in t


def test_pagina_tem_todos_os_links_precos_e_aviso():
    from gerar_pagina import pagina
    o2 = {**OFERTA, "id": "shopee:2", "link_afiliado": "https://s.shopee.com.br/xyz"}
    h = pagina([{**OFERTA, "id": "shopee:1"}, o2], "28/11/2026")
    assert OFERTA["link_afiliado"] in h and o2["link_afiliado"] in h
    assert "R$ 42,89" in h and "R$ 194,95" in h and AVISO in h and "#publi" in h
