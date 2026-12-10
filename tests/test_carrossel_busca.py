"""Busca por categoria do carrossel: a Shopee falha com 'System Error 10000' em boa parte das chamadas (07/12/2026)."""
import pytest

import postar_carrossel as pc


@pytest.fixture(autouse=True)
def _sem_espera(monkeypatch):
    monkeypatch.setattr(pc.time, "sleep", lambda s: None)
    pc.FALHAS.clear()


def _shopee(monkeypatch, falhas_antes_de_dar_certo: int):
    chamadas = []

    def fake(keyword=None, paginas=2, limite=50, sort_type=2):
        if keyword is None:
            return []
        chamadas.append(keyword)
        if len(chamadas) <= falhas_antes_de_dar_certo:
            raise RuntimeError("Shopee API: [{'message': 'error [10000]: System Error'}]")
        return []
    monkeypatch.setattr(pc.shopee, "buscar_ofertas", fake)
    return chamadas


def test_busca_tenta_de_novo_e_se_recupera_sem_aviso(monkeypatch):
    chamadas = _shopee(monkeypatch, falhas_antes_de_dar_certo=4)      # 3 tentativas não bastariam
    pc._candidatas(True, {}, [], None, 10, buscas=["garrafa térmica"])
    assert len(chamadas) == 5 and pc.FALHAS == []


def test_busca_que_nunca_responde_vira_falha_visivel(monkeypatch):
    chamadas = _shopee(monkeypatch, falhas_antes_de_dar_certo=99)
    pc._candidatas(True, {}, [], None, 10, buscas=["beleza"])
    assert len(chamadas) == pc.TENTATIVAS_BUSCA and pc.FALHAS == ["busca 'beleza' na Shopee"]


def test_aviso_so_aparece_quando_algo_ficou_de_fora():
    assert pc.aviso_da_geracao(8, 8, []) == ""
    assert pc.aviso_da_geracao(4, 8, []) == "Atenção, saiu com 4 de 8 produtos."
    assert pc.aviso_da_geracao(4, 8, ["busca 'beleza' na Shopee", "busca 'beleza' na Shopee", "fonte amazon (KeyError)"]) ==         "Atenção, saiu com 4 de 8 produtos | falhou: busca 'beleza' na Shopee; fonte amazon (KeyError)."
    assert pc.aviso_da_geracao(8, 8, ["fonte awin (RuntimeError)"]).startswith("Atenção, falhou: fonte awin")


def test_carrossel_que_ja_existe_nao_refaz_as_buscas(monkeypatch):
    monkeypatch.setattr(pc.pl, "ler_dados", lambda caminho, padrao=None: {"status": "aguardando"})
    monkeypatch.setattr(pc, "escolher", lambda *a, **k: pytest.fail("não deveria buscar ofertas: o carrossel já existe"))
    with pytest.raises(SystemExit) as e:
        pc.gerar()
    assert "Já existe carrossel" in str(e.value)


def test_prévia_ao_dono_leva_o_aviso_no_topo(monkeypatch, tmp_path):
    import telegram_bot as tg
    enviados = {}
    monkeypatch.setenv("TELEGRAM_DONO_CHAT_ID", "1")
    monkeypatch.setattr(tg, "_chamar", lambda metodo, dados, arquivos=None: enviados.update(dados) or {})
    img = tmp_path / "r.jpg"
    img.write_bytes(b"x")
    tg.pedir_aprovacao_carrossel("2026-12-08-carrossel-10h", img, "08/12 às 10:00", "Achados", "legenda", "Atenção, saiu com 4 de 8 produtos.")
    assert enviados["caption"].startswith("⚠️ Atenção, saiu com 4 de 8 produtos.")
    enviados.clear()
    tg.pedir_aprovacao_carrossel("2026-12-08-carrossel-10h", img, "08/12 às 10:00", "Achados", "legenda")
    assert enviados["caption"].startswith("🎠 Carrossel")


def test_fundo_liso_completa_o_carrossel_com_cenario_primeiro(monkeypatch):
    """Dono (07/12/2026): o carrossel saía com 4 a 6 produtos porque só 4 de 50 fotos da Shopee têm cenário. Fundo liso agora completa os 8, depois dos com cenário."""
    from PIL import Image
    palavras = ["alfa garrafa", "beta mochila", "gama luminaria", "delta tapete", "epsilon caneca", "zeta espelho", "eta relogio", "teta vassoura", "iota cortina", "kappa travesseiro"]
    ofertas = [{"id": f"s{i}", "titulo": p, "fonte": "shopee", "loja": "Shopee", "preco": 20.0 + i, "desconto_pct": 30,
                "comissao_pct": 5.0, "vendas": 10, "avaliacao": 4.8, "foto": f"http://x/{i}.jpg"} for i, p in enumerate(palavras)]
    monkeypatch.setattr(pc, "_candidatas", lambda *a, **k: list(ofertas))
    monkeypatch.setattr(pc, "_outras_fontes", lambda *a, **k: [])
    monkeypatch.setattr(pc, "filtrar_fotos", lambda lista, f, **k: list(lista))
    monkeypatch.setattr(pc, "baixar_foto", lambda url, cache: Image.new("RGB", (900, 900), "white"))
    com_cenario = {"http://x/7.jpg", "http://x/9.jpg"}
    monkeypatch.setattr(pc, "tem_cenario", lambda foto: False)
    monkeypatch.setattr(pc, "baixar_foto", lambda url, cache: url)
    monkeypatch.setattr(pc, "tem_cenario", lambda url: url in com_cenario)
    escolhidas = pc.escolher(8, {}, [])
    assert len(escolhidas) == 8
    assert {o["foto"] for o in escolhidas[:2]} == com_cenario          # com cenário primeiro; liso só completa


def test_menos_de_8_produtos_nao_vai_para_aprovacao_e_avisa_uma_vez(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(pc.pl, "ler_dados", lambda caminho, padrao=None: padrao)
    def poucos(*a, **k):                                                                         # relatório de 08/12: mínimo 5; aqui saiu com 3, depois de uma busca falhar
        pc.FALHAS.append("busca 'beleza' na Shopee")
        return [{"id": str(i)} for i in range(2)]
    monkeypatch.setattr(pc, "escolher", poucos)
    avisos = []
    monkeypatch.setattr(pc.tg, "avisar_dono", lambda t: avisos.append(t))
    monkeypatch.setattr(pc, "tema_do_dia", lambda *a, **k: None)
    for _ in range(2):                                                                            # o servidor tenta de novo a cada ciclo
        with pytest.raises(SystemExit) as e:
            pc.gerar()
        assert "mínimo 3" in str(e.value) and "2 ofertas" in str(e.value)
    assert len(avisos) == 1 and "2 produtos (mínimo 3)" in avisos[0] and "beleza" in avisos[0]    # avisou UMA vez, com o motivo


def test_o_minimo_acompanha_o_pedido_quando_ele_e_menor_que_8(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(pc.pl, "ler_dados", lambda caminho, padrao=None: padrao)
    monkeypatch.setattr(pc, "tema_do_dia", lambda *a, **k: None)
    monkeypatch.setattr(pc, "escolher", lambda *a, **k: [{"id": str(i)} for i in range(2)])
    avisos = []
    monkeypatch.setattr(pc.tg, "avisar_dono", lambda t: avisos.append(t))
    with pytest.raises(SystemExit) as e:
        pc.gerar(n=5)                                   # --produtos 5: o mínimo vira 5 (não exige 8 de quem pediu 5)
    assert "mínimo 3" in str(e.value) and "mínimo 3" in avisos[0]
