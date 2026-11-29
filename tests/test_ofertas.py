from datetime import date

from ofertas.ranking import filtrar_e_ranquear
from ofertas.shopee import assinar, normalizar

NODE = {"itemId": 1, "productName": "Fone", "imageUrl": "http://x/a.jpg", "shopName": "L",
        "price": "80.00", "priceDiscountRate": 20, "commissionRate": "0.10", "sales": 1000,
        "ratingStar": "4.8", "productLink": "http://p", "offerLink": "http://o"}


def test_assinatura():
    # SHA256("app" + "100" + "{}" + "seg")
    import hashlib
    assert assinar("app", "seg", "{}", 100) == hashlib.sha256(b"app100{}seg").hexdigest()


def test_preco_e_desconto():
    o = normalizar(NODE)
    assert o["preco"] == 80.0 and o["preco_original"] == 100.0 and o["comissao_pct"] == 10.0


def test_historico_14_dias():
    o = normalizar(NODE)
    hoje = date(2026, 12, 1)
    assert filtrar_e_ranquear([o], {o["id"]: "2026-11-25"}, hoje) == []
    assert len(filtrar_e_ranquear([o], {o["id"]: "2026-11-10"}, hoje)) == 1


def _oferta(i, titulo, preco=50.0, comissao="0.10"):
    return normalizar({**NODE, "itemId": i, "productName": titulo, "price": str(preco),
                       "commissionRate": comissao})


def test_agrupa_anuncios_repetidos():
    a = _oferta(1, "40 Peças / 46 Peças Jogo De Chave Catraca Caixa De Ferramentas", 29.90, "0.19")
    b = _oferta(2, "Jogo De Chave Catraca 40 Peças Caixa De Ferramentas Completa", 28.99, "0.19")
    c = _oferta(3, "Fone de Ouvido Bluetooth Sem Fio", 42.89)
    r = filtrar_e_ranquear([a, b, c], {}, date(2026, 12, 1))
    assert len(r) == 2
    assert [o["preco"] for o in r if "Catraca" in o["titulo"]] == [28.99]  # empate de comissão: mais barato


def test_agrupamento_prefere_maior_comissao():
    a = _oferta(1, "Garrafa Térmica Inox 1 Litro Com Capa", 30.0, "0.10")
    b = _oferta(2, "Garrafa Térmica Inox 1 Litro Com Capa Silicone", 35.0, "0.25")
    r = filtrar_e_ranquear([a, b], {}, date(2026, 12, 1))
    assert [o["id"] for o in r] == ["shopee:2"]


def test_bloqueia_suplementos_e_saude():
    ok = _oferta(1, "Fone de Ouvido Bluetooth")
    for t in ("Creatina Monohidratada Pura 300g", "Whey Protein Concentrado 900g",
              "Colágeno Hidrolisado Vitamina C", "Termogênico Pré-Treino Cafeína"):
        assert filtrar_e_ranquear([_oferta(2, t)], {}, date(2026, 12, 1)) == []
    assert len(filtrar_e_ranquear([ok], {}, date(2026, 12, 1))) == 1


def test_recusa_marca_de_terceiros_e_imitacao():
    from ofertas.ranking import motivo_marca
    assert motivo_marca(_oferta(1, "Capa Case para iPhone 15 Pro")) is not None
    assert motivo_marca(_oferta(1, "Fone Bluetooth Sem Fio Pop-Up Cancelamento de Ruído")) is not None
    assert motivo_marca(_oferta(1, "Fone Tipo AirPods Pro")) is not None
    assert motivo_marca(_oferta(1, "Cabo USB Tipo C 2m Reforçado")) is None
    assert motivo_marca(_oferta(1, "Pilha AAA Recarregável 4 unidades")) is None
    assert motivo_marca(_oferta(1, "Omeleteira Elétrica Agratto Mr Cheff Inox")) is None


def test_ranking_recusa_marca_e_reprovadas():
    marca = _oferta(1, "Fone Bluetooth Pop-Up Premium")
    manual = _oferta(2, "Fone de Ouvido Sem Fio Com Cancelamento")
    ok = _oferta(3, "Garrafa Térmica Inox 1 Litro")
    r = filtrar_e_ranquear([marca, manual, ok], {}, date(2026, 12, 1),
                           reprovadas={manual["id"]: "foto mostra iPhone"})
    assert [o["id"] for o in r] == [ok["id"]]


def test_recusa_foto_pequena():
    from ofertas.ranking import filtrar_fotos
    grande, pequena = _oferta(1, "A"), _oferta(2, "B")
    grande["foto"], pequena["foto"] = "g", "p"
    assert filtrar_fotos([grande, pequena], {"g": 1000, "p": 586}.get) == [grande]
