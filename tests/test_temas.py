from datetime import date

import postar_carrossel as pc
from ofertas import usos


def test_calendario_de_temas():
    assert pc.tema_do_dia(date(2026, 12, 1)) is None               # terça: escolar ainda NÃO (só a partir de 20/12)
    assert pc.tema_do_dia(date(2026, 12, 3)) is None               # quinta
    assert pc.tema_do_dia(date(2026, 12, 8)) is None               # terça 08/12: escolar não entra em dezembro; réveillon só a partir do dia 10
    assert pc.tema_do_dia(date(2026, 12, 10)) == "reveillon"       # quinta 10/12: começa o réveillon
    assert pc.tema_do_dia(date(2026, 12, 22)) == "reveillon"       # terça depois do dia 15: réveillon
    assert pc.tema_do_dia(date(2026, 12, 24)) == "reveillon"       # quinta
    assert pc.tema_do_dia(date(2027, 1, 12)) == "escolar"          # janeiro
    assert pc.tema_do_dia(date(2026, 12, 2)) == "ate30"            # quarta
    assert pc.tema_do_dia(date(2026, 12, 4)) == "natal100"         # sexta de dezembro: presentes (semana ímpar: até R$ 100)
    assert pc.tema_do_dia(date(2026, 12, 11)) == "natal50"         # semana seguinte: até R$ 50
    assert pc.tema_do_dia(date(2026, 12, 4), turno="10h") is None            # esta sexta o das 10h fica livre (a decoração já saiu na quinta 03/12)
    assert pc.tema_do_dia(date(2026, 12, 11), turno="10h") == "natal_decor"   # a partir da semana que vem: sexta 10h = decoração de Natal
    assert pc.tema_do_dia(date(2026, 12, 3), turno="10h") is None  # nos outros dias o das 10h fica livre
    assert pc.tema_do_dia(date(2026, 12, 25)) == "reveillon"       # depois de 24/12 a sexta vira réveillon
    assert pc.tema_do_dia(date(2026, 12, 25), turno="10h") is None
    assert pc.tema_do_dia(date(2026, 11, 27)) == "combo200"
    assert pc.tema_do_dia(date(2026, 12, 5)) is None               # sábado: normal
    assert pc.tema_do_dia(date(2026, 12, 1), forcado="escolar") == "escolar" and pc.tema_do_dia(date(2026, 12, 1), forcado="xx") is None


def test_tabela_do_calendario_so_cita_temas_que_existem():
    for r in pc.CALENDARIO:
        assert r["turno"] in ("10h", "18h") and r["de"] <= r["ate"] and all(0 <= d <= 6 for d in r["dias"])
        for t in (r["tema"] if isinstance(r["tema"], tuple) else (r["tema"],)):
            assert t in pc.TEMAS, t
    assert pc.tema_do_dia(date(2026, 12, 18), turno="10h") == "natal_decor" and pc.tema_do_dia(date(2026, 12, 18)) == "natal100"
    assert pc.tema_do_dia(date(2026, 12, 29)) == "reveillon" and pc.tema_do_dia(date(2027, 1, 14)) == "escolar"
    assert pc.tema_do_dia(date(2026, 12, 7)) is None and pc.tema_do_dia(date(2026, 12, 6)) is None   # segunda e domingo: sem tema


def test_temas_sazonais_palavra_legenda_e_titulos_sem_achado():
    assert pc.palavra_do_post(date(2026, 12, 3), tema="natal50") == "PRESENTE"
    assert pc.palavra_do_post(date(2026, 12, 3), tema="escolar") == "ESCOLAR"
    ofs = [{"id": "1", "titulo": "Caneca", "preco": 20.0, "loja": "Loja A"}]
    leg = pc.legenda_carrossel(ofs, "Top 1 presentes de Natal", "PRESENTE", None, "natal50")
    assert "Ideias de presente de Natal: Loja A" in leg and "#presentedenatal" in leg and "#achadinhos" not in leg and "Comente PRESENTE" in leg
    leg2 = pc.legenda_carrossel(ofs, "Top 1 de material escolar", "ESCOLAR", None, "escolar")
    assert "Material escolar para a volta às aulas" in leg2 and "#materialescolar" in leg2 and "achad" not in leg2.lower()
    for nome in ("natal50", "natal100", "natal_decor", "reveillon", "escolar"):
        for kind, modelo, *_ in pc.TEMAS[nome]["titulos"]:
            assert kind in ("top", "ate", "frase", "foto") and "achad" not in modelo.lower()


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


def test_tema_escolar_recusa_ruido_da_busca():
    t = pc.TEMAS["escolar"]
    assert pc.serve_ao_tema({"titulo": "Caderno Universitário 10 Matérias"}, t)
    assert pc.serve_ao_tema({"titulo": "Mochila Escolar Infantil"}, t)
    assert not pc.serve_ao_tema({"titulo": "Lápis de Olho Preto Vivai"}, t)       # tem 'lápis', mas é maquiagem
    assert not pc.serve_ao_tema({"titulo": "Fone de Ouvido Bluetooth"}, t)
    assert not pc.serve_ao_tema({"titulo": "Placa Pix Display Mesa"}, t)
    assert not pc.serve_ao_tema({"titulo": "Saquinho de Organza 10x15"}, pc.TEMAS["natal50"])
    assert pc.serve_ao_tema({"titulo": "Caneca Cerâmica Vermelha"}, pc.TEMAS["natal50"])


def test_presente_de_verdade_e_decoracao_separados():
    n = pc.TEMAS["natal50"]
    bom = {"titulo": "Perfume Feminino 100ml", "avaliacao": 4.8, "vendas": 900}
    assert pc.serve_ao_tema(bom, n)
    for ruim in ("Kit 100 Saquinho Organza", "Roupas para Boneca 30cm", "Bota de Papai Noel Decoração", "Bebê Reborn Boneca Realista", "Ventilador Luminária Led"):
        assert not pc.serve_ao_tema({"titulo": ruim, "avaliacao": 4.9, "vendas": 900}, n), ruim
    assert not pc.serve_ao_tema({"titulo": "Caneca Cerâmica", "avaliacao": 4.2, "vendas": 900}, n)     # nota baixa
    assert not pc.serve_ao_tema({"titulo": "Caneca Cerâmica", "avaliacao": 4.8, "vendas": 10}, n)      # pouca venda
    d = pc.TEMAS["natal_decor"]
    assert pc.serve_ao_tema({"titulo": "Bota de Papai Noel Decoração de Natal", "avaliacao": 4.8, "vendas": 300}, d)
    assert not pc.serve_ao_tema({"titulo": "Caneca de Natal", "avaliacao": 4.8, "vendas": 300}, d)       # presente, não decoração


def test_fundo_da_capa_alterna_por_data_e_cai_para_o_que_existe():
    from datetime import date
    cfg = pc.TEMAS["natal_decor"]
    a, b = pc.fundo_do_dia(cfg, date(2026, 12, 11)), pc.fundo_do_dia(cfg, date(2026, 12, 12))
    assert a[0] != b[0]                                          # dias seguidos: fundos diferentes
    assert pc.fundo_do_dia({"fundos": [("nao/existe.jpg", None)]}, date(2026, 12, 11)) == (None, None)   # sem arquivo: cai na capa desenhada
