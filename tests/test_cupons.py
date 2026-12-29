"""Posts de cupom: lista do Mercado Livre, cupons da Shopee e aviso de cupom esgotado."""
from ofertas import cupons, encaminhar
from tests.test_encaminhar import _loja, _post, bot  # noqa: F401  (fixture)

LISTA_PEGUE = _post(
    "NOVOS CUPONS NO ML 🥳", "",
    "15% OFF acima de 150,  Limite de R$ 50 OFF", "Use o cupom:MELI7A ⚠️", "",
    "15% OFF acima de 159, Limite de R$ 30 OFF", "⚠️ Use o cupom: GMMELI", "",
    "Ative aqui e pesquise pelo produto desejado:", "https://mercadolivre.com/sec/2kSLLsM")
LISTA_NERD = _post(
    "🚨 Cupons Mercado Livre em Selecionados", "",
    "🏷 8% OFF acima de R$ 199, limite R$ 100 OFF: LARCONECTADO",
    '🔗 Válido na Lista, clique "mostrar mais": https://meli.la/1Y7YCUM', "",
    "🏷 25% OFF, limite R$ 500 OFF: VOLTAAQUI25",
    '🔗 Válido na Lista, clique "mostrar mais": https://meli.la/2gto4N5', "",
    "🚀 Mais grupos de ofertas e cupons: https://nerdofertas.com/t")
ESGOTADO = _post("PARABÉNS PRA QUEM APROVEITOU 👏", "", "❌ CUPOM MELIF6 ESGOTADO ❌", "", "🛎 Ative as notificações do grupo pra não perder os próximos")


def test_le_os_dois_formatos_de_lista_de_cupons():
    assert cupons.cupons_ml(LISTA_PEGUE) == [
        {"regra": "15% OFF acima de 150, Limite de R$ 50 OFF", "codigo": "MELI7A"},
        {"regra": "15% OFF acima de 159, Limite de R$ 30 OFF", "codigo": "GMMELI"}]
    assert [c["codigo"] for c in cupons.cupons_ml(LISTA_NERD)] == ["LARCONECTADO", "VOLTAAQUI25"]
    assert cupons.cupons_ml(LISTA_NERD)[0]["regra"] == "8% OFF acima de R$ 199, limite R$ 100 OFF"


def test_post_de_produto_ou_sem_codigo_nao_e_lista():
    assert cupons.cupons_ml(_post("🛍️ Fone", "De R$ 100", "Por R$ 50 no Pix", "🎟 CUPOM: ABCD12", "https://meli.la/x")) == []
    assert cupons.cupons_ml("CUPOM DE 20% OFF EM ENTREGAS FULL. Resgate agora no app") == []


def test_texto_da_lista_igual_ao_do_dono_e_so_com_o_link_dele():
    t = cupons.texto_lista_ml(cupons.cupons_ml(LISTA_NERD))
    assert t == ("🚨 Cupons Mercado Livre em Selecionados\n\n🏷 8% OFF acima de R$ 199, limite R$ 100 OFF: LARCONECTADO\n\n"
                 "🏷 25% OFF, limite R$ 500 OFF: VOLTAAQUI25\n\nAtive no link abaixo > menu cupons > inserir código\n"
                 "https://mercadolivre.com/sec/2mcy6vv")
    assert "meli.la" not in t and "nerdofertas" not in t
    assert cupons.texto_lista_ml(cupons.cupons_ml(LISTA_NERD)[:1]).startswith("🚨 Cupom Mercado Livre em Selecionados")


def test_lista_vira_post_com_a_imagem_e_o_link_do_dono_e_nao_repete(bot, monkeypatch, tmp_path):
    monkeypatch.setenv("CUPONS_ARQ", str(tmp_path / "cupons.json"))
    assert encaminhar.processar({"text": LISTA_NERD}, automatico=True) == "cupons postados"
    canal, texto, foto = bot["canal"][0]
    assert foto == [str(cupons.IMAGEM_ML)] and cupons.IMAGEM_ML.is_file()
    assert "https://mercadolivre.com/sec/2mcy6vv" in texto and "meli.la" not in texto
    assert encaminhar.processar({"text": LISTA_NERD}, automatico=True) == "cupons repetidos"   # outro canal, mesmos cupons
    assert len(bot["canal"]) == 1
    mais_um = _post("NOVOS CUPONS", "10% OFF acima de R$ 99: NOVOCUPOM1", "8% OFF acima de R$ 199: LARCONECTADO", "https://meli.la/z")
    assert encaminhar.processar({"text": mais_um}, automatico=True) == "cupons postados"
    assert "NOVOCUPOM1" in bot["canal"][1][1] and "LARCONECTADO" not in bot["canal"][1][1]


def test_le_codigo_de_cupom_esgotado_sem_confundir_com_a_palavra():
    assert cupons.codigos_esgotados(ESGOTADO) == ["MELIF6"]
    assert cupons.codigos_esgotados("❌ CUPOM WJMELI ESGOTADO ❌") == ["WJMELI"]
    assert cupons.codigos_esgotados(_post("ACABOU A BRIGA P/ ENCHER GARRAFAS", "Bebedouro Philco", "🔥 R$ 443 à vista")) == []


