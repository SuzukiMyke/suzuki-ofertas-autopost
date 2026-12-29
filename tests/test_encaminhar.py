"""Conversor de ofertas encaminhadas: links, preço do post, formato do canal e o SIM/NÃO."""
import json

import pytest

import telegram_bot as tb
from ofertas import amazon, encaminhar, mercadolivre, shopee
from ofertas.links import links_da_mensagem, links_de_loja, loja

POST_ML = """🛍️ Árvore De Natal Pinheiro Canadense Luxo 1,80m

De R$ 374,88
Por R$ 147,81 no Pix
💳 R$ 169,90 em outros meios de pagamento

🛒 Aproveite a oferta:
https://meli.la/33jKEhT"""


def test_acha_links_no_texto_em_palavras_e_em_botoes():
    m = {"caption": "Fone top 🔥 https://s.shopee.com.br/abc.\nCompre aqui",
         "caption_entities": [{"type": "text_link", "offset": 0, "length": 4, "url": "https://amzn.to/3xyz"}],
         "reply_markup": {"inline_keyboard": [[{"text": "Comprar", "url": "https://meli.la/1KfYSNk"}]]}}
    assert links_da_mensagem(m) == ["https://s.shopee.com.br/abc", "https://amzn.to/3xyz", "https://meli.la/1KfYSNk"]
    assert [loja(u) for u in links_de_loja(m)] == ["shopee", "amazon", "mercadolivre"]


def test_link_que_nao_e_de_loja_fica_de_fora():
    m = {"text": "olha https://t.me/canal e https://youtube.com/x e https://www.amazon.com.br/dp/B0F1N79TYM"}
    assert links_de_loja(m) == ["https://www.amazon.com.br/dp/B0F1N79TYM"]
    assert loja("https://link.amazon/B0ixT9K3s") == "amazon" and loja("https://mercadolivre.com/sec/1") == "mercadolivre"


@pytest.mark.parametrize("texto, esperado", [
    (POST_ML, (374.88, 147.81)),
    ("🛍️ Nicho\n\nPor R$ 95,00\n\n🏷️ cupom de R$ 10 acima de R$ 50", (None, 95.0)),
    ("Fone\n~R$ 199,90~ R$ 89,90 ou 10x de R$ 8,99", (199.9, 89.9)),
    ("TV 50\" de R$ 2.499,00 por R$ 1.899,00 🔥", (2499.0, 1899.0)),
    ("Monitor\nDe R$ 719,00\nPor R$ 557,11 no Pix\n💳 R$ 619,00 em outros meios de pagamento", (719.0, 557.11)),
    ("Só o link https://amzn.to/x", (None, None)),
    ("🔥 R$ 4981,86 no pix", (None, 4981.86)),   # sem ponto de milhar: lia só "498"
    ("de 1200,00 por 1099,90", (1200.0, 1099.9)),
    ("BARATINHO! R$ 18 CADA\n\nJogo De Frigideiras 3 Peças\n🔥 R$ 54 à vista", (None, 54.0)),
])
def test_precos_do_post(texto, esperado):
    assert encaminhar.precos_do_texto(texto) == esperado


def test_formato_do_canal():
    o = {"titulo": "Tanquinho Colormaq 10kg", "preco": 407.91, "preco_original": 653.0, "pix": True,
         "preco_outros": 479.9, "link_afiliado": "https://meli.la/NOSSO"}
    assert encaminhar.texto_canal(o) == ("🛍️ Tanquinho Colormaq 10kg\n\nDe R$ 653,00\nPor R$ 407,91 no Pix\n"
                                          "💳 R$ 479,90 em outros meios de pagamento\n\n🛒 Aproveite a oferta:\nhttps://meli.la/NOSSO")
    sem_de = encaminhar.texto_canal({**o, "preco_original": None, "pix": False, "preco_outros": None})
    assert "De R$" not in sem_de and "Por R$ 407,91\n" in sem_de


def test_ids_da_shopee_em_todos_os_formatos():
    assert shopee.ids_do_link("https://shopee.com.br/opaanlp/395166866/44464548182?__mobile__=1") == ("395166866", "44464548182")
    assert shopee.ids_do_link("https://shopee.com.br/Fone-Bluetooth-i.123.456?sp_atk=x") == ("123", "456")
    assert shopee.ids_do_link("https://shopee.com.br/product/123/456") == ("123", "456")
    assert shopee.ids_do_link("https://shopee.com.br/m/cupom-de-desconto?utm_source=an_1") is None


