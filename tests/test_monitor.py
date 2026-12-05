"""Monitor de canais: leitura da mensagem do telethon e regras do modo automático."""
from types import SimpleNamespace as NS

import monitor
from ofertas import encaminhar
from tests.test_encaminhar import POST_ML, _loja, bot  # noqa: F401  (fixture)


def test_mensagem_do_telethon_vira_formato_do_conversor():
    msg = NS(message="Fone 🔥 Por R$ 89,90",
             entities=[NS(offset=0, length=4, url="https://meli.la/abc"), NS(offset=5, length=2)],   # 2ª: negrito, sem url
             reply_markup=NS(rows=[NS(buttons=[NS(text="Comprar", url="https://amzn.to/x"), NS(text="ok", data=b"1")])]))
    m = monitor.mensagem_para_dict(msg)
    assert m["text"] == "Fone 🔥 Por R$ 89,90"
    assert m["entities"] == [{"type": "text_link", "url": "https://meli.la/abc"}]
    assert m["reply_markup"] == {"inline_keyboard": [[{"url": "https://amzn.to/x"}]]}
    assert monitor.mensagem_para_dict(NS(message=None))["text"] == ""


def test_monitor_fica_desligado_sem_chaves(monkeypatch):
    monkeypatch.delenv("TG_API_ID", raising=False)
    assert "TG_API_ID" in monitor.motivo_desligado()
    assert monitor.iniciar(log=lambda t: None) is None


def test_automatico_posta_quieto_e_nao_repete(bot, monkeypatch):
    _loja(monkeypatch, 148.0)
    assert encaminhar.processar({"text": POST_ML}, automatico=True) == "postado"
    assert len(bot["canal"]) == 1 and bot["avisos"] == []          # sem aviso de sucesso no automático
    assert encaminhar.processar({"text": POST_ML}, automatico=True) == "repetido"
    assert len(bot["canal"]) == 1


def test_automatico_respeita_desconto_minimo_e_limite_por_hora(bot, monkeypatch):
    monkeypatch.setattr(encaminhar, "_config_monitor", lambda: {"canais": ["x"], "desconto_minimo": 70,
                                                                "max_por_hora": 1, "repetir_depois_horas": 24})
    _loja(monkeypatch, 148.0)   # De 374,88 por 148: 61% de desconto
    assert encaminhar.processar({"text": POST_ML}, automatico=True) == "desconto baixo (61%)"
    monkeypatch.setattr(encaminhar, "_config_monitor", lambda: {"canais": ["x"], "desconto_minimo": 0,
                                                                "max_por_hora": 1, "repetir_depois_horas": 24})
    assert encaminhar.processar({"text": POST_ML}, automatico=True) == "postado"
    o2 = {"id": "outro", "titulo": "Outro", "foto": None, "preco": 10.0, "preco_original": None, "link_afiliado": "https://x"}
    monkeypatch.setitem(encaminhar.CONVERSORES, "mercadolivre", lambda url: dict(o2))
    assert encaminhar.processar({"text": "Outro\nPor R$ 10,00\nhttps://meli.la/y"}, automatico=True) == "limite por hora"


def test_erro_no_automatico_nao_incomoda_o_dono(bot, monkeypatch):
    monkeypatch.setitem(encaminhar.CONVERSORES, "shopee", lambda url: (_ for _ in ()).throw(ValueError("cupom")))
    assert encaminhar.processar({"text": "x https://s.shopee.com.br/c"}, automatico=True).startswith("erro")
    assert bot["avisos"] == []
