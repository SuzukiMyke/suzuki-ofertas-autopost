from datetime import date

from ofertas import awin

# Formato real conferido no servidor (colunas do catálogo da Polishop, 30/11/2026)
LINHA = {"merchant_product_id": "A1", "product_name": "Tênis Teste", "aw_deep_link": "https://www.awin1.com/pclick.php?p=1&a=2&m=3",
         "merchant_image_url": "https://img/x.jpg", "aw_image_url": "https://img/x_200.jpg", "search_price": "199.90",
         "product_price_old": "R$ 399,90", "stock_status": "in stock", "merchant_deep_link": "https://loja/x"}


def test_normaliza_com_desconto_e_preco_antigo_em_real():
    o = awin.normalizar(LINHA, "adidas BR")
    assert o["id"] == "awin:adidas BR:A1" and o["preco"] == 199.9 and o["preco_original"] == 399.9
    assert o["desconto_pct"] == 50.0 and o["link_afiliado"].startswith("https://www.awin1.com")
    assert o["foto"] == "https://img/x.jpg"          # a foto grande da loja, não a reduzida da Awin


def test_numeros_em_formatos_diferentes():
    assert awin._num("69.90") == 69.9 and awin._num("R$ 69,90") == 69.9
    assert awin._num("R$ 1.299,90") == 1299.9 and awin._num("1299.90") == 1299.9
    assert awin._num("") == 0 and awin._num("abc") == 0


def test_ignora_sem_estoque_foto_ou_link():
    assert awin.normalizar({**LINHA, "stock_status": "out of stock"}, "x") is None
    assert awin.normalizar({**LINHA, "stock_status": "out_of_stock"}, "x") is None
    assert awin.normalizar({**LINHA, "merchant_image_url": "", "aw_image_url": ""}, "x") is None
    assert awin.normalizar({**LINHA, "aw_deep_link": ""}, "x") is None
    assert awin.normalizar({**LINHA, "search_price": "0"}, "x") is None


def test_sem_desconto_quando_preco_antigo_igual():
    o = awin.normalizar({**LINHA, "search_price": "69.90", "product_price_old": "R$ 69,90"}, "x")
    assert o["desconto_pct"] == 0 and o["preco_original"] is None


def test_escolhe_so_oferta_mistura_lojas_e_respeita_historico():
    def of(i, loja, desc, titulo):
        return {"id": f"awin:{loja}:{i}", "titulo": titulo, "loja": loja, "desconto_pct": desc, "comissao_pct": 0, "preco": 10}
    todas = [of(1, "A", 60, "Tenis corrida azul"), of(2, "A", 50, "Camisa polo verde"), of(3, "A", 40, "Mochila grande preta"),
             of(4, "A", 30, "Bone aba reta"), of(5, "B", 20, "Fone sem fio"), of(6, "B", 5, "Cabo usb"),
             of(7, "B", 70, "Relogio digital")]
    r = awin.escolher_ofertas(todas, {"awin:B:7": "2026-11-29"}, por_loja=3, hoje=date(2026, 11, 30))
    ids = [o["id"] for o in r]
    assert "awin:B:6" not in ids and "awin:B:7" not in ids and "awin:A:4" not in ids
    assert ids[0] == "awin:A:1" and "awin:B:5" in ids


LISTA = ("Advertiser ID,Advertiser Name,Primary Region,Membership Status,Datafeed Format,Feed ID,Feed Name,Language,Vertical,"
         "Last Imported,Last Checked,No of products,URL\n"
         "1,Kabum BR,BR,active,CSV,10,Kabum,pt,x,2026-11-30,2026-11-30,100,https://ui.awin.com/dl/SEGREDO/10\n"
         "2,Fut Fanatics BR,BR,active,CSV,20,Fut,pt,x,2026-05-15,2026-11-30,500,https://ui.awin.com/dl/SEGREDO/20\n"
         "3,Outra Loja,BR,active,CSV,30,Outra,pt,x,2026-11-30,2026-11-30,5,https://ui.awin.com/dl/SEGREDO/30\n"
         "4,LG BR,BU,active,CSV,40,LG,pt,x,2026-11-29,2026-11-30,9,https://ui.awin.com/dl/SEGREDO/40\n"
         "5,Mizuno BR,BR,inactive,CSV,50,Miz,pt,x,2026-11-30,2026-11-30,9,https://ui.awin.com/dl/SEGREDO/50\n")


def test_lista_de_feeds_filtra_loja_catalogo_velho_e_inativo(monkeypatch):
    monkeypatch.setenv("AWIN_FEED_LIST_URL", "https://ui.awin.com/x/SEGREDO/1/feedList")
    monkeypatch.setattr(awin, "_get", lambda url: LISTA)
    feeds = awin.listar_feeds(["Kabum BR", "Fut Fanatics BR", "LG BR", "Mizuno BR"], hoje=date(2026, 11, 30))
    assert [f["fid"] for f in feeds] == ["10", "40"]    # Fut parada e Mizuno inativa ficam de fora
    assert feeds[0]["url"].endswith("/10")


def test_buscar_junta_catalogos_sem_repetir(monkeypatch):
    monkeypatch.setenv("AWIN_FEED_LIST_URL", "u")
    monkeypatch.setattr(awin, "listar_feeds", lambda lojas=None: [{"loja": "LG BR", "url": "a"}, {"loja": "LG BR", "url": "b"}])
    monkeypatch.setattr(awin, "baixar_feed", lambda url: [LINHA])
    assert len(awin.buscar_ofertas()) == 1


def test_erro_de_rede_nao_vaza_a_chave(monkeypatch):
    import requests
    def falha(*a, **k): raise requests.ConnectionError("https://x/SEGREDO123/")
    monkeypatch.setattr(requests, "get", falha)
    try:
        awin._get("https://x/SEGREDO123/")
    except RuntimeError as e:
        assert "SEGREDO123" not in str(e)