def test_asin_da_amazon():
    for u in ("https://www.amazon.com.br/dp/B0F1N79TYM?th=1&tag=outro-20", "https://www.amazon.com.br/Monitor-Dell/dp/B0F1N79TYM/ref=x",
              "https://www.amazon.com.br/gp/product/B0F1N79TYM"):
        assert amazon._ASIN.search(u).group(1) == "B0F1N79TYM"


PAGINA_ML = ('<meta property="og:title" content="Tanquinho Colormaq Lcs 10kg - R$ 407,91"/>'
             '<meta property="og:image" content="https://http2.mlstatic.com/D_NQ_NP_1-MLA2-P.webp"/>'
             '"id":"card-featured","x":{"wid":"MLB1","url":"www.mercadolivre.com.br\\u002Ftanquinho-colormaq\\u002Fp\\u002FMLB14815389?x=1"}'
             '{"type":"price","id":"price","column":1,"price":{"previous_price":{"value":653},"current_price":{"value":407.91},'
             '"discount_label":{"text":"37% OFF no Pix"},"installments":{"text":"ou {price_total} em outros meios",'
             '"values":[{"key":"price_total","type":"price","price":{"value":479.9}}]}}}'
             '"url":"https://www.mercadolivre.com.br/outro-produto/p/MLB999"'
             '{"type":"price","id":"price","price":{"current_price":{"value":99.9}}}')


def test_pagina_do_meli_la():
    o = mercadolivre.ler_pagina(PAGINA_ML)
    assert (o["titulo"], o["preco"], o["preco_original"], o["pix"], o["preco_outros"]) == (
        "Tanquinho Colormaq Lcs 10kg", 407.91, 653.0, True, 479.9)
    assert o["foto"] == "https://http2.mlstatic.com/D_NQ_NP_1-MLA2-O.jpg"   # .webp não vale como foto no Telegram
    assert o["link_produto"] == "https://www.mercadolivre.com.br/tanquinho-colormaq/p/MLB14815389"


def test_preco_redondo_sem_centavos():
    o = mercadolivre.ler_pagina('<meta property="og:title" content="Trem elétrico Sr Toys | Natal 48 cm - R$ 1.085"/>')
    assert (o["titulo"], o["preco"]) == ("Trem elétrico Sr Toys | Natal 48 cm", 1085.0)


def test_pagina_sem_produto_e_recusada():
    with pytest.raises(ValueError):
        mercadolivre.ler_pagina('<meta property="og:title" content="Suzuki Ofertas | Perfil Social"/>')


@pytest.fixture
def bot(monkeypatch, tmp_path):
    feito = {"canal": [], "sim_nao": [], "avisos": [], "cliques": [], "fechados": []}
    monkeypatch.setenv("ENCAMINHADAS_ARQ", str(tmp_path / "pendentes.json"))
    monkeypatch.setenv("MONITOR_ESTADO_ARQ", str(tmp_path / "estado.json"))
    monkeypatch.setattr(encaminhar.imagem_post, "limpa", lambda arq: False)   # sem Claude nos testes
    monkeypatch.setattr(tb, "publicar_texto_canal", lambda canal, texto, foto=None: feito["canal"].append((canal, texto, foto)) or {"message_id": 9})
    monkeypatch.setattr(tb, "pedir_sim_nao", lambda texto, foto, chave: feito["sim_nao"].append((texto, chave)))
    monkeypatch.setattr(tb, "avisar_dono", lambda texto: feito["avisos"].append(texto))
    monkeypatch.setattr(tb, "responder_clique", lambda i, t: feito["cliques"].append(t))
    monkeypatch.setattr(tb, "fechar_botoes", lambda msg, rotulo, teclado=None: feito["fechados"].append(rotulo))
    return feito


def _loja(monkeypatch, preco):
    o = {"fonte": "mercadolivre", "titulo": "Árvore De Natal", "foto": "https://f/1.jpg", "preco": preco,
         "preco_original": 374.88, "pix": True, "preco_outros": None, "link_afiliado": "https://meli.la/NOSSO"}
    monkeypatch.setitem(encaminhar.CONVERSORES, "mercadolivre", lambda url: dict(o))


def test_preco_igual_posta_direto_com_o_nosso_link(bot, monkeypatch):
    _loja(monkeypatch, 148.50)   # R$ 0,69 de diferença: dentro da tolerância
    assert encaminhar.processar({"text": POST_ML}) == "postado"
    canal, texto, foto = bot["canal"][0]
    assert canal == encaminhar.CANAL and "https://meli.la/NOSSO" in texto and "33jKEhT" not in texto
    assert "Por R$ 148,50 no Pix" in texto and foto == ["https://f/1.jpg"]
    assert bot["sim_nao"] == [] and bot["avisos"][0].startswith("✅ Postado")