def test_esgotado_so_avisa_de_cupom_que_o_canal_postou_sem_mencionar_o_post(bot, monkeypatch, tmp_path):
    monkeypatch.setenv("CUPONS_ARQ", str(tmp_path / "cupons.json"))
    respostas = []
    original = encaminhar.tg.publicar_texto_canal
    monkeypatch.setattr(encaminhar.tg, "publicar_texto_canal",
                        lambda canal, texto, foto=None, responder_a=None: respostas.append(responder_a) or original(canal, texto, foto))
    assert encaminhar.processar({"text": ESGOTADO}, automatico=True) == "esgotado de cupom que não postamos (MELIF6: nunca postado)"
    assert bot["canal"] == []
    cupons.registrar(["MELIF6"], 9)   # o canal tinha postado o cupom (mensagem 9)
    assert encaminhar.processar({"text": ESGOTADO}, automatico=True) == "esgotado avisado"
    assert respostas == [None] and "❌ CUPOM MELIF6 ESGOTADO ❌" in bot["canal"][0][1]
    assert encaminhar.processar({"text": ESGOTADO}, automatico=True) == "esgotado de cupom que não postamos (MELIF6: aviso repetido)"   # só avisa uma vez
    assert len(bot["canal"]) == 1


def test_produto_do_ml_com_cupom_guarda_o_post_para_avisar_esgotado(bot, monkeypatch, tmp_path):
    monkeypatch.setenv("CUPONS_ARQ", str(tmp_path / "cupons.json"))
    _loja(monkeypatch, 573.0)
    post = _post("Quadriciclo", "De R$ 2.500 por R$ 573 no Pix", "Use o código MUNDOINFANTIL", "https://meli.la/x")
    assert encaminhar.processar({"text": post}) == "postado"
    assert cupons.postagem_do_cupom("MUNDOINFANTIL")["msg_id"] == 9


def test_cupons_da_shopee_viram_os_links_de_resgate_do_dono(bot, monkeypatch, tmp_path):
    monkeypatch.setenv("CUPONS_ARQ", str(tmp_path / "cupons.json"))
    monkeypatch.setattr(encaminhar, "cadeia", lambda u: [u, "https://shopee.com.br/m/cupom-de-desconto?utm_source=outro"])
    post = _post("CUPONS SHOPEE RENOVADOS 🥳", "", "⚠️ Resgate os cupons aqui:", "https://s.shopee.com.br/8AY7Ii3z04", "",
                 "5% OFF acima de R$1mil Limite de R$100", "https://s.shopee.com.br/60TcikpQPh")
    assert encaminhar.processar({"text": post}, automatico=True) == "cupons da Shopee postados"
    texto = bot["canal"][0][1]
    assert texto.startswith("🏷️ Cupons Shopee renovados\n5% OFF acima de R$1mil Limite de R$100")
    assert "https://s.shopee.com.br/7puBpCvenu" in texto and "https://s.shopee.com.br/9pgI6u5PzR" in texto
    assert "8AY7Ii3z04" not in texto and "60TcikpQPh" not in texto
    assert encaminhar.processar({"text": post}, automatico=True) == "cupons da Shopee repetidos"


def test_produto_da_shopee_ganha_as_linhas_de_resgate_do_dono():
    o = {"fonte": "shopee", "titulo": "Piscina 3000 L", "preco": 266.0, "preco_original": None, "link_afiliado": "https://s.shopee.com.br/NOSSO"}
    assert encaminhar.texto_canal(o) == (
        "🛍️ Piscina 3000 L\n\nPor R$ 266,00\n\n🏷️ Resgate todos os cupons disponíveis antes de comprar:\n"
        "https://s.shopee.com.br/7puBpCvenu\nhttps://s.shopee.com.br/9pgI6u5PzR\n\n🛒 Aproveite a oferta:\nhttps://s.shopee.com.br/NOSSO")


def _post_cupom_shopee(monkeypatch, tmp_path):
    monkeypatch.setenv("CUPONS_ARQ", str(tmp_path / "cupons.json"))
    monkeypatch.setattr(encaminhar, "cadeia", lambda u: [u, "https://shopee.com.br/m/cupom-de-desconto"])
    foto = tmp_path / "resgate.jpg"
    foto.write_bytes(b"jpg")
    return foto, _post("CUPONS SHOPEE RENOVADOS 🥳", "", "Resgate aqui:", "https://s.shopee.com.br/8AY7Ii3z04")


def test_cupons_da_shopee_usam_sempre_a_arte_do_dono(bot, monkeypatch, tmp_path):
    foto, post = _post_cupom_shopee(monkeypatch, tmp_path)   # o post de origem tem imagem, que não é usada
    assert encaminhar.processar({"text": post, "foto_local": str(foto)}, automatico=True) == "cupons da Shopee postados"
    assert bot["canal"][0][2] == [str(cupons.IMAGEM_SHOPEE)] and cupons.IMAGEM_SHOPEE.is_file()


