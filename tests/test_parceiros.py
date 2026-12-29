"""Awin (Nike, Kabum...), Netshoes (Rakuten) e Magalu: conversão do link, cupom nominal e preço do post."""
import pytest

from ofertas import encaminhar, links, parceiros
from tests.test_encaminhar import _post, bot  # noqa: F401  (fixture)

NIKE = "https://www.nike.com.br/tenis-nike-mc-trainer-4-masculino-107025.html?cor=IG&utm_source=outro&awc=123_456&sv1=affiliate"
ADIDAS_POST = _post(
    "A CLÁSSICA DA ADIDAS", "", "Mochila Adidas Clássica Treino 3 Listras 27,5L", "",
    "De R$ 199 por R$ 125 no Pix 💥", "Use o cupom: PROMOCOESDODIA ⚠️", "", "Loja Oficial Netshoes:", "https://tinyurl.com/4jfzv5cb")


@pytest.fixture(autouse=True)
def _com_foto(monkeypatch):
    """Sem foto o canal não recebe post; aqui o que se testa é preço, cupom e link."""
    from ofertas import encaminhar
    monkeypatch.setattr(encaminhar.imagem_post, "escolher", lambda post, loja: ["https://f/p.jpg"])


def test_awin_nike_vira_o_nosso_link_e_tira_o_rastreio_do_outro_afiliado():
    o = parceiros.converter_awin(NIKE)
    assert o["link_afiliado"] == ("https://www.awin1.com/cread.php?awinmid=17652&awinaffid=3135264&ued="
                                  "https%3A%2F%2Fwww.nike.com.br%2Ftenis-nike-mc-trainer-4-masculino-107025.html%3Fcor%3DIG")
    assert o["fonte"] == "awin-nike" and o["confia_no_post"] and o["preco"] is None


def test_awin_kabum_e_lojas_nao_liberadas():
    assert "awinmid=17729" in parceiros.converter_awin("https://www.kabum.com.br/produto/123/placa-de-video")["link_afiliado"]
    assert "awinmid=33061" in parceiros.converter_awin("https://www.lg.com/br/tv/lg-oled")["link_afiliado"]
    for ruim in ("https://www.lg.com/us/tv", "https://www.nike.com.br/", "https://www.centauro.com.br/tenis"):
        with pytest.raises(ValueError):
            parceiros.converter_awin(ruim)


@pytest.fixture(autouse=True)
def _sem_rede_nos_encurtadores(monkeypatch):
    monkeypatch.setattr(parceiros, "_curto_isgd", lambda link: None)   # os testes não chamam o is.gd de verdade


def test_netshoes_usa_o_id_da_rakuten_e_exige_produto(monkeypatch):
    monkeypatch.delenv("RAKUTEN_ID", raising=False)
    with pytest.raises(RuntimeError, match="RAKUTEN_ID"):
        parceiros.converter_netshoes("https://www.netshoes.com.br/p/tenis-x-ABC-123")
    monkeypatch.setenv("RAKUTEN_ID", "MEUID")
    o = parceiros.converter_netshoes("https://www.netshoes.com.br/p/tenis-olympikus-bege+preto-SE7-07ZZ-784?campaign=x")
    assert o["link_afiliado"] == ("https://click.linksynergy.com/deeplink?id=MEUID&mid=43984&murl="
                                  "https%3A%2F%2Fwww.netshoes.com.br%2Fp%2Ftenis-olympikus-bege%2Bpreto-SE7-07ZZ-784")
    with pytest.raises(ValueError):
        parceiros.converter_netshoes("https://www.netshoes.com.br/")


