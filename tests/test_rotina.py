from datetime import datetime

import pipeline as pl
from artes.estilos import nome_exibicao

AG = {"url_imagem": "https://x/a.jpg", "data_post": "2026-11-30T12:00:00",
      "legenda": "Gancho\n#publi | link de afiliado: https://s.shopee.com.br/x"}


def atual(preco, desc=30.0):
    return {"preco": preco, "desconto_pct": desc}


def test_decidir_tolerancia_5pct():
    assert pl.decidir(100, atual(104.9))[0] == "manter"
    assert pl.decidir(100, atual(95.0))[0] == "manter"     # exatamente 5%
    assert pl.decidir(100, atual(106))[0] == "refazer"
    assert pl.decidir(100, atual(90))[0] == "refazer"      # caiu mais de 5%: arte com o preço novo


def test_decidir_cancela():
    assert pl.decidir(100, None)[0] == "cancelar"
    assert pl.decidir(100, atual(130, desc=3))[0] == "cancelar"  # subiu e deixou de ser oferta


def test_so_publica_aprovado_e_na_hora():
    ag = dict(AG, status="aprovado")
    assert not pl.deve_publicar(ag, datetime(2026, 11, 30, 11, 59))        # antes da hora
    assert pl.deve_publicar(ag, datetime(2026, 11, 30, 12, 0))
    assert pl.deve_publicar(ag, datetime(2026, 11, 30, 13, 0))             # aprovou tarde: sai assim que der
    for st in ("aguardando", "rejeitado", "cancelado", "publicado", "falhou"):
        assert not pl.deve_publicar(dict(AG, status=st), datetime(2026, 11, 30, 13, 0))


def test_hora_do_post_12h():
    assert pl.data_do_post(datetime(2026, 11, 29, 21, 0)) == datetime(2026, 11, 30, 12, 0)
    assert pl.data_do_post(datetime(2026, 11, 29, 8, 0)) == datetime(2026, 11, 29, 12, 0)
    assert pl.data_do_post(datetime(2026, 11, 29, 11, 30)) == datetime(2026, 11, 30, 12, 0)  # sem tempo de aprovar


def test_nome_sem_contagem_no_comeco():
    o = {"id": "shopee:0", "titulo": "40 Peças / 46 Peças Jogo De Chave Catraca Caixa De Ferramentas"}
    assert nome_exibicao(o) == "Jogo De Chave Catraca"


def test_nao_repete_produto_parecido():
    from datetime import date
    novo = {"titulo": "40 Peças / 46 Peças Jogo De Chave Catraca Caixa De Ferramentas"}
    rec = [{"dia": "2026-11-28", "titulo": "Jogo De Chave Catraca 46 Peças Reparo De Carros"}]
    assert pl.parecido_recente(novo, rec, date(2026, 11, 29))
    assert not pl.parecido_recente(novo, rec, date(2026, 12, 10))                          # já passou a semana
    assert not pl.parecido_recente({"titulo": "Garrafa Térmica Inox 1 Litro"}, rec, date(2026, 11, 29))


def test_arte_destaque_formato_e_limite_do_gancho():
    import pytest
    from PIL import Image
    from artes.destaque import arte_destaque
    foto = Image.new("RGBA", (500, 300), (200, 40, 40, 255))
    o = {"id": "x", "titulo": "Produto Teste", "preco": 29.9, "preco_original": 59.9, "desconto_pct": 50.0}
    assert arte_destaque(o, foto, "Gancho curto?").size == (1080, 1350)
    with pytest.raises(ValueError):
        arte_destaque(o, foto, "um dois tres quatro cinco seis sete oito nove dez onze")