def test_lista_de_cupom_de_outra_loja_nao_vira_post_do_mercado_livre():
    magalu = _post("🔥 Cupons Magalu", "", "🏷 R$ 100 OFF em R$ 1.000: INFLU100", "🔗 Lista: https://magazinevoce.com.br/x")
    assert cupons.cupons_ml(magalu) == []


def test_esgotado_usa_a_imagem_do_post_de_origem_quando_nao_tem_logo(bot, monkeypatch, tmp_path):
    monkeypatch.setenv("CUPONS_ARQ", str(tmp_path / "cupons.json"))
    cupons.registrar(["MELIF6"], 9, "shopee")   # fora do ML vale a imagem do aviso
    foto = tmp_path / "esgotou.jpg"
    foto.write_bytes(b"jpg")
    monkeypatch.setattr(encaminhar.imagem_post, "limpa", lambda arq: True)
    enviados = []
    monkeypatch.setattr(encaminhar.tg, "publicar_texto_canal",
                        lambda canal, texto, foto=None, responder_a=None: enviados.append((foto, responder_a)) or {"message_id": 1})
    assert encaminhar.processar({"text": ESGOTADO, "foto_local": str(foto)}, automatico=True) == "esgotado avisado"
    assert enviados[0][0][0] == str(foto) and enviados[0][1] is None


def test_esgotado_do_ml_usa_a_arte_do_dono_e_de_outra_loja_nao(bot, monkeypatch, tmp_path):
    monkeypatch.setenv("CUPONS_ARQ", str(tmp_path / "cupons.json"))
    cupons.registrar(["BOASFESTAS"], 7, "mercadolivre")
    assert encaminhar.processar({"text": "❌ CUPOM BOASFESTAS ESGOTADO ❌"}, automatico=True) == "esgotado avisado"
    assert bot["canal"][0][2] == [str(cupons.IMAGEM_ML_ESGOTADO)] and cupons.IMAGEM_ML_ESGOTADO.is_file()
    cupons.registrar(["VENTILAR10"], 8, "shopee")
    # outra loja sem imagem aproveitável: não sai post só com texto (dono, 29/12/2026); o dono é avisado
    assert encaminhar.processar({"text": "❌ CUPOM VENTILAR10 ESGOTADO ❌"}, automatico=True) == "esgotado sem imagem: não postei"
    assert len(bot["canal"]) == 1 and "VENTILAR10" in bot["avisos"][-1]


def test_dois_avisos_de_esgotado_viram_um_post_so(bot, monkeypatch, tmp_path):
    monkeypatch.setenv("CUPONS_ARQ", str(tmp_path / "cupons.json"))
    original = encaminhar.tg.publicar_texto_canal
    monkeypatch.setattr(encaminhar.tg, "publicar_texto_canal", lambda canal, texto, foto=None, responder_a=None: original(canal, texto, foto))
    cupons.registrar(["4UMELI"], 7)
    cupons.registrar(["MELIB5"], 9)
    r = encaminhar.avisar_esgotados([{"text": "❌ CUPOM 4UMELI ESGOTADO ❌"}, {"text": "❌ CUPOM MELIB5 ESGOTADO ❌"}])
    assert r == "esgotado avisado" and len(bot["canal"]) == 1
    assert "❌ CUPONS 4UMELI e MELIB5 ESGOTADOS ❌" in bot["canal"][0][1]
    assert cupons.postagem_do_cupom("4UMELI") is None and cupons.postagem_do_cupom("MELIB5") is None


def test_depois_do_aviso_de_esgotado_posts_com_esse_cupom_sao_recusados(bot, monkeypatch, tmp_path):
    monkeypatch.setenv("CUPONS_ARQ", str(tmp_path / "cupons.json"))
    _loja(monkeypatch, 573.0)
    produto = _post("Quadriciclo", "De R$ 2.500 por R$ 573 no Pix", "Use o cupom MELIF6", "https://meli.la/x")
    assert encaminhar.processar({"text": ESGOTADO}, automatico=True) == "esgotado de cupom que não postamos (MELIF6: nunca postado)"   # canal nunca postou o cupom
    assert encaminhar.processar({"text": produto}, automatico=True) == "cupom esgotado (MELIF6): ignorado"
    assert bot["canal"] == []
    outro = _post("Quadriciclo", "De R$ 2.500 por R$ 573 no Pix", "Use o cupom OUTRO20", "https://meli.la/x")
    assert encaminhar.processar({"text": outro}, automatico=True) != "cupom esgotado (OUTRO20): ignorado"


def test_cupom_esgotado_volta_a_valer_depois_de_24h(bot, monkeypatch, tmp_path):
    monkeypatch.setenv("CUPONS_ARQ", str(tmp_path / "cupons.json"))
    cupons.marcar_esgotado("MELIF6", mesmo_sem_post=True)
    assert cupons.esgotados_no_texto("Use o cupom MELIF6") == ["MELIF6"]
    antes = cupons.time.time
    monkeypatch.setattr(cupons.time, "time", lambda: antes() + 25 * 3600)
    assert cupons.esgotados_no_texto("Use o cupom MELIF6") == []
