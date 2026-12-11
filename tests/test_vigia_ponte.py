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