def test_tem_cenario_separa_fundo_liso_de_foto_com_ambiente():
    from PIL import Image, ImageDraw
    from artes.original import arte_original, tem_cenario
    liso = Image.new("RGB", (800, 800), (250, 250, 250))
    cena = Image.new("RGB", (800, 800))
    d = ImageDraw.Draw(cena)
    for y in range(800):
        d.line([(0, y), (800, y)], fill=(40 + y // 8, 90, 200 - y // 6))
    for x in range(0, 800, 100):
        d.rectangle([x, 0, x + 50, 800], fill=(200, 160, 90))
    assert not tem_cenario(liso) and tem_cenario(cena)
    o = {"preco": 95.99, "desconto_pct": 68.0}
    assert arte_original(o, cena).size == (1080, 1350) and arte_original(o, cena, "story").size == (1080, 1920)


def test_carrossel_lâminas_legenda_e_resumo():
    from PIL import Image, ImageDraw
    import postar_carrossel as pc
    from artes.carrossel import resumo, slide_capa, slide_final, slide_produto
    cena = Image.new("RGB", (800, 800))
    d = ImageDraw.Draw(cena)
    for x in range(0, 800, 80):
        d.rectangle([x, 0, x + 40, 800], fill=(40 + x // 4, 100, 180))
    o = {"id": "x", "titulo": "Garrafa Térmica Inox 1 Litro", "preco": 31.99, "preco_original": 69.54, "desconto_pct": 54.0,
         "link_afiliado": "https://s.shopee.com.br/abc"}
    lam = [slide_capa(o, cena, "3 achadinhos", 3), slide_produto(o, cena, 2, 3), slide_final()]
    assert all(im.size == (1080, 1350) for im in lam)
    assert resumo(lam, colunas=3).width > 3 * 300
    leg = pc.legenda_carrossel([o, o, o], "3 achadinhos com preço bom hoje")
    assert "Comente QUERO" in leg and "#publi" not in leg and o["link_afiliado"] not in leg and "Preço sujeito a alteração" in leg


def test_foto_quase_toda_branca_com_icones_na_borda_conta_como_fundo_liso():
    from PIL import Image, ImageDraw
    from artes.original import tem_cenario
    f = Image.new("RGB", (800, 800), (255, 255, 255))
    d = ImageDraw.Draw(f)
    for x in range(0, 800, 120):   # ícones coloridos na borda de baixo (como a bomba de ar com moto e bicicleta)
        d.rectangle([x, 700, x + 70, 790], fill=(200, 40, 40))
    d.rectangle([250, 100, 550, 600], fill=(30, 30, 30))  # o produto
    assert not tem_cenario(f)


def test_id_do_carrossel_permite_varios_no_mesmo_dia():
    import postar_carrossel as pc
    assert pc.id_do_post("2026-11-30") == "2026-11-30-carrossel"
    assert pc.id_do_post("2026-11-30", "12h") == "2026-11-30-carrossel-12h"


def test_titulos_do_teste_e_legenda_com_salvar_e_aviso():
    import postar_carrossel as pc
    assert {t[0] for t in pc.TITULOS} == {"pergunta", "afirmacao"} and all("{n}" not in t[1] and "{n}" not in t[2] for t in pc.TITULOS)
    ofertas = [{"id": "a", "titulo": "Fone Bluetooth Sem Fio", "loja": "Shopee", "fonte": "shopee"},
               {"id": "b", "titulo": "Tênis Corrida Azul", "loja": "adidas BR", "fonte": "awin"}]
    leg = pc.legenda_carrossel(ofertas, "Qual desses 2 achados você levaria?")
    assert "Preço sujeito a alteração" in leg and "Salve este post" in leg and "Comente QUERO" in leg
    assert "Achadinhos e ofertas de hoje: Shopee, adidas." in leg and "#shopee" not in leg


def test_palavra_do_dia_em_rodizio_e_aparece_na_legenda_e_no_slide():
    from datetime import date
    import postar_carrossel as pc
    from artes.carrossel import slide_final
    assert set(pc.PALAVRAS) >= {"QUERO", "OFERTA"} and all(p.isalpha() and p.isupper() and p.isascii() for p in pc.PALAVRAS)
    dias = [pc.palavra_do_post(date(2026, 12, d)) for d in range(1, 11)]
    assert set(dias) == set(pc.PALAVRAS)                                             # em 10 dias passam todas
    assert all(a != b for a, b in zip(dias, dias[1:]))                                # nunca repete em dias seguidos
    d = date(2026, 12, 1)
    assert pc.palavra_do_post(d, "10h") != pc.palavra_do_post(d)                      # 10h e 18h do mesmo dia diferem
    leg = pc.legenda_carrossel([{"id": "a", "titulo": "Fone", "loja": "Shopee", "fonte": "shopee"}], "Título", "OFERTA")
    assert "Comente OFERTA" in leg and "Comente QUERO" not in leg
    assert slide_final("OFERTA").size == (1080, 1350)
