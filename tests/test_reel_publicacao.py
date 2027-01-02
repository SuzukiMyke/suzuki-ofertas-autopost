"""Reel pronto: só publica aprovado, com link existente e preço igual ao do vídeo."""
from datetime import datetime

import aprovar_e_publicar as ap
import automacao
import postar_reel


def _ag():
    return {"id": "2026-12-23-reel", "tipo": "reel", "status": "aprovado", "data_post": "2026-12-23T19:00:00",
            "link": "https://s.shopee.com.br/x", "preco": 22.99, "url_video": "https://x/v.mp4", "legenda": "l"}


def _preparar(monkeypatch, preco):
    avisos = []
    monkeypatch.setattr(postar_reel.shopee, "converter", lambda link: {"preco": preco})
    monkeypatch.setattr(ap.pl, "salvar_dados", lambda *a: None)
    monkeypatch.setattr(ap.tg, "avisar_dono", avisos.append)
    return avisos


def test_preco_igual_libera(monkeypatch):
    assert not _preparar(monkeypatch, 22.99)
    assert ap._liberar_reel(_ag(), datetime(2026, 12, 23, 19, 0))


def test_preco_diferente_nao_publica_e_avisa(monkeypatch):
    avisos = _preparar(monkeypatch, 26.99)
    ag = _ag()
    assert not ap._liberar_reel(ag, datetime(2026, 12, 23, 19, 0))
    assert ag["status"] == "falhou" and "26,99" in avisos[0]


def test_api_fora_tenta_de_novo_e_desiste_depois_de_2h(monkeypatch):
    avisos = _preparar(monkeypatch, 22.99)

    def cai(link):
        raise RuntimeError("System Error")
    monkeypatch.setattr(postar_reel.shopee, "converter", cai)
    ag = _ag()
    assert not ap._liberar_reel(ag, datetime(2026, 12, 23, 19, 5)) and ag["status"] == "aprovado" and not avisos
    assert not ap._liberar_reel(ag, datetime(2026, 12, 23, 21, 5)) and ag["status"] == "falhou" and avisos


def test_fila_so_aceita_previa_de_reel_com_id_valido():
    assert automacao.comando({"script": "reel", "args": ["--id", "2026-12-23-reel"]})[0] == "postar_reel.py"
    for ruim in (["--id", "../x"], ["--id"], ["--forcar"], ["--id", "2026-12-23-reel", "--agora"]):
        assert automacao.comando({"script": "reel", "args": ruim}) is None


def test_reel_cancelado_nao_volta(monkeypatch):
    monkeypatch.setattr(postar_reel.pl, "ler_dados", lambda *a, **k: {"status": "rejeitado"})
    assert "nada a fazer" in postar_reel.gerar("2026-12-23-reel")


def test_reel_ganha_a_trava_de_seguidor_na_primeira_linha():
    from postar_reel import com_trava
    nova = com_trava("Chuta quanto custa? 👀\nFone por R$ 22,99\nComenta QUERO que eu mando o link 📩\nPreço sujeito a alteração")
    assert nova == "Segue o perfil e comenta QUERO pra DM chegar 📩\n\nChuta quanto custa? 👀\nFone por R$ 22,99\nPreço sujeito a alteração"
    assert com_trava(nova) == nova
    assert com_trava("Três achados\nComenta QUERO + o número").startswith("Segue o perfil e comenta QUERO + o número pra DM chegar 📩")


def test_reel_publicado_manda_dm_com_botao_de_copiar(monkeypatch):
    enviados = []
    monkeypatch.setenv("TELEGRAM_DONO_CHAT_ID", "1")
    monkeypatch.setattr(postar_reel.shopee, "converter", lambda link: {"nome": "Suporte para notebook", "preco": 19.98})
    monkeypatch.setattr(ap.tg, "_chamar", lambda metodo, dados, arquivos=None: enviados.append(dados))
    ap._enviar_dm({"link": "https://s.shopee.com.br/abc"})
    assert "https://s.shopee.com.br/abc" in enviados[0]["text"]
    assert "copy_text" in enviados[0]["reply_markup"]


def test_dm_do_reel_sai_mesmo_sem_nome(monkeypatch):
    enviados = []
    def cai(link):
        raise RuntimeError("api fora")
    monkeypatch.setattr(postar_reel.shopee, "converter", cai)
    monkeypatch.setattr(ap.tg, "enviar_dm_reel", enviados.append)
    ap._enviar_dm({"link": "https://s.shopee.com.br/abc"})
    assert enviados == [{"nome": "produto do Reel", "link_afiliado": "https://s.shopee.com.br/abc"}]