def test_preco_diferente_pergunta_e_sim_posta_com_preco_novo(bot, monkeypatch):
    _loja(monkeypatch, 180.0)
    assert encaminhar.processar({"text": POST_ML}) == "aguardando SIM/NÃO"
    assert bot["canal"] == []
    texto, chave = bot["sim_nao"][0]
    assert "no post R$ 147,81, na loja agora R$ 180,00" in texto
    encaminhar.decidir("fs", chave, "c1", 5, None)
    assert "Por R$ 180,00 no Pix" in bot["canal"][0][1] and bot["fechados"][-1] == "✅ Postada"
    encaminhar.decidir("fs", chave, "c2", 5, None)   # segundo toque no mesmo botão não posta de novo
    assert len(bot["canal"]) == 1 and bot["fechados"][-1] == "Já decidida"


def test_nao_descarta(bot, monkeypatch):
    _loja(monkeypatch, 99.0)
    encaminhar.processar({"text": POST_ML})
    encaminhar.decidir("fn", bot["sim_nao"][0][1], "c1", 5, None)
    assert bot["canal"] == [] and bot["fechados"][-1] == "❌ Não postada"


def test_link_de_cupom_e_pulado_e_erro_avisa_o_dono(bot, monkeypatch):
    def so_produto(url):
        if "cupom" in url:
            raise ValueError("cupom")
        return {"titulo": "Nicho", "foto": "https://f/1.jpg", "preco": 95.0, "preco_original": None, "link_afiliado": "https://s.shopee.com.br/NOSSO"}
    monkeypatch.setitem(encaminhar.CONVERSORES, "shopee", so_produto)
    assert encaminhar.processar({"text": "Nicho\nPor R$ 95,00\nhttps://s.shopee.com.br/cupom1\nhttps://s.shopee.com.br/prod"}) == "postado"
    monkeypatch.setitem(encaminhar.CONVERSORES, "shopee", lambda url: (_ for _ in ()).throw(RuntimeError("API fora")))
    assert encaminhar.processar({"text": "x https://s.shopee.com.br/prod"}).startswith("erro")
    assert "API fora" in bot["avisos"][-1]


def test_mensagem_com_link_de_loja_vai_ao_conversor_e_o_resto_aos_videos(monkeypatch):
    monkeypatch.setenv("TELEGRAM_DONO_CHAT_ID", "42")
    ups = [{"update_id": 1, "message": {"chat": {"id": 42}, "text": "https://youtube.com/watch?v=1"}},
           {"update_id": 2, "message": {"chat": {"id": 42}, "caption": "oferta", "photo": [{}],
                                        "caption_entities": [{"type": "text_link", "url": "https://meli.la/x"}]}},
           {"update_id": 3, "message": {"chat": {"id": 7}, "text": "https://meli.la/de-outra-pessoa"}}]
    monkeypatch.setattr(tb, "_chamar", lambda metodo, dados, arq=None: ups if "allowed_updates" in dados else [])
    cliques, mensagens, ofertas = tb.ler_novidades()
    assert mensagens == ["https://youtube.com/watch?v=1"] and [o["caption"] for o in ofertas] == ["oferta"]


POST_CUPOM = """O TRENÓ GANHOU CONCORRÊNCIA DE QUATRO RODAS

Quadriciclo elétrico infantil ATV motorizado, com 4 rodas

De R$ 2.500 por R$ 573 no Pix 💥
Aplique o cupom abaixo do valor e use o código MUNDOINFANTIL pra chegar no desconto ⚠️

Loja oficial no ML:
https://meli.la/2Aik7Q6"""


def test_linha_do_cupom_e_copiada_sem_links():
    assert encaminhar.cupom_do_texto(POST_CUPOM) == (
        "Aplique o cupom abaixo do valor e use o código MUNDOINFANTIL pra chegar no desconto")
    assert encaminhar.cupom_do_texto("🏷️Resgate todos os cupons disponíveis antes de comprar:\nhttps://s.shopee.com.br/x") is None
    assert encaminhar.cupom_do_texto(POST_ML) is None


def test_post_com_cupom_posta_direto_com_o_preco_do_post_e_a_linha_do_cupom(bot, monkeypatch):
    _loja(monkeypatch, 619.32)
    assert encaminhar.processar({"text": POST_CUPOM}) == "postado"
    post = bot["canal"][0][1]
    assert ("Por R$ 573,00 no Pix\n🎟️ CUPOM: MUNDOINFANTIL\n⚠️ Preço no Pix com cupom. "
            "Consulte os cupons disponíveis no anúncio e verifique as condições.") in post
    assert "https://meli.la/NOSSO" in post and "2Aik7Q6" not in post and bot["sim_nao"] == []
    assert "sem cupom a loja mostra R$ 619,32" in bot["avisos"][-1]


