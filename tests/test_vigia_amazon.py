from ofertas import vigia_amazon as v


def _rodar(monkeypatch, tmp_path, resultados):
    monkeypatch.setenv("VIGIA_AMAZON_ARQ", str(tmp_path / "vigia.json"))
    monkeypatch.setenv("AMAZON_CURTO_PC_URL", "http://pc:8765")
    monkeypatch.setenv("AMAZON_CURTO_PC_TOKEN", "t")
    avisos, fila = [], list(resultados)
    monkeypatch.setattr(v, "_checar", lambda: fila.pop(0))
    saidas = [v.verificar(avisos.append, agora=1000.0 + 300 * i) for i in range(len(resultados))]
    return avisos, saidas


def test_duas_falhas_abrem_incidente_uma_vez_e_a_volta_avisa(monkeypatch, tmp_path):
    caiu = (False, "o PC não respondeu")
    avisos, saidas = _rodar(monkeypatch, tmp_path, [caiu, caiu, caiu, (True, ""), (True, "")])
    assert saidas == [None, "incidente", None, "recuperado", None]
    assert len(avisos) == 2 and avisos[0].startswith("🔴 INCIDENTE | Link curto Amazon") and avisos[1].startswith("🟢 RECUPERADO")


def test_uma_falha_isolada_nao_avisa(monkeypatch, tmp_path):
    avisos, saidas = _rodar(monkeypatch, tmp_path, [(False, "x"), (True, ""), (False, "x"), (True, "")])
    assert avisos == [] and saidas == [None, None, None, None]


def test_sem_configuracao_nao_faz_nada(monkeypatch, tmp_path):
    monkeypatch.delenv("AMAZON_CURTO_PC_URL", raising=False)
    assert v.verificar(lambda t: 1 / 0) is None
