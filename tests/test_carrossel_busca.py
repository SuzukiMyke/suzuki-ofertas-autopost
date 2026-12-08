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