def test_cupom_com_desconto_absurdo_ainda_pergunta(bot, monkeypatch):
    _loja(monkeypatch, 1500.0)
    assert encaminhar.processar({"text": POST_CUPOM}) == "aguardando SIM/NÃO"
    assert "grande demais" in bot["sim_nao"][0][0]


def test_cupom_com_preco_que_ja_confere_posta_direto_com_a_linha_do_cupom(bot, monkeypatch):
    _loja(monkeypatch, 573.40)
    assert encaminhar.processar({"text": POST_CUPOM}) == "postado"
    assert "🎟️ CUPOM: MUNDOINFANTIL" in bot["canal"][0][1]


class _R:
    def __init__(self, status, corpo=None, local=None):
        self.status_code, self._c, self.headers = status, corpo, {"Location": local} if local else {}

    def json(self):
        return self._c

    def close(self):
        pass


def _amazon_falsa(monkeypatch, tmp_path, respostas):
    """SiteStripe falsa: `respostas` é a lista de respostas, na ordem; devolve os pedidos feitos e a sessão usada."""
    monkeypatch.setenv("AMAZON_SITESTRIPE_COOKIE", "at-acbbr=VELHO; session-id=1")
    monkeypatch.setenv("AMAZON_PARTNER_TAG", "nossa-20")
    monkeypatch.setenv("AMAZON_SESSAO_ARQ", str(tmp_path / "sessao.json"))
    monkeypatch.setattr(amazon.time, "sleep", lambda s: None)
    pedidos = []

    def get_sessao(self, url, params=None, **kw):
        pedidos.append(params["longUrl"])
        r = respostas.pop(0)
        if r.status_code == 200:   # a Amazon troca o cookie de login a cada uso
            self.cookies.set("at-acbbr", "NOVO", domain=".amazon.com.br", path="/")
        return r
    monkeypatch.setattr(amazon.requests.Session, "get", get_sessao)
    monkeypatch.setattr(amazon.requests, "get", lambda url, **kw: _R(301, local="https://www.amazon.com.br/dp/B09VLGXSKS?tag=nossa-20"))
    return pedidos


def test_link_curto_da_amazon_sempre_leva_a_nossa_tag(monkeypatch, tmp_path):
    pedidos = _amazon_falsa(monkeypatch, tmp_path, [_R(503), _R(200, {"shortUrl": "https://amzn.to/abc"})])
    assert amazon.link_curto("https://www.amazon.com.br/dp/B09VLGXSKS?tag=outro-21&th=1") == "https://amzn.to/abc"
    assert pedidos[-1] == "https://www.amazon.com.br/dp/B09VLGXSKS?th=1&tag=nossa-20"


def test_sessao_da_amazon_se_renova_com_os_cookies_novos(monkeypatch, tmp_path):
    _amazon_falsa(monkeypatch, tmp_path, [_R(200, {"shortUrl": "https://amzn.to/1"}), _R(200, {"shortUrl": "https://amzn.to/2"})])
    amazon.link_curto("https://www.amazon.com.br/dp/B09VLGXSKS")
    guardada = json.loads((tmp_path / "sessao.json").read_text(encoding="utf-8"))
    assert guardada["cookies"]["at-acbbr"] == "NOVO"            # cookie novo da Amazon ficou guardado
    assert amazon._sessao_siteStripe().cookies.get("at-acbbr") == "NOVO"   # e é ele que a próxima chamada usa
    monkeypatch.setenv("AMAZON_SITESTRIPE_COOKIE", "at-acbbr=COLADO-PELO-DONO; session-id=2")   # dono cola cookie novo
    assert amazon._sessao_siteStripe().cookies.get("at-acbbr") == "COLADO-PELO-DONO"


def test_amazon_sem_sessao_usa_link_limpo_com_a_tag(monkeypatch):
    monkeypatch.setenv("AMAZON_CREATORS_CREDENTIAL_ID", "a")
    monkeypatch.setenv("AMAZON_CREATORS_CREDENTIAL_SECRET", "b")
    monkeypatch.setenv("AMAZON_PARTNER_TAG", "nossa-20")
    monkeypatch.setattr(amazon, "buscar_por_asin", lambda asin: {
        "titulo": "Cooktop", "preco": 365.0, "link_afiliado": f"https://www.amazon.com.br/dp/{asin}?tag=nossa-20&linkCode=ogi&th=1&psc=1"})
    monkeypatch.setattr(amazon, "link_curto", lambda url: None)
    monkeypatch.setattr(amazon, "preco_pix", lambda asin, preco: None)   # testes sem rede
    o = amazon.converter("https://www.amazon.com.br/dp/B09VLGXSKS?tag=outro-20")
    assert o["link_afiliado"] == "https://www.amazon.com.br/dp/B09VLGXSKS?tag=nossa-20" and o["link_curto_ok"] is False


