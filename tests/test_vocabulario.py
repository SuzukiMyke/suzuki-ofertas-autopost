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
        assert "{n}" not in achado and "{n}" not in oferta and not any(c.isdigit() for c in achado + oferta)   # título sem número (dono, 07/12/2026)
    assert [t[2] for t in pc.TITULOS if t[0] == "pergunta"] == ["Qual dessas ofertas você levaria?", "Você já viu esses preços hoje?",
                                                                 "Qual dessas ofertas você compraria?"]                  # concordância certa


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


def _o(i, preco, tipo=None):
    return {"id": f"x{i}", "titulo": f"Produto {tipo or i}", "preco": preco, "foto": "f", "fonte": "shopee"}


def _escolher_com(monkeypatch, precos, n=8):
    """Roda postar_carrossel.escolher sem rede, com candidatas de preços dados (sem tema)."""
    import postar_carrossel as pc
    cands = [_o(i, p) for i, p in enumerate(precos)]
    monkeypatch.setattr(pc, "_candidatas", lambda *a, **k: list(cands))
    monkeypatch.setattr(pc, "filtrar_fotos", lambda lista, f, **k: lista)
    monkeypatch.setattr(pc, "baixar_foto", lambda *a, **k: None)
    monkeypatch.setattr(pc, "tem_cenario", lambda f: True)
    monkeypatch.setattr(pc, "_outras_fontes", lambda *a, **k: [])
    monkeypatch.setattr(pc, "mesmo_tipo", lambda a, b: False)
    return pc.escolher(n, {}, [])


def test_carrossel_de_achados_nao_mistura_produto_caro(monkeypatch):
    # 9 baratos + 1 cadeira de R$ 427 bem ranqueada: o carrossel sai só com os baratos (caso do dono, 02/12/2026)
    escolhidas = _escolher_com(monkeypatch, [427.9, 8, 12, 25, 30, 45, 60, 80, 90, 99])
    assert len(escolhidas) == 8 and max(o["preco"] for o in escolhidas) <= 100


def test_sem_baratos_suficientes_fica_no_mesmo_patamar(monkeypatch):
    escolhidas = _escolher_com(monkeypatch, [20, 500, 450, 420, 400, 380, 360, 350, 340])
    precos = [o["preco"] for o in escolhidas]
    assert len(precos) == 8 and max(precos) / min(precos) <= 5     # nada de R$ 20 junto com R$ 500
