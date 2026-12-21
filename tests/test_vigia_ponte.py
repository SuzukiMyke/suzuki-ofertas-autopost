import json

from ofertas import vigia_ponte as v


def test_interpretar_guarda_so_o_que_importa():
    linha = '2026-12-11T01:13:23.223Z ' + json.dumps({"state": "PARADO", "code": "TELEGRAM_API_REJEITOU_CONSULTA", "diagnostic": {
        "signature": "TELEGRAM_RATE_LIMITED", "httpStatus": 429, "recoveryAction": "CHECK_TELEGRAM_CONNECTION", "fingerprint": "x"}})
    ev = v.interpretar(linha)
    assert ev["estado"] == "PARADO" and ev["httpStatus"] == 429 and ev["signature"] == "TELEGRAM_RATE_LIMITED"
    assert "fingerprint" not in ev


def test_rotina_e_ignorada():
    for estado in ("PUBLICADO", "POSTS_PARA_CONFERENCIA", "PONTE_ATIVA", "INTERVALO_ENTRE_ENVIOS"):
        assert v.interpretar("2026-12-11T01:00:00Z " + json.dumps({"state": estado})) is None
    assert v.interpretar("2026-12-11T01:00:00Z texto que não é json") is None


def test_registrar_grava_e_nao_repete(tmp_path, monkeypatch):
    monkeypatch.setenv("VIGIA_PONTE_ARQ", str(tmp_path / "ev.jsonl"))
    log = "\n".join([
        '2026-12-11T01:00:00.1Z {"state":"PUBLICADO","messageId":1}',
        '2026-12-11T01:00:05.1Z {"state":"PARADO","code":"X"}',
        '2026-12-11T01:00:15.1Z {"state":"PARADO","code":"X"}',   # repetição no mesmo minuto: não grava de novo
    ])
    monkeypatch.setattr(v, "_docker", lambda *a, **k: log if a[0] == "logs" else "running|2|t|0")
    monkeypatch.setattr(v, "_rede", lambda: {"telegram": "302 em 0.6s", "whatsapp": "200 em 0.5s"})
    assert v.registrar(agora=1796950000) == 1
    assert v.registrar(agora=1796950060) == 0   # nada novo desde a última leitura
    ev = json.loads((tmp_path / "ev.jsonl").read_text().splitlines()[0])
    assert ev["code"] == "X" and ev["ctx"]["reinicios"] == "2" and ev["ctx"]["rede"]["telegram"].startswith("302")


def test_avisa_uma_vez_quando_a_ponte_pede_qr_e_zera_ao_reconectar(tmp_path, monkeypatch):
    import time
    monkeypatch.setenv("VIGIA_PONTE_ARQ", str(tmp_path / "ev.jsonl"))
    agora = time.time()
    ts = time.strftime("%Y-%m-%dT%H:%M:%S.0Z", time.gmtime(agora - 60))
    arq = tmp_path / "ev.jsonl"
    arq.write_text(json.dumps({"ts": ts, "estado": "PARADO", "code": "WHATSAPP_QR_NECESSARIO_SESSAO_LOCAL_NAO_CONFIRMADA"}) + "\n", encoding="utf-8")
    enviados = []
    assert v.avisar_se_precisa_qr(enviados.append, agora) is True
    assert v.avisar_se_precisa_qr(enviados.append, agora + 120) is False   # laço de reinício: não repete o aviso
    assert len(enviados) == 1 and "QR" in enviados[0]
    with arq.open("a", encoding="utf-8") as f:   # voltou
        f.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%S.0Z", time.gmtime(agora + 200)), "estado": "WHATSAPP_ESTADO", "valor": "CONNECTED"}) + "\n")
    assert v.avisar_se_precisa_qr(enviados.append, agora + 300) is False
    with arq.open("a", encoding="utf-8") as f:   # caiu de novo: avisa de novo
        f.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%S.0Z", time.gmtime(agora + 400)), "estado": "PARADO", "code": "WHATSAPP_QR_NECESSARIO_X"}) + "\n")
    assert v.avisar_se_precisa_qr(enviados.append, agora + 420) is True


def test_aviso_de_qr_sobrevive_ao_registrar_do_minuto_seguinte(tmp_path, monkeypatch):
    """Bug de 21/12: `registrar` reescrevia o estado e o aviso de QR era repetido a cada minuto."""
    import time
    monkeypatch.setenv("VIGIA_PONTE_ARQ", str(tmp_path / "ev.jsonl"))
    agora = time.time()
    ts = time.strftime("%Y-%m-%dT%H:%M:%S.0Z", time.gmtime(agora - 30))
    (tmp_path / "ev.jsonl").write_text(json.dumps({"ts": ts, "estado": "PARADO", "code": "WHATSAPP_QR_NECESSARIO_X"}) + "\n", encoding="utf-8")
    monkeypatch.setattr(v, "_docker", lambda *a, **k: "")
    enviados = []
    assert v.avisar_se_precisa_qr(enviados.append, agora) is True
    v.registrar(agora=agora + 60)   # o registro do minuto seguinte reescreve o estado principal
    assert v.avisar_se_precisa_qr(enviados.append, agora + 70) is False
    assert len(enviados) == 1