def test_post_no_pix_pergunta_com_preco_do_pix_e_outros_meios(bot, monkeypatch):
    o = {"titulo": "Suggar Cooktop", "foto": "https://f/1.jpg", "preco": 365.0, "preco_original": 469.0, "pix": False,
         "link_afiliado": "https://amzn.to/NOSSO"}
    monkeypatch.setitem(encaminhar.CONVERSORES, "amazon", lambda url: dict(o))
    post = "Cooktop Suggar\n\nDe R$ 469 por R$ 345 no Pix 💥\n\nLoja oficial na Amazon:\nhttps://link.amazon/B0dBEdgVa"
    assert encaminhar.processar({"text": post}) == "aguardando SIM/NÃO"
    texto, chave = bot["sim_nao"][0]
    assert "No Pix, segundo o post: R$ 345,00. Sem Pix, na loja agora: R$ 365,00" in texto
    encaminhar.decidir("fs", chave, "c1", 5, None)
    assert "Por R$ 345,00 no Pix\n💳 R$ 365,00 em outros meios de pagamento" in bot["canal"][0][1]


def test_sem_mencao_a_pix_continua_preco_mudou(bot, monkeypatch):
    _loja(monkeypatch, 180.0)
    encaminhar.processar({"text": "Árvore\nPor R$ 147,81\nhttps://meli.la/x"})
    assert "O preço mudou" in bot["sim_nao"][0][0]


def test_preco_pix_da_pagina_da_amazon():
    pagina = ('<div id="corePriceDisplay_desktop_feature_div"><span class="a-price-whole">345</span>'
              '<span class="a-price-fraction">02</span></div> ... 5% off à vista no Pix e NuPay')
    assert amazon.ler_preco_pix(pagina, 365.0) == 345.02
    assert amazon.ler_preco_pix(pagina.replace("5% off à vista", ""), 365.0) is None   # sem desconto no Pix
    assert amazon.ler_preco_pix(pagina, 340.0) is None                                 # não pode ser maior que o da API


def test_imagem_do_post_sem_logo_vem_primeiro_e_a_da_loja_fica_de_reserva(bot, monkeypatch, tmp_path):
    _loja(monkeypatch, 148.0)
    foto = tmp_path / "post.jpg"
    foto.write_bytes(b"jpg")
    monkeypatch.setattr(encaminhar.imagem_post, "limpa", lambda arq: True)
    encaminhar.processar({"text": POST_ML, "foto_local": str(foto)})
    assert bot["canal"][0][2] == [str(foto), "https://f/1.jpg"]


def test_imagem_com_logo_de_outro_canal_usa_a_foto_da_loja(bot, monkeypatch, tmp_path):
    _loja(monkeypatch, 148.0)
    foto = tmp_path / "post.jpg"
    foto.write_bytes(b"jpg")
    encaminhar.processar({"text": POST_ML, "foto_local": str(foto)})   # limpa() devolve False (tem logo)
    assert bot["canal"][0][2] == ["https://f/1.jpg"]


def test_encaminhar_mensagem_de_canal_sem_oferta_mostra_o_id(monkeypatch):
    monkeypatch.setenv("TELEGRAM_DONO_CHAT_ID", "42")
    avisos = []
    ups = [{"update_id": 1, "message": {"chat": {"id": 42}, "text": "teste",
                                        "forward_origin": {"type": "channel", "chat": {"id": -1001234, "title": "SuzukiLab"}}}}]
    monkeypatch.setattr(tb, "_chamar", lambda metodo, dados, arq=None: ups if "allowed_updates" in dados else [])
    monkeypatch.setattr(tb, "avisar_dono", lambda t: avisos.append(t))
    _, mensagens, ofertas = tb.ler_novidades()
    assert mensagens == [] and ofertas == [] and "-1001234" in avisos[0] and "SuzukiLab" in avisos[0]


def test_link_do_post_em_canal_privado(bot, monkeypatch):
    monkeypatch.setattr(encaminhar, "CANAL", "-1009876543210")
    _loja(monkeypatch, 148.0)
    encaminhar.processar({"text": POST_ML})
    assert "https://t.me/c/9876543210/9" in bot["avisos"][-1]