def test_dm_do_reel_com_nome_comprido_ainda_tem_botao(monkeypatch):
    enviados = []
    monkeypatch.setenv("TELEGRAM_DONO_CHAT_ID", "1")
    monkeypatch.setattr(ap.tg, "_chamar", lambda metodo, dados, arquivos=None: enviados.append(dados))
    ap.tg.enviar_dm_reel({"nome": "Supercalifragilistico " * 15, "link_afiliado": "https://s.shopee.com.br/abc"})
    assert "copy_text" in enviados[0]["reply_markup"]


def _pagina_ml(preco):
    return f'<meta property="og:title" content="Copo Térmico 1,2l - R$ {preco}"><meta property="og:image" content="https://x/a.jpg">'


def test_reel_do_mercado_livre_confere_o_preco_na_pagina_do_link(monkeypatch):
    def nao(link):
        raise AssertionError("link do Mercado Livre não vai para a Shopee")
    monkeypatch.setattr(postar_reel.shopee, "converter", nao)
    monkeypatch.setattr(postar_reel.mercadolivre, "_pagina", lambda url: _pagina_ml("48,99"))
    assert postar_reel.problema_de_preco("https://meli.la/abc", 48.99) is None
    assert "Mercado Livre agora é R$ 48,99" in postar_reel.problema_de_preco("https://meli.la/abc", 45.99)
    assert postar_reel.oferta_do_link("https://meli.la/abc")["nome"] == "Copo Térmico 1,2l"


def test_pagina_do_mercado_livre_sem_produto_nao_libera(monkeypatch):
    monkeypatch.setattr(postar_reel.mercadolivre, "_pagina", lambda url: "<html></html>")
    assert "sem nome/preço" in postar_reel.problema_de_preco("https://meli.la/abc", 48.99)


def _ag_legenda():
    return {**_ag(), "preco": 50.0, "legenda": "Copo por R$ 50,00", "legenda_modelo": "Copo por {preco}"}


def test_preco_so_na_legenda_usa_o_valor_do_momento(monkeypatch):
    for atual, texto in ((55.0, "Copo por R$ 55,00"), (41.9, "Copo por R$ 41,90")):
        assert not _preparar(monkeypatch, atual)
        ag = _ag_legenda()
        assert ap._liberar_reel(ag, datetime(2026, 12, 23, 19, 0))
        assert ag["legenda"] == texto


def test_preco_na_legenda_barra_alta_acima_de_10_por_cento_queda_absurda_e_produto_sem_preco(monkeypatch):
    for atual, trecho in ((55.5, "subiu mais de 10%"), (20.0, "menos da metade"), (None, "saiu da vitrine")):
        avisos = _preparar(monkeypatch, atual)
        ag = _ag_legenda()
        assert not ap._liberar_reel(ag, datetime(2026, 12, 23, 19, 0))
        assert ag["status"] == "falhou" and trecho in avisos[0]


def test_previa_mostra_o_preco_de_agora_e_guarda_o_modelo(monkeypatch):
    salvo, pedido = {}, []
    spec = {"data_post": "2027-01-06T19:00:00", "link": "https://s.shopee.com.br/x", "preco": 50.0, "legenda": "TV por {preco}"}
    monkeypatch.setattr(postar_reel.pl, "ler_dados", lambda c, *a, **k: spec if c.startswith("reels/") else None)
    monkeypatch.setattr(postar_reel.pl, "baixar_dados", lambda *a: "v.mp4")
    monkeypatch.setattr(postar_reel.pl, "url_publica", lambda c: "https://x/" + c)
    monkeypatch.setattr(postar_reel.pl, "salvar_dados", lambda d, m: salvo.update(d))
    monkeypatch.setattr(postar_reel.instagram, "testar_reel", lambda *a: None)
    monkeypatch.setattr(postar_reel.tg, "pedir_aprovacao_reel", lambda *a: pedido.append(a))
    monkeypatch.setattr(postar_reel.shopee, "converter", lambda link: {"preco": 1234.5})
    assert "preço e vídeo ok" in postar_reel.gerar("2027-01-06-reel")
    ag = next(iter(salvo.values()))
    assert "R$ 1.234,50" in ag["legenda"] and "{preco}" in ag["legenda_modelo"] and ag["preco"] == 1234.5
    assert "{preco}" not in pedido[0][3]