@pytest.mark.parametrize("origem, esperado", [
    ("https://www.magazinevoce.com.br/magazinepeguepromos/smart-tv-55-tcl/p/241869700/et/tv4k/",
     "https://www.magazinevoce.com.br/magazinemykesuzuki/smart-tv-55-tcl/p/241869700/et/tv4k/"),
    ("https://www.magazinevoce.com.br/pobredasofertas/smartwatch-samsung/p/240351900/te/gaw8/?seller_id=x",
     "https://www.magazinevoce.com.br/magazinemykesuzuki/smartwatch-samsung/p/240351900/te/gaw8/"),
    ("https://www.magazineluiza.com.br/ar-condicionado-tcl/p/241921700/ar/aciv/?partner_id=3440&promoter_id=1",
     "https://www.magazinevoce.com.br/magazinemykesuzuki/ar-condicionado-tcl/p/241921700/ar/aciv/"),
    ("https://www.magazineluiza.com.br/botdoafiliado/p/jb440h4cc8/in/waco/?utm_source=divulgador",
     "https://www.magazinevoce.com.br/magazinemykesuzuki/produto/p/jb440h4cc8/in/waco/"),
])
def test_magalu_troca_a_loja_do_outro_afiliado_pela_do_dono(origem, esperado):
    assert parceiros.converter_magalu(origem)["link_afiliado"] == esperado


def test_magalu_pagina_inicial_nao_e_produto():
    with pytest.raises(ValueError):
        parceiros.converter_magalu("https://www.magazineluiza.com.br/?partner_id=3440")


def test_loja_reconhece_encurtadores_e_as_lojas_novas():
    esperados = {"https://tinyurl.com/x": "encurtador", "https://tidd.ly/x": "encurtador", "https://ofertou.ai/a-Magalu": "encurtador",
                 "https://www.kabum.com.br/produto/1": "awin", "https://www.netshoes.com.br/p/a": "netshoes",
                 "https://www.magazinevoce.com.br/magazinex/a/p/1/": "magalu", "https://www.youtube.com/watch?v=1": None}
    assert {u: links.loja(u) for u in esperados} == esperados


def test_cadeia_escolhe_o_produto_certo():
    netshoes = ["https://tinyurl.com/x", "https://redirect.viglink.com/?u=1", "https://click.linksynergy.com/deeplink?id=OUTRO",
                "https://www.netshoes.com.br/p/mochila-FBA-3308-006"]
    assert links.melhor_da_cadeia(netshoes) == ("netshoes", "https://www.netshoes.com.br/p/mochila-FBA-3308-006")
    magalu = ["https://tinyurl.com/y", "https://www.magazinevoce.com.br/magazinex/tv-tcl/p/241869700/et/tv4k/",
              "https://www.magazinevoce.com.br/az-request-verify?token=1"]   # a verificação anti-robô vem por último
    assert links.melhor_da_cadeia(magalu)[1].endswith("/p/241869700/et/tv4k/")
    assert links.melhor_da_cadeia(["https://tinyurl.com/z", "https://example.com/"]) == (None, None)


def test_cupom_nominal_troca_o_codigo_do_canal_de_origem():
    assert encaminhar.trocar_cupom("Use o cupom: PROMOCOESDODIA") == "Use o cupom: SUZUKI"
    assert encaminhar.trocar_cupom("Aplique o cupom abaixo do valor e use o código PROMOS10 pra chegar no desconto") == (
        "Aplique o cupom abaixo do valor e use o código SUZUKI pra chegar no desconto")
    assert encaminhar.trocar_cupom("- use o cupom pobres") == "- use o cupom SUZUKI"             # minúsculas também valem
    assert encaminhar.trocar_cupom("- use o cupom MENGO20") is None                              # campanha: não é nominal de canal
    assert encaminhar.trocar_cupom("Cupom: 25JBL") is None                                       # código da marca JBL
    assert encaminhar.codigo_do_cupom("🏷 Cupom: 25JBL") == "25JBL"
    assert encaminhar.codigo_do_cupom("- use o cupom MENGO20") == "MENGO20"
    assert encaminhar.codigo_do_cupom("Cupom disponível na página") is None
    assert encaminhar.trocar_cupom("Cupom disponível na página do produto") is None   # sem código: não é cupom nominal
    assert encaminhar.cupom_do_texto(ADIDAS_POST, nominal=True) == "Use o cupom: SUZUKI"
    assert "PROMOCOESDODIA" in encaminhar.cupom_do_texto(ADIDAS_POST)                 # sem nominal, copia como veio


def test_titulo_pula_a_manchete_em_maiusculas():
    assert encaminhar.titulo_do_texto(ADIDAS_POST) == "Mochila Adidas Clássica Treino 3 Listras 27,5L"
    assert encaminhar.titulo_do_texto(_post("SÓ HOJE", "Fone JBL", "Por R$ 10")) == "Fone JBL"
    assert encaminhar.titulo_do_texto(_post("OFERTA RELÂMPAGO", "Por R$ 10")) == "OFERTA RELÂMPAGO"   # só há a manchete