def _post(*linhas):
    return chr(10).join(linhas)


def test_post_ate_10_por_cento_mais_barato_posta_direto_com_o_preco_do_post(bot, monkeypatch):
    _loja(monkeypatch, 185.53)
    post = _post("Mochila Joyfox", "De R$ 299,00", "Por R$ 176,26 no Pix", "https://meli.la/x")
    assert encaminhar.processar({"text": post}) == "postado"
    assert "Por R$ 176,26 no Pix" in bot["canal"][0][1] and bot["sim_nao"] == []


def test_post_mais_de_10_por_cento_mais_barato_ainda_pergunta(bot, monkeypatch):
    _loja(monkeypatch, 185.53)
    post = _post("Mochila", "Por R$ 150,00 no Pix", "https://meli.la/x")
    assert encaminhar.processar({"text": post}) == "aguardando SIM/NÃO"
    assert "O preço mudou" in bot["sim_nao"][0][0]


def test_post_mais_caro_que_a_loja_ainda_pergunta(bot, monkeypatch):
    _loja(monkeypatch, 185.53)
    assert encaminhar.processar({"text": _post("Mochila", "Por R$ 200,00", "https://meli.la/x")}) == "aguardando SIM/NÃO"


def test_sessao_da_amazon_caida_nao_atrasa_os_posts_seguintes(monkeypatch):
    monkeypatch.setenv("AMAZON_SITESTRIPE_COOKIE", "x=1")
    monkeypatch.setenv("AMAZON_PARTNER_TAG", "nossa-20")
    monkeypatch.setattr(amazon, "_FORA_ATE", 0.0)
    monkeypatch.setattr(amazon.time, "sleep", lambda s: None)
    chamadas = []

    class Sessao:
        def get(self, *a, **k):
            chamadas.append(1)
            raise amazon.requests.RequestException("sessão caída")
    monkeypatch.setattr(amazon, "_sessao_siteStripe", lambda: Sessao())
    assert amazon.link_curto("https://www.amazon.com.br/dp/B09VLGXSKS") is None and len(chamadas) == 3
    assert amazon.link_curto("https://www.amazon.com.br/dp/B09VLGXSKS") is None and len(chamadas) == 3   # não tentou de novo


def test_cupom_so_com_numero_nao_e_copiado():
    texto = "Aplique o cupom Abaixo do Valor\nCupom: 200\nInflável R$ 45 à vista"
    assert encaminhar.cupom_do_texto(texto) == "Aplique o cupom Abaixo do Valor"


def test_post_de_cupom_nao_espera_e_oferta_espera():
    assert encaminhar.post_de_cupom({"text": "❌ CUPOM MELIF6 ESGOTADO ❌"})
    assert not encaminhar.post_de_cupom({"text": POST_ML})


def test_aviso_de_cupom_de_resgate_nao_vira_produto():
    texto = ("🔥 Próximo Cupom 20% OFF Mercado Livre\n\n🕐 Resgate válido até 23h59 para utilizar após a meia-noite.\n\n"
             "•Tutorial:\n1️⃣ Entre no APP do Meli aqui: https://meli.la/2YYnfQC\n2️⃣ Clique em “mais” no rodapé do APP")
    m = {"text": texto}
    assert "ignorado" in encaminhar.processar(m, automatico=True)


def _amazon(monkeypatch, preco):
    o = {"fonte": "amazon", "titulo": "Fone Bluetooth", "foto": "https://f/2.jpg", "preco": preco, "preco_original": None,
         "pix": False, "preco_outros": None, "link_afiliado": "https://amzn.to/NOSSO"}
    monkeypatch.setitem(encaminhar.CONVERSORES, "amazon", lambda url: dict(o))


POST_AMAZON = "Fone Bluetooth\n🔥 R$ {p} com cupom\n\nCompre aqui: https://amzn.to/abc123"


def test_amazon_com_cupom_na_pagina_posta_direto_com_o_preco_do_post(bot, monkeypatch):
    _amazon(monkeypatch, 100.0)   # a API mostra o preço sem o cupom da página
    assert encaminhar.processar({"text": POST_AMAZON.format(p="45,00")}, automatico=True) == "postado"
    assert "Por R$ 45,00" in bot["canal"][0][1] and bot["sim_nao"] == []


