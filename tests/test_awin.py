from datetime import date

from ofertas import awin

LINHA = {"merchant_product_id": "A1", "product_name": "Tênis Teste", "aw_deep_link": "https://www.awin1.com/pclick.php?x=1",
         "merchant_image_url": "https://img/x.jpg", "search_price": "199.90", "rrp_price": "399.90", "in_stock": "1"}


def test_normaliza_com_desconto():
    o = awin.normalizar(LINHA, "adidas BR")
    assert o["id"] == "awin:adidas BR:A1" and o["preco"] == 199.9 and o["preco_original"] == 399.9
    assert o["desconto_pct"] == 50.0 and o["link_afiliado"].startswith("https://www.awin1.com")


def test_ignora_sem_estoque_foto_ou_link():
    assert awin.normalizar({**LINHA, "in_stock": "0"}, "x") is None
    assert awin.normalizar({**LINHA, "merchant_image_url": ""}, "x") is None
    assert awin.normalizar({**LINHA, "aw_deep_link": ""}, "x") is None
    assert awin.normalizar({**LINHA, "search_price": "0"}, "x") is None


def test_virgula_decimal_e_sem_preco_antigo():
    o = awin.normalizar({**LINHA, "search_price": "99,90", "rrp_price": ""}, "x")
    assert o["preco"] == 99.9 and o["desconto_pct"] == 0 and o["preco_original"] is None


def test_escolhe_so_oferta_mistura_lojas_e_respeita_historico():
    def of(i, loja, desc, titulo):
        return {"id": f"awin:{loja}:{i}", "titulo": titulo, "loja": loja, "desconto_pct": desc, "comissao_pct": 0, "preco": 10}
    todas = [of(1, "A", 60, "Tenis corrida azul"), of(2, "A", 50, "Camisa polo verde"), of(3, "A", 40, "Mochila grande preta"),
             of(4, "A", 30, "Bone aba reta"), of(5, "B", 20, "Fone sem fio"), of(6, "B", 5, "Cabo usb"),
             of(7, "B", 70, "Relogio digital")]
    r = awin.escolher_ofertas(todas, {"awin:B:7": "2026-11-29"}, por_loja=3, hoje=date(2026, 11, 30))
    ids = [o["id"] for o in r]
    assert "awin:B:6" not in ids   # desconto baixo
    assert "awin:B:7" not in ids   # repetido há pouco
    assert "awin:A:4" not in ids   # 4º da loja A
    assert ids[0] == "awin:A:1" and "awin:B:5" in ids


def test_lista_de_feeds_filtra_loja_e_catalogo_velho(monkeypatch):
    monkeypatch.setenv("AWIN_FEED_KEY", "segredo")
    lista = ("Advertiser ID,Advertiser Name,Feed ID,Membership Status,No of products,Last Imported\n"
             "1,Kabum BR,10,active,100,2026-11-29 04:00:00\n"
             "2,Fut Fanatics BR,20,active,500,2026-05-15 04:00:00\n"
             "3,Outra Loja,30,active,5,2026-11-29 04:00:00\n").encode()
    monkeypatch.setattr(awin, "_get", lambda url: lista)
    feeds = awin.listar_feeds(["Kabum BR", "Fut Fanatics BR"], hoje=date(2026, 11, 30))
    assert [f["fid"] for f in feeds] == ["10"]


def test_erro_de_rede_nao_vaza_a_chave(monkeypatch):
    import requests
    monkeypatch.setenv("AWIN_FEED_KEY", "SEGREDO123")
    def falha(*a, **k): raise requests.ConnectionError("https://x/apikey/SEGREDO123/")
    monkeypatch.setattr(requests, "get", falha)
    try:
        awin._get("https://x/apikey/SEGREDO123/")
    except RuntimeError as e:
        assert "SEGREDO123" not in str(e)
