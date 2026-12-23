import postar_carrossel as pc
from ofertas import tema_ia

OFERTAS = [{"id": "a", "titulo": "Carregador Portátil Powerbank"}, {"id": "b", "titulo": "Mini Liquidificador Portátil + Cabo USB"},
           {"id": "c", "titulo": "Suporte Magnético para Telefone"}]


def test_claude_tira_o_que_nao_e_do_assunto(monkeypatch):
    monkeypatch.setattr(tema_ia, "_chamar", lambda prompt, entrada: '```json\n[{"n":1,"ok":true},{"n":2,"ok":false},{"n":3,"ok":true}]\n```')
    assert [o["id"] for o in tema_ia.do_tema(OFERTAS, "cat_celular")] == ["a", "c"]


def test_falha_do_claude_devolve_none(monkeypatch):
    for saida in (None, "Please run /login"):
        monkeypatch.setattr(tema_ia, "_chamar", lambda prompt, entrada, s=saida: s)
        assert tema_ia.do_tema(OFERTAS, "cat_celular") is None


def test_palavras_barram_os_itens_rejeitados_de_23_12():
    for tema, titulo in (("cat_celular", "Pistola de Massagem Muscular Recarregável USB"), ("cat_celular", "Mini Liquidificador Portátil + Cabo USB"),
                         ("cat_cozinha", "Canivete Aço Faca de Frutas Pesca Cozinha"), ("cat_cozinha", "Kit 3 Potes Herméticos Lavanderia Porta Sabão em Pó")):
        assert not pc.serve_ao_tema({"titulo": titulo}, pc.TEMAS[tema]), titulo


def test_todas_as_categorias_tem_assunto():
    assert set(tema_ia.ASSUNTOS) == set(pc.CATEGORIAS_ACHADOS)


def test_le_em_blocos_e_uma_falha_invalida_tudo(monkeypatch):
    muitas = [{"id": str(i), "titulo": f"Produto {i}"} for i in range(tema_ia.BLOCO + 5)]
    monkeypatch.setattr(tema_ia, "_chamar", lambda p, e: '[{"n":1,"ok":true}]')
    assert [o["id"] for o in tema_ia.do_tema(muitas, "cat_cozinha")] == ["0", str(tema_ia.BLOCO)]
    monkeypatch.setattr(tema_ia, "_chamar", lambda p, e: None if e.startswith("1. Produto 80") else "[]")
    assert tema_ia.do_tema(muitas, "cat_cozinha") is None


def test_sem_exigir_palavra_o_evita_continua_valendo():
    t = pc.TEMAS["cat_cozinha"]
    assert pc.serve_ao_tema({"titulo": "Mixer Elétrico Inox"}, t, exigir=False)
    assert not pc.serve_ao_tema({"titulo": "Canivete Inox"}, t, exigir=False)


def test_tenta_de_novo_quando_a_primeira_resposta_falha(monkeypatch):
    respostas = iter([None, '[{"n":1,"ok":true}]'])
    monkeypatch.setattr(tema_ia, "_chamar", lambda p, e: next(respostas))
    assert [o["id"] for o in tema_ia.do_tema(OFERTAS, "cat_celular")] == ["a"]