def test_amazon_com_desconto_enorme_pergunta_e_o_sim_posta_o_preco_do_post(bot, monkeypatch):
    _amazon(monkeypatch, 100.0)
    assert encaminhar.processar({"text": POST_AMAZON.format(p="20,00")}, automatico=True) == "aguardando SIM/NÃO"
    texto, chave = bot["sim_nao"][0]
    assert "Por R$ 20,00" in texto   # a prévia já mostra o que vai sair
    encaminhar.decidir("fs", chave, "c1", 5, None)
    assert "Por R$ 20,00" in bot["canal"][0][1] and "100,00" not in bot["canal"][0][1]


def test_magalu_sem_foto_do_post_usa_a_foto_oficial_achada_pelo_monitor(bot, monkeypatch):
    monkeypatch.setitem(encaminhar.CONVERSORES, "magalu", lambda url: {
        "fonte": "magalu", "id": "241869700", "titulo": None, "foto": None, "preco": None, "preco_original": None,
        "link_afiliado": "https://www.magazinevoce.com.br/magazinemykesuzuki/tv/p/241869700/", "confia_no_post": True})
    texto = "Smart TV 55\n🔥 R$ 2.399 no Pix\nhttps://www.magazinevoce.com.br/outra/tv/p/241869700/"
    m = {"text": texto, "foto_loja_local": "/tmp/loja_oficial.jpg"}
    assert encaminhar.processar(m, automatico=True) == "postado"
    assert bot["canal"][0][2] == ["/tmp/loja_oficial.jpg"]


def test_preco_sem_rs_depois_de_de_e_por():
    texto = ("AS CUMBUCA ETERNA BEM PARCELADINHA\n\nConjunto com 03 Bowls Tigelas de Inox c/ Tampa Electrolux\n"
             "- aplique o cupom de R$26,51 no anuncio\n\nde 159,90 por 63,39\nem até 8x sem juros\nhttps://link.amazon/B01OBpXeE")
    assert encaminhar.precos_do_texto(texto) == (159.9, 63.39)


def test_amazon_post_com_cupom_no_anuncio_sai_com_o_preco_final(bot, monkeypatch):
    _amazon(monkeypatch, 89.90)   # a API mostra o preço sem o cupom do anúncio
    texto = "Bowls Electrolux\n- aplique o cupom de R$26,51 no anuncio\n\nde 159,90 por 63,39\nhttps://link.amazon/B01OBpXeE"
    assert encaminhar.processar({"text": texto}, automatico=True) == "postado"
    post = bot["canal"][0][1]
    assert "Por R$ 63,39" in post and "De R$ 159,90" in post and "89,90" not in post


def test_post_da_amazon_leva_o_convite_do_prime_no_fim(bot, monkeypatch):
    _amazon(monkeypatch, 100.0)
    assert encaminhar.processar({"text": POST_AMAZON.format(p="95,00")}, automatico=True) == "postado"
    post = bot["canal"][0][1]
    assert post.endswith("🛒 Aproveite a oferta:\nhttps://amzn.to/NOSSO\n\n🔗 Torne-se Prime, 30 dias de teste !\n" + encaminhar.PRIME_AMAZON)


def test_post_de_outra_loja_nao_leva_o_prime(bot, monkeypatch):
    _loja(monkeypatch, 148.50)
    encaminhar.processar({"text": POST_ML})
    assert "Prime" not in bot["canal"][0][1]


def test_produto_repetido_so_reposta_se_o_preco_do_post_for_menor(bot, monkeypatch):
    _amazon(monkeypatch, 100.0)
    post = lambda p: encaminhar.processar({"text": POST_AMAZON.format(p=p)}, automatico=True)   # noqa: E731
    assert post("90,00") == "postado"
    assert post("90,00") == "repetido"          # mesmo preço
    assert post("89,50") == "repetido"          # diferença dentro da tolerância
    assert post("70,00") == "postado"           # mais barato que o último post: reposta
    assert post("80,00") == "repetido"          # mais caro que o último
    assert len(bot["canal"]) == 2


def test_amazon_sem_consulta_posta_com_o_preco_do_outro_canal(bot, monkeypatch):
    """A Amazon recusa a consulta (conta não elegível): vale o preço do post, sem SIM, com o nosso link (dono, 22/12/2026)."""
    for v in ("AMAZON_CREATORS_CREDENTIAL_ID", "AMAZON_CREATORS_CREDENTIAL_SECRET", "AMAZON_PARTNER_TAG"):
        monkeypatch.setenv(v, "nossa-20")

    def recusa(asin):
        raise amazon.SemElegibilidade("não elegível")
    monkeypatch.setattr(amazon, "buscar_por_asin", recusa)
    monkeypatch.setattr(amazon, "link_curto", lambda url: None)
    post = "Fone Bluetooth X\n\nDe R$ 199,90\nPor R$ 89,90\n\nhttps://www.amazon.com.br/dp/B0F1N79TYM?tag=outro-20"
    assert encaminhar.processar({"text": post, "foto_loja_local": "https://f/loja.jpg"}) == "postado"
    texto = bot["canal"][0][1]
    assert "Fone Bluetooth X" in texto and "Por R$ 89,90" in texto
    assert "https://www.amazon.com.br/dp/B0F1N79TYM?tag=nossa-20" in texto and "outro-20" not in texto
    assert bot["sim_nao"] == []
    assert encaminhar.processar({"text": "Fone\nhttps://www.amazon.com.br/dp/B0F1N79TYM"}) == "sem preço"


