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
