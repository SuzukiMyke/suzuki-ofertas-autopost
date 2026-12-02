"""Vocabulário da marca (skill contexto-redes): 'achado' só para coisa barata (até R$ 100); acima disso, 'oferta'."""
from datetime import date

import contexto
import postar_carrossel as pc
from ofertas import usos


def _of(preco, i="a"):
    return {"id": i, "titulo": "Produto", "loja": "Shopee", "fonte": "shopee", "preco": preco}


def test_nenhum_titulo_chama_de_achado_um_conjunto_caro():
    for estilo, achado, oferta in pc.TITULOS:
        assert "achad" not in oferta.lower()        # a forma usada acima de R$ 100 nunca diz "achado"
        assert "{n}" in achado and "{n}" in oferta
    assert [t[2] for t in pc.TITULOS if t[0] == "pergunta"] == ["Qual dessas {n} ofertas você levaria?", "Você já viu esses {n} preços hoje?",
                                                                 "Qual dessas {n} ofertas você compraria?"]                  # concordância certa


def test_legenda_de_conjunto_caro_diz_ofertas_e_sem_hashtag_de_achadinho():
    caro = pc.legenda_carrossel([_of(80), _of(3100, "b")], "2 ofertas")
    assert "Ofertas de hoje:" in caro and "Achadinhos" not in caro and "#achadinhos" not in caro and "#ofertas" in caro
    barato = pc.legenda_carrossel([_of(30), _of(80, "b")], "2 achados")
    assert "Achadinhos e ofertas de hoje:" in barato and "#achadinhos" in barato


def test_palavra_achado_so_em_conjunto_barato():
    dia = next(d for d in (date(2026, 12, x) for x in range(1, 12)) if pc.palavra_do_post(d) == "ACHADO")
    assert pc.palavra_do_post(dia, barato=True) == "ACHADO" and pc.palavra_do_post(dia, barato=False) == "QUERO"


def test_frase_de_uso_nao_pode_falar_de_preco_nem_oferta():
    for ruim in ("para achadinhos de cozinha", "barato para sucos", "oferta para sucos", "com desconto para sucos", "economiza tempo no dia"):
        assert usos.limpar(ruim) is None, ruim
    assert usos.limpar("para bater vitaminas e sucos") == "para bater vitaminas e sucos"


def test_prompt_de_modelo_leva_o_bloco_de_contexto_da_skill():
    assert contexto.bloco().startswith("Você escreve para o Instagram @suzukiofertas") and '"achado" é coisa BARATA' in contexto.bloco()
    assert usos.PROMPT.startswith(contexto.bloco()) and "JSON" in usos.PROMPT