def test_link_curto_da_amazon_tambem_usa_a_foto_grande(bot, monkeypatch, tmp_path):
    """link.amazon e amzn.to não trazem o código: ele vem do conversor (post sem foto, 29/12/2026)."""
    import io

    from PIL import Image

    from ofertas import imagem_post
    monkeypatch.setenv("FOTOS_POST_DIR", str(tmp_path))
    monkeypatch.setattr(imagem_post, "FOTO_AMAZON", "https://m.media-amazon.com/images/P/{}.jpg")
    lado = {"px": 1000}

    def baixar(url, timeout):
        assert url.endswith("/images/P/B0FYJ1RKKP.jpg")
        b = io.BytesIO()
        Image.new("RGB", (lado["px"], lado["px"]), "white").save(b, "JPEG")

        class R:
            content = b.getvalue()

            def raise_for_status(self):
                pass
        return R()
    monkeypatch.setattr(imagem_post.requests, "get", baixar)
    assert Image.open(imagem_post.foto_amazon("B0FYJ1RKKP")).size == (1000, 1000)
    lado["px"] = 1   # código sem foto
    assert imagem_post.foto_amazon("B0FYJ1RKKP") is None
    lado["px"] = 1000
    fotos = []
    monkeypatch.setattr(encaminhar, "_publicar", lambda o: fotos.append(o["fotos"]) or "canal")
    monkeypatch.setitem(encaminhar.CONVERSORES, "amazon", lambda url: {
        "fonte": "amazon", "id": "amazon:B0FYJ1RKKP", "titulo": None, "foto": None, "preco": None, "preco_original": None,
        "confia_no_post": True, "link_afiliado": "https://x"})
    post = "TCHAU SUADEIRA, OLÁ!\nse refrescar nesse verão\n\nAr Condicionado AIWA 12.000 BTUs\n\nDe R$ 2.199 Por R$1.946\nhttps://link.amazon/B0hV9cI1A"
    assert encaminhar.processar({"text": post, "foto_loja_local": "/tmp/previa.jpg"}, automatico=True) == "postado"
    assert fotos[0][0].endswith("amazon_B0FYJ1RKKP.jpg")


def test_titulo_pula_chamada_em_minusculas():
    post = "TCHAU SUADEIRA!\nse refrescar nesse verão\n\nAr Condicionado AIWA 12.000 BTUs\nDe R$ 2.199 Por R$1.946"
    assert encaminhar.titulo_do_texto(post) == "Ar Condicionado AIWA 12.000 BTUs"
    assert encaminhar.titulo_do_texto("iPhone Air 256GB\nPor R$ 5.414") == "iPhone Air 256GB"


def test_sem_foto_nao_posta_e_avisa_o_dono_quando_se_repete(bot, monkeypatch):
    """Post só com texto é contra as regras; várias faltas na mesma hora viram um aviso (dono, 29/12/2026)."""
    n = {"i": 0}

    def sem_foto(url):
        n["i"] += 1
        return {"fonte": "mercadolivre", "id": f"ml:{n['i']}", "titulo": "Fone", "foto": None, "preco": 148.0,
                "preco_original": None, "link_afiliado": "https://meli.la/x"}
    monkeypatch.setitem(encaminhar.CONVERSORES, "mercadolivre", sem_foto)
    for _ in range(2):
        assert encaminhar.processar({"text": POST_ML}, automatico=True) == "sem foto: não postei"
    assert bot["canal"] == [] and bot["avisos"] == []
    for _ in range(3):
        encaminhar.processar({"text": POST_ML}, automatico=True)
    assert bot["canal"] == [] and len(bot["avisos"]) == 1 and "falta de foto" in bot["avisos"][0]


def test_canal_nunca_recebe_so_texto(monkeypatch):
    monkeypatch.setattr(tb, "_chamar", lambda metodo, dados, arquivos=None: pytest.fail(metodo))
    with pytest.raises(tb.SemFoto):
        tb.publicar_texto_canal("@canal", "Oferta", [None])