def test_netshoes_pelo_encurtador_posta_com_preco_do_post_e_o_cupom_do_dono(bot, monkeypatch):
    monkeypatch.setenv("RAKUTEN_ID", "MEUID")
    monkeypatch.setattr(encaminhar, "cadeia", lambda u: [u, "https://redirect.viglink.com/?u=1", "https://click.linksynergy.com/deeplink?id=OUTRO",
                                                          "https://www.netshoes.com.br/p/mochila-adidas-classica-FBA-3308-006"])
    assert encaminhar.processar({"text": ADIDAS_POST}) == "postado"
    texto = bot["canal"][0][1]
    assert texto.startswith("🛍️ Mochila Adidas Clássica Treino 3 Listras 27,5L\n\nDe R$ 199,00\nPor R$ 125,00 no Pix\n⚠️ Use o cupom: SUZUKI")
    assert "linksynergy.com/deeplink?id=MEUID&mid=43984" in texto and "PROMOCOESDODIA" not in texto and "tinyurl" not in texto
    assert bot["sim_nao"] == []


def test_nike_pelo_tidd_ly_posta_no_monitor_sem_conferir_preco(bot, monkeypatch):
    monkeypatch.setattr(encaminhar, "cadeia", lambda u: [u, "https://www.awin1.com/cread.php?awinmid=17652&awinaffid=OUTRO", NIKE])
    post = _post("Tênis Nike MC Trainer 4", "De R$ 449,99 por R$ 269,99", "https://tidd.ly/4zSxu84")
    assert encaminhar.processar({"text": post}, automatico=True) == "postado"
    assert "awinmid=17652&awinaffid=3135264" in bot["canal"][0][1] and "Por R$ 269,99" in bot["canal"][0][1]
    assert encaminhar.processar({"text": post}, automatico=True) == "repetido"   # mesmo produto de novo: não repete


def test_post_sem_preco_nessas_lojas_nao_posta(bot, monkeypatch):
    monkeypatch.setattr(encaminhar, "cadeia", lambda u: [u, NIKE])
    assert encaminhar.processar({"text": _post("Tênis Nike", "https://tidd.ly/x")}) == "sem preço"
    assert bot["canal"] == []


def _netshoes(monkeypatch, post):
    monkeypatch.setenv("RAKUTEN_ID", "MEUID")
    monkeypatch.setattr(encaminhar, "cadeia", lambda u: [u, "https://www.netshoes.com.br/p/mochila-adidas-FBA-3308-006"])
    return post


def test_netshoes_sem_cupom_no_post_nao_ganha_o_cupom_suzuki(bot, monkeypatch):
    post = _netshoes(monkeypatch, _post("Mochila Adidas Clássica", "De R$ 199 por R$ 125 no Pix", "https://tinyurl.com/x"))
    assert encaminhar.processar({"text": post}) == "postado"
    assert "SUZUKI" not in bot["canal"][0][1] and "cupom" not in bot["canal"][0][1].lower()


def test_netshoes_com_cupom_sem_codigo_tambem_nao_ganha_o_suzuki(bot, monkeypatch):
    post = _netshoes(monkeypatch, _post("Mochila Adidas Clássica", "Por R$ 125 no Pix", "Cupom disponível na página", "https://tinyurl.com/x"))
    assert encaminhar.processar({"text": post}) == "postado"
    assert "SUZUKI" not in bot["canal"][0][1]


def test_cupom_suzuki_nao_vale_fora_da_netshoes(bot, monkeypatch):
    monkeypatch.setattr(encaminhar, "cadeia", lambda u: [u, "https://www.kabum.com.br/produto/123/placa"])
    post = _post("Placa de vídeo", "Por R$ 1.999 no Pix", "Use o cupom: NERDOFERTAS", "https://tidd.ly/x")
    assert encaminhar.processar({"text": post}) == "postado"
    assert "SUZUKI" not in bot["canal"][0][1]


