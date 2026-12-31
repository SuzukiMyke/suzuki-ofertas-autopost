import pytest

import trocar_chave_instagram as tc


def test_troca_so_a_linha_da_chave():
    antes = 'A="1"\nINSTAGRAM_TOKEN="velha"\nINSTAGRAM_USER_ID="9"\n'
    assert tc.trocar(antes, "nova") == 'A="1"\nINSTAGRAM_TOKEN="nova"\nINSTAGRAM_USER_ID="9"\n'
    with pytest.raises(SystemExit):
        tc.trocar('A="1"\n', "nova")


def test_recusa_chave_sem_permissao(monkeypatch):
    monkeypatch.setattr(tc, "consultar", lambda c, k, **p: {"data": [{"permission": "instagram_basic", "status": "granted"}]})
    assert "instagram_manage_comments" in tc.problema("x", "9")


def test_aceita_chave_completa_do_usuario_do_sistema(monkeypatch):
    def meta(caminho, chave, **p):
        if caminho == "me/permissions":
            return {"data": [{"permission": n, "status": "granted"} for n in tc.NECESSARIAS]}
        if caminho == "me":
            return {"name": "X System User"}
        return {"data": [{"instagram_business_account": {"id": "9"}}]}
    monkeypatch.setattr(tc, "consultar", meta)
    assert tc.problema("x", "9") is None
