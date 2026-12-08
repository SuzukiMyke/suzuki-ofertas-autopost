import pytest

from ofertas import aliexpress


def test_assinatura_sha256_ordena_os_parametros():
    a = aliexpress._assinar({"b": "2", "a": "1"}, "segredo")
    assert a == aliexpress._assinar({"a": "1", "b": "2"}, "segredo") and a == a.upper() and len(a) == 64


@pytest.mark.parametrize("url, esperado", [
    ("https://pt.aliexpress.com/item/1005006123456789.html?spm=a2g0o", "1005006123456789"),
    ("https://www.aliexpress.com/item/1005006123456789.html", "1005006123456789"),
    ("https://a.aliexpress.com/_mK1x2y3", None),
    ("https://www.aliexpress.com/p/coin-index?productIds=1005006123456789", "1005006123456789"),
])
def test_id_do_produto(url, esperado):
    assert aliexpress.id_do_produto(url) == esperado


def test_converter_traz_o_nosso_link_titulo_e_foto_e_confia_no_preco_do_post(monkeypatch):
    for k in ("ALIEXPRESS_APP_KEY", "ALIEXPRESS_APP_SECRET", "ALIEXPRESS_TRACKING_ID"):
        monkeypatch.setenv(k, "x")
    import ofertas.links as links
    monkeypatch.setattr(links, "cadeia", lambda u: [u, "https://pt.aliexpress.com/item/1005006123456789.html?x=1"])
    chamadas = []

    def falso(metodo, extra):
        chamadas.append(metodo)
        if metodo.endswith("link.generate"):
            assert extra["source_values"] == "https://pt.aliexpress.com/item/1005006123456789.html"
            return {"aliexpress_affiliate_link_generate_response": {"resp_result": {"result": {"promotion_links": {
                "promotion_link": [{"promotion_link": "https://s.click.aliexpress.com/e/_NOSSO"}]}}}}}
        return {"aliexpress_affiliate_productdetail_get_response": {"resp_result": {"result": {"products": {"product": [
            {"product_title": "Fone Bluetooth", "product_main_image_url": "https://ae01.alicdn.com/kf/x.jpg"}]}}}}}
    monkeypatch.setattr(aliexpress, "_chamar", falso)
    o = aliexpress.converter("https://s.click.aliexpress.com/e/_OUTRO")
    assert o["link_afiliado"] == "https://s.click.aliexpress.com/e/_NOSSO" and o["titulo"] == "Fone Bluetooth"
    assert o["foto"].endswith("x.jpg") and o["preco"] is None and o["confia_no_post"] and o["id"] == "aliexpress:1005006123456789"


def test_sem_chaves_da_erro_claro(monkeypatch):
    for k in ("ALIEXPRESS_APP_KEY", "ALIEXPRESS_APP_SECRET", "ALIEXPRESS_TRACKING_ID"):
        monkeypatch.delenv(k, raising=False)
    with pytest.raises(RuntimeError, match="faltam ALIEXPRESS_APP_KEY"):
        aliexpress._chamar("x", {})
