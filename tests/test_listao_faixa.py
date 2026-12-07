"""Patamar de preço do mini-listão: o gancho não pode enganar (caso do celular de R$ 4.000 no meio de achados baratos)
e o tema nasce do que conseguimos, sempre no mesmo patamar (decisão do dono, 02/12/2026)."""
import re

import pytest

from reels import roteiro


def _o(i, preco):
    return {"id": str(i), "titulo": f"Produto {i}", "preco": preco}


def test_celular_no_meio_de_achados_baratos_e_recusado():
    ofs = [_o(1, 29.9), _o(2, 24.9), _o(3, 4189.0)]
    assert roteiro.problemas_listao(ofs)
    with pytest.raises(ValueError):
        roteiro.gancho(ofs)


def test_barato_vira_achados_do_dia_sem_numero():
    ofs = [_o(1, 29.9), _o(2, 24.9), _o(3, 59.0)]
    assert roteiro.problemas_listao(ofs) == []
    assert roteiro.gancho(ofs, 0) == "Achados do dia"


def test_caro_do_mesmo_patamar_vira_ofertas_do_dia():
    assert roteiro.gancho([_o(1, 1000.0), _o(2, 1000.0), _o(3, 1000.0)], 0) == "Ofertas do dia"
    assert roteiro.gancho([_o(1, 900.0), _o(2, 750.0), _o(3, 620.0)], 0) == "Ofertas do dia"


def test_capa_nunca_tem_numero_nem_melhores():
    barato, caro = [_o(1, 20.0), _o(2, 40.0), _o(3, 60.0)], [_o(1, 900.0), _o(2, 750.0), _o(3, 620.0)]
    titulos = {roteiro.gancho(o, v) for o in (barato, caro) for v in range(6)}
    assert len(titulos) == 6                                                   # 3 variações para cada palavra
    assert not any(re.search(r"\d|R\$|melhor", t, re.I) for t in titulos)
    assert roteiro.gancho(barato) in roteiro.TITULOS_ACHADOS and roteiro.gancho(caro) in roteiro.TITULOS_OFERTAS


def test_preco_de_patamares_diferentes_e_recusado_mesmo_barato():
    assert roteiro.problemas_listao([_o(1, 5.0), _o(2, 60.0), _o(3, 40.0)])      # 12x
    assert roteiro.problemas_listao([_o(1, 50.0), _o(2, 60.0), _o(3, 1000.0)])   # 3 baratos + 1 caro "para fechar o valor"


def test_teto_redondo_sempre_acima():
    assert roteiro.teto_redondo([60.0]) == 70 and roteiro.teto_redondo([9.9]) == 10
    assert roteiro.teto_redondo([3000.0]) == 3100 and roteiro.teto_redondo([4189.0]) == 4200


def test_escolher_cria_o_tema_do_patamar_mais_barato_possivel():
    # o celular vem primeiro no ranking, mas os baratos formam o trio ("até R$ 30")
    cands = [_o("cel", 4189.0), _o("a", 29.9), _o("b", 8.0), _o("c", 24.9), _o("d", 31.0)]
    escolhidas = roteiro.escolher_listao(cands, 3)
    assert [o["id"] for o in escolhidas] == ["a", "b", "c"]
    assert roteiro.problemas_listao(escolhidas) == []


def test_sem_barato_sobe_de_patamar_com_produtos_parecidos():
    cands = [_o("x", 900.0), _o("y", 20.0), _o("z", 750.0), _o("w", 620.0), _o("v", 4000.0)]
    escolhidas = roteiro.escolher_listao(cands, 3)
    assert sorted(o["id"] for o in escolhidas) == ["w", "x", "z"]       # patamar "até R$ 1.000"; o de R$ 20 e o de R$ 4.000 ficam de fora
    assert roteiro.gancho(escolhidas, 0) == "Ofertas do dia"


def test_sem_trio_possivel_devolve_vazio():
    assert roteiro.escolher_listao([_o(1, 4189.0), _o(2, 5.0), _o(3, 90.0)], 3) == []


def test_achados_so_para_coisa_barata():
    assert roteiro.substantivo([10.0, 50.0, 99.9]) == "achados" and roteiro.substantivo([60.0, 120.0]) == "ofertas"
    assert "achados" in roteiro.gancho([_o(1, 20.0), _o(2, 40.0), _o(3, 60.0)], 0).lower()
    assert "achados" not in roteiro.gancho([_o(1, 600.0), _o(2, 700.0), _o(3, 900.0)], 0).lower()
