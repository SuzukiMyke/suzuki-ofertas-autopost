"""Faixa de preço do mini-listão: o gancho não pode enganar (caso do celular de R$ 4.000 no meio de achados baratos)."""
import pytest

from reels import roteiro


def _o(i, preco):
    return {"id": str(i), "titulo": f"Produto {i}", "preco": preco}


def test_celular_no_meio_de_achados_baratos_e_recusado():
    ofs = [_o(1, 29.9), _o(2, 24.9), _o(3, 4189.0)]
    assert roteiro.problemas_listao(ofs)
    with pytest.raises(ValueError):
        roteiro.gancho(ofs)


def test_faixa_parecida_passa():
    ofs = [_o(1, 29.9), _o(2, 24.9), _o(3, 59.0)]
    assert roteiro.problemas_listao(ofs) == []
    assert roteiro.gancho(ofs) == "3 achados por menos de R$ 60"


def test_preco_muito_diferente_mesmo_barato_e_recusado():
    assert roteiro.problemas_listao([_o(1, 5.0), _o(2, 60.0), _o(3, 40.0)])   # 12x: o "por menos de R$ 70" enganaria


def test_escolher_listao_pula_o_caro_e_o_desparelhado():
    # ranqueadas: o celular vem primeiro; o escolhido tem de ser o trio barato e parecido
    cands = [_o("cel", 4189.0), _o("a", 29.9), _o("b", 8.0), _o("c", 24.9), _o("d", 31.0)]
    escolhidas = roteiro.escolher_listao(cands, 3)
    assert [o["id"] for o in escolhidas] == ["a", "b", "c"]    # ordem do ranking; R$ 29,90 / R$ 8 = 3,7x (<= 5x)
    assert roteiro.problemas_listao(escolhidas) == []


def test_sem_trio_possivel_devolve_vazio():
    assert roteiro.escolher_listao([_o(1, 4189.0), _o(2, 5.0), _o(3, 90.0)], 3) == []
