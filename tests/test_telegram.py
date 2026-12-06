import logging

import pytest

import telegram_bot as tb

OFERTA = {"id": "shopee:58257789013", "titulo": "Omeleteira Elétrica Agratto Mr Cheff Inox Dupla Prepara 2 Omeletes Sem Óleo Cuba Antiaderente 127V / 220V",
          "preco": 105.9, "preco_original": 149.15, "link_afiliado": "https://s.shopee.com.br/5AuPx9lHwG"}
TOKEN, CHAT = "123456:SEGREDO-TOKEN", "987654321"


class Resp:
    def __init__(self, ok=True, desc=None):
        self.status_code = 200
        self._j = {"ok": ok, "result": {"message_id": 7}} if ok else {"ok": False, "description": desc}

    def json(self):
        return self._j


@pytest.fixture
def rede(monkeypatch):
    chamadas = []
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", TOKEN)
    monkeypatch.setenv("TELEGRAM_DONO_CHAT_ID", CHAT)
    monkeypatch.setattr(tb.requests, "post", lambda url, **kw: chamadas.append((url, kw)) or Resp())
    return chamadas


def test_cola_so_nome_e_preco():
    t = tb.texto_cola(OFERTA, "resumo")
    assert t == "📦 Omeleteira Elétrica Agratto\n💰 De R$ 149,15 por R$ 105,90"
    assert "http" not in t and "Teste" not in t and "resumo" not in t


def test_dm_tem_link_e_convite():
    dm = tb.texto_dm(OFERTA)
    assert OFERTA["link_afiliado"] in dm and "me segue e entra no nosso canal de ofertas" in dm
    assert dm.startswith("Oi! Aqui está o link do(a) Omeleteira Elétrica Agratto 👉")


def test_canal_tem_link_e_aviso_de_preco():
    t = tb.texto_canal(OFERTA)
    assert OFERTA["link_afiliado"] in t and tb.AVISO in t and "R$ 105,90" in t
    assert "…" not in t and tb.nome_curto(OFERTA) == "Omeleteira Elétrica Agratto"


def test_nome_sem_cadastro_nao_corta_palavra():
    o = dict(OFERTA, id="shopee:0")
    n = tb.nome_curto(o)
    assert "…" not in n and o["titulo"].startswith(n)


def test_canal_sem_foto_usa_sendmessage(rede):
    tb.publicar_canal(OFERTA)
    url, kw = rede[0]
    assert url.endswith("/sendMessage") and kw["data"]["chat_id"] == "@SuzukiLab"


def test_canal_com_foto_usa_sendphoto(rede, tmp_path):
    img = tmp_path / "a.jpg"
    img.write_bytes(b"x")
    tb.publicar_canal(OFERTA, img)
    assert rede[0][0].endswith("/sendPhoto") and tb.AVISO in rede[0][1]["data"]["caption"]


def test_canal_pode_sair_por_outro_bot_e_dono_continua_no_principal(rede, monkeypatch):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN_CANAL", "999:OUTRO-BOT")
    tb.publicar_canal(OFERTA)
    tb.enviar_cola(OFERTA)
    assert "/bot999:OUTRO-BOT/" in rede[0][0] and f"/bot{TOKEN}/" in rede[1][0]


def test_cola_vai_para_o_dono(rede):
    assert tb.enviar_cola(OFERTA)["message_id"] == 7
    assert rede[0][1]["data"]["chat_id"] == CHAT


def test_erro_e_log_sem_token_nem_chat_id(monkeypatch, caplog):
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", TOKEN)
    monkeypatch.setenv("TELEGRAM_DONO_CHAT_ID", CHAT)
    monkeypatch.setattr(tb.requests, "post", lambda url, **kw: Resp(False, "Bad Request: chat not found"))
    with caplog.at_level(logging.DEBUG), pytest.raises(RuntimeError) as e:
        tb.enviar_cola(OFERTA)
    visto = str(e.value) + caplog.text
    assert TOKEN not in visto and CHAT not in visto


def test_botao_copia_a_dm_pronta(rede):
    import json
    tb.enviar_cola(OFERTA)
    dados = rede[0][1]["data"]
    botoes = json.loads(dados["reply_markup"])["inline_keyboard"]
    assert botoes[0][0]["copy_text"]["text"] == tb.texto_dm(OFERTA)
    assert len(botoes) == 1 and len(botoes[0]) == 1
    assert "parse_mode" not in dados


def test_cola_com_foto_usa_sendphoto_e_botao(rede, tmp_path):
    img = tmp_path / "a.jpg"
    img.write_bytes(b"x")
    tb.enviar_cola(OFERTA, imagem=img)
    url, kw = rede[0]
    assert url.endswith("/sendPhoto") and "reply_markup" in kw["data"] and "caption" in kw["data"]
