import pytest

import instagram
import telegram_bot as tb

TOKEN, DONO = "IGQ-SEGREDO-TOKEN", "555000111"


class R:
    def __init__(self, j):
        self._j, self.status_code = j, 200

    def json(self):
        return self._j


@pytest.fixture(autouse=True)
def ambiente(monkeypatch):
    monkeypatch.setenv("INSTAGRAM_TOKEN", TOKEN)
    monkeypatch.setenv("INSTAGRAM_USER_ID", "17841000000000000")
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "123:TG-SEGREDO")
    monkeypatch.setenv("TELEGRAM_DONO_CHAT_ID", DONO)
    monkeypatch.setattr(instagram.time, "sleep", lambda s: None)


def test_publicar_foto_cria_container_publica_e_devolve_link(monkeypatch):
    chamadas = []

    def falso(metodo, url, params=None, data=None, timeout=None):
        chamadas.append((metodo, url.rsplit("/", 1)[-1], params or data))
        fim = url.rsplit("/", 1)[-1]
        return R({"id": "C1"} if fim == "media" else {"status_code": "FINISHED"} if fim == "C1"
                 else {"id": "M1"} if fim == "media_publish" else {"permalink": "https://instagram.com/p/x/"})
    monkeypatch.setattr(instagram.requests, "request", falso)
    r = instagram.publicar_foto("https://x/a.jpg", "legenda #publi | link de afiliado")
    assert r == {"id": "M1", "link": "https://instagram.com/p/x/"}
    criar = chamadas[0][2]
    assert criar["image_url"] == "https://x/a.jpg" and "#publi" in criar["caption"]
    assert [c[1] for c in chamadas][:3] == ["media", "C1", "media_publish"]


def test_erro_da_meta_nao_vaza_token(monkeypatch):
    monkeypatch.setattr(instagram.requests, "request",
                        lambda *a, **k: R({"error": {"message": "Invalid OAuth access token"}}))
    with pytest.raises(RuntimeError) as e:
        instagram.publicar_foto("https://x/a.jpg", "l")
    assert TOKEN not in str(e.value)


def test_imagem_recusada_para_sem_publicar(monkeypatch):
    def falso(metodo, url, params=None, data=None, timeout=None):
        return R({"id": "C1"} if url.endswith("/media") else {"status_code": "ERROR"})
    monkeypatch.setattr(instagram.requests, "request", falso)
    with pytest.raises(RuntimeError, match="recusou"):
        instagram.publicar_foto("https://x/a.jpg", "l")


def test_so_cliques_do_dono_valem(monkeypatch):
    def upd(i, quem, dado):
        return {"update_id": i, "callback_query": {"id": f"c{i}", "from": {"id": quem}, "data": dado,
                                                    "message": {"message_id": i}}}
    ups = [upd(1, 999, "ap:2026-11-30"), upd(2, int(DONO), "ap:2026-11-30"), upd(3, int(DONO), "rj:2026-12-01")]
    monkeypatch.setattr(tb, "_chamar", lambda metodo, dados, arq=None: ups if "allowed_updates" in dados else [])
    assert tb.ler_cliques() == [("ap", "2026-11-30", "c2", 2, None), ("rj", "2026-12-01", "c3", 3, None)]


def test_resposta_a_toque_antigo_nao_derruba(monkeypatch):
    def recusa(metodo, dados, arq=None):
        raise RuntimeError("Telegram answerCallbackQuery falhou: query is too old")
    monkeypatch.setattr(tb, "_chamar", recusa)
    tb.responder_clique("c1", "ok")  # não pode levantar erro


def test_fechar_botoes_troca_aprovar_cancelar_pela_decisao_e_mantem_copiar(monkeypatch):
    import json
    enviados = []
    monkeypatch.setattr(tb, "_chamar", lambda metodo, dados, arq=None: enviados.append((metodo, dados)) or {})
    teclado = {"inline_keyboard": [
        [{"text": "✅ Aprovar", "callback_data": "ap:2026-11-30"}, {"text": "❌ Cancelar", "callback_data": "rj:2026-11-30"}],
        [{"text": "📋 Copiar DM dos canais", "copy_text": {"text": "oi"}}]]}
    tb.fechar_botoes(55, "✅ Aprovado — publica às 12:00", teclado)
    metodo, dados = enviados[0]
    novo = json.loads(dados["reply_markup"])["inline_keyboard"]
    assert metodo == "editMessageReplyMarkup" and dados["message_id"] == 55
    assert novo[0] == [{"text": "✅ Aprovado — publica às 12:00", "callback_data": "nop"}]
    assert novo[1][0]["copy_text"]["text"] == "oi" and len(novo) == 2     # botão de copiar continua
    assert not any(str(b.get("callback_data", "")).startswith(("ap:", "rj:")) for r in novo for b in r)


def test_fechar_botoes_nao_derruba_se_o_telegram_recusar(monkeypatch):
    def recusa(metodo, dados, arq=None):
        raise RuntimeError("Telegram editMessageReplyMarkup falhou: message is not modified")
    monkeypatch.setattr(tb, "_chamar", recusa)
    tb.fechar_botoes(1, "x", None)


def test_erro_de_rede_do_telegram_nao_mostra_o_token(monkeypatch):
    import requests
    def cai(url, **kw):
        raise requests.ConnectionError(f"Max retries exceeded with url: {url}")
    monkeypatch.setattr(tb.requests, "post", cai)
    with pytest.raises(RuntimeError) as e:
        tb._chamar("getUpdates", {})
    assert "TG-SEGREDO" not in str(e.value) and e.value.__cause__ is None


def test_servidor_limpa_segredos_do_log_e_gera_so_uma_vez_por_dia(monkeypatch):
    from datetime import date, datetime
    import servidor
    assert servidor.limpar(f"falhou com {TOKEN} e {DONO}") == "falhou com *** e ***"
    assert not servidor.deve_gerar(datetime(2026, 12, 1, 21, 6), None)
    assert servidor.deve_gerar(datetime(2026, 12, 1, 21, 7), None)
    assert servidor.deve_gerar(datetime(2026, 12, 1, 23, 50), date(2026, 11, 30))
    assert not servidor.deve_gerar(datetime(2026, 12, 1, 21, 30), date(2026, 12, 1))


def test_servidor_gera_os_dois_carrosseis_do_dia(monkeypatch):
    """Dois posts por dia (10h e 18h): o gerador das 21h07 roda o principal e o turno das 10h, um depois do outro."""
    import subprocess
    import servidor
    chamadas = []

    class R:
        returncode, stdout, stderr = 0, "ok", ""

    monkeypatch.setattr(subprocess, "run", lambda cmd, **kw: chamadas.append(cmd) or R())
    monkeypatch.setattr(servidor, "log", lambda msg: None)
    servidor.gerar_do_dia()
    gerar = [c for c in chamadas if "postar_carrossel.py" in c]
    assert len(gerar) == 3 and gerar[0][-1] == "postar_carrossel.py" and gerar[1][-4:] == ["--turno", "10h", "--hora", "10"] and gerar[2][-1] == "--so-tema"