def test_netshoes_com_cupom_de_campanha_pede_sim_nao_e_o_sim_posta_sem_linha_de_cupom(bot, monkeypatch):
    post = _netshoes(monkeypatch, _post("Chinelo Havaianas", "Por R$ 89 no Pix", "- use o cupom MENGO20", "https://tinyurl.com/x"))
    assert encaminhar.processar({"text": post}) == "aguardando SIM/NÃO"
    texto, chave = bot["sim_nao"][0]
    assert "MENGO20" in texto and "não é nominal" in texto and "SUZUKI" not in texto
    assert bot["canal"] == []
    encaminhar.decidir("fs", chave, "c1", 5, None)
    publicado = bot["canal"][0][1]
    assert "MENGO20" not in publicado and "SUZUKI" not in publicado and "Por R$ 89,00 no Pix" in publicado


def test_netshoes_com_cupom_nominal_conhecido_posta_direto_com_suzuki(bot, monkeypatch):
    post = _netshoes(monkeypatch, _post("Chinelo Havaianas", "Por R$ 89 no Pix", "⚠️ Use o cupom: PROMOS10", "https://tinyurl.com/x"))
    assert encaminhar.processar({"text": post}) == "postado"
    assert "⚠️ Use o cupom: SUZUKI" in bot["canal"][0][1] and bot["sim_nao"] == []


def test_awin_usa_link_curto_da_api_e_cai_para_o_completo(monkeypatch):
    import requests
    url = "https://www.nike.com.br/tenis-air-max/p?cor=preto"
    monkeypatch.delenv("AWIN_API_TOKEN", raising=False)
    assert parceiros.converter_awin(url)["link_afiliado"].startswith("https://www.awin1.com/cread.php?")   # sem token: completo
    monkeypatch.setenv("AWIN_API_TOKEN", "x")

    class R:
        ok = True
        def json(self):
            return {"url": "https://www.awin1.com/cread.php?...", "shortUrl": "https://tidd.ly/abc123"}
    chamadas = []
    monkeypatch.setattr(requests, "post", lambda *a, **k: chamadas.append(a[0]) or R())
    assert parceiros.converter_awin(url)["link_afiliado"] == "https://tidd.ly/abc123"
    assert chamadas[0].startswith("https://api.awin.com/publishers/")   # "publishers" no plural (o singular dava 404)

    def cai(*a, **k):
        raise requests.RequestException("fora do ar")
    monkeypatch.setattr(requests, "post", cai)
    assert parceiros.converter_awin(url)["link_afiliado"].startswith("https://www.awin1.com/cread.php?")   # API caiu: completo


def test_netshoes_usa_link_curto_do_isgd_e_cai_para_o_completo(monkeypatch):
    import requests
    monkeypatch.undo()   # tira o autouse: aqui o _curto_isgd real roda com a rede simulada
    monkeypatch.setenv("RAKUTEN_ID", "MEUID")
    url = "https://www.netshoes.com.br/p/mala-adidas-duffel-linear-media-FBA-80E5-058"

    class R:
        ok = True
        def json(self):
            return {"shorturl": "https://is.gd/0wqgkM"}
    monkeypatch.setattr(requests, "get", lambda *a, **k: R())
    assert parceiros.converter_netshoes(url)["link_afiliado"] == "https://is.gd/0wqgkM"

    def cai(*a, **k):
        raise requests.RequestException("fora do ar")
    monkeypatch.setattr(requests, "get", cai)
    assert parceiros.converter_netshoes(url)["link_afiliado"].startswith("https://click.linksynergy.com/deeplink?id=MEUID")


def test_magalu_usa_link_curto_do_isgd_e_cai_para_o_completo(monkeypatch):
    import requests
    monkeypatch.undo()
    url = "https://www.magazinevoce.com.br/magazinepeguepromos/geladeira-midea/p/241869700/ed/refr/"

    class R:
        ok = True
        def json(self):
            return {"shorturl": "https://is.gd/ieUCMZ"}
    monkeypatch.setattr(requests, "get", lambda *a, **k: R())
    assert parceiros.converter_magalu(url)["link_afiliado"] == "https://is.gd/ieUCMZ"

    def cai(*a, **k):
        raise requests.RequestException("fora do ar")
    monkeypatch.setattr(requests, "get", cai)
    assert parceiros.converter_magalu(url)["link_afiliado"].startswith("https://www.magazinevoce.com.br/magazinemykesuzuki/")
