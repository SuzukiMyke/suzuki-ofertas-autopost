from datetime import date

import postar_carrossel as pc
from ofertas import usos


def test_temas_do_dia_e_natal_ate_a_vespera():
    assert pc.tema_do_dia(date(2026, 12, 2)) == "ate30"            # quarta
    assert pc.tema_do_dia(date(2026, 12, 4)) == "combo200"         # sexta
    assert pc.tema_do_dia(date(2026, 12, 1)) == "natal50"          # terça, em dezembro: presentes de Natal (dono, 02/12/2026)
    assert pc.tema_do_dia(date(2026, 12, 2), turno="10h") == "natal100"   # o das 10h: presentes até R$ 100
    assert pc.tema_do_dia(date(2026, 12, 26)) is None and pc.tema_do_dia(date(2026, 12, 26), turno="10h") is None   # depois do Natal volta ao normal
    assert pc.tema_do_dia(date(2026, 11, 30)) is None and pc.tema_do_dia(date(2026, 11, 30), turno="10h") is None
    assert pc.tema_do_dia(date(2026, 12, 1), forcado="combo200") == "combo200" and pc.tema_do_dia(date(2026, 12, 1), forcado="xx") is None


def test_natal_palavra_e_legenda_de_presente():
    assert pc.palavra_do_post(date(2026, 12, 3), tema="natal50") == "PRESENTE"
    ofs = [{"id": "1", "titulo": "Caneca", "preco": 20.0, "loja": "Loja A"}]
    leg = pc.legenda_carrossel(ofs, "1 presentes de Natal até R$ 50", "PRESENTE", None, "natal50")
    assert "Ideias de presente de Natal: Loja A" in leg and "#presentedenatal" in leg and "#achadinhos" not in leg and "Comente PRESENTE" in leg


def test_combo_respeita_o_teto_somado_e_o_numero_de_produtos():
    ofs = [{"id": str(i), "preco": p} for i, p in enumerate([80, 70, 60, 50, 40, 30], 1)]
    r = pc.dentro_do_orcamento(ofs, 200, 8)
    assert sum(o["preco"] for o in r) <= 200 and [o["id"] for o in r] == ["1", "2", "4"]   # 80+70=150; o de 60 estoura (210): pula; 50 fecha em 200
    assert len(pc.dentro_do_orcamento(ofs, 1000, 4)) == 4


def test_legenda_com_para_que_serve_e_soma_do_combo():
    ofs = [{"id": "a", "titulo": "Mini Liquidificador Portátil", "loja": "Shopee", "fonte": "shopee", "uso": "para bater vitaminas e sucos", "preco": 40.5},
           {"id": "b", "titulo": "Escova Secadora", "loja": "Polishop", "fonte": "awin", "preco": 59.5}]
    leg = pc.legenda_carrossel(ofs, "2 achados que cabem em R$ 200", "OFERTA", total=100.0)
    assert " — para bater vitaminas e sucos" in leg and "Somando tudo: R$ 100,00" in leg and "Preço sujeito a alteração" in leg
    assert "2. " in leg and "Escova" in leg and "—" not in leg.split("2. ")[1].split("\n")[0]   # item sem frase fica só com o nome


def test_filtro_da_frase_barra_numero_exagero_e_texto_longo():
    assert usos.limpar("Para bater vitaminas e sucos.") == "para bater vitaminas e sucos"
    assert usos.limpar("-") is None and usos.limpar("") is None and usos.limpar(None) is None
    assert usos.limpar("para 500 ml de suco") is None                 # número: pode ser inventado
    assert usos.limpar("o melhor liquidificador") is None and usos.limpar("garantido para a pele") is None
    assert usos.limpar("uma frase muito longa que passa de oito palavras com folga total") is None


def test_para_que_serve_usa_so_json_valido_e_nao_quebra(monkeypatch):
    ofs = [{"id": "a", "titulo": "Mini Liquidificador"}, {"id": "b", "titulo": "Coisa estranha XYZ"}]
    class R: returncode = 0; stdout = 'Claro!\n["para bater vitaminas", "-"]'
    monkeypatch.setattr(usos.subprocess, "run", lambda *a, **k: R())
    assert usos.para_que_serve(ofs) == {"a": "para bater vitaminas"}
    R.stdout = '["só uma"]'                                            # tamanho errado: descarta tudo
    assert usos.para_que_serve(ofs) == {}
    monkeypatch.setattr(usos.subprocess, "run", lambda *a, **k: (_ for _ in ()).throw(OSError("sem claude")))
    assert usos.para_que_serve(ofs) == {}


def test_mesmo_tipo_pega_nomes_diferentes_do_mesmo_item():
    from ofertas.ranking import mesmo_tipo
    def o(t): return {"titulo": t}
    assert mesmo_tipo(o("Porta Ovos 4 Andares"), o("Suporte Organizador De Ovos"))
    assert mesmo_tipo(o("Gancho Adesivo para Parede"), o("Gancho Adesivo Parede"))
    assert mesmo_tipo(o("Suporte De Parede Controle Remoto"), o("Suportes Práticos De Controles"))
    assert not mesmo_tipo(o("Desentupidor Cano Cozinha Pia"), o("Luvas Eletrostáticas Pelos Pets"))
