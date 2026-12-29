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


BIKE = ("Bicicleta Eletrica Dobravel TOP-A 400W\n\nPor apenas: R$1.829,93😍\nou R$1.989,05 em até 10x💳\n\n"
        "🛒 Link de compra:\nhttps://s.shopee.com.br/AKcgk9R0vI")


def _shopee(monkeypatch, preco):
    o = {"id": "shopee:58273296466", "titulo": "Bicicleta Eletrica Dobravel TOP-A 400W", "foto": None, "preco": preco,
         "preco_original": 3315.95, "link_afiliado": "https://s.shopee.com.br/NOSSO"}
    monkeypatch.setitem(encaminhar.CONVERSORES, "shopee", lambda url: dict(o))


def test_monitor_confia_no_preco_do_post(bot, monkeypatch):
    _shopee(monkeypatch, 2089.05)   # API sem Pix/cupom
    assert encaminhar.processar({"text": BIKE}, automatico=True) == "postado"
    post = bot["canal"][0][1]
    assert "Por R$ 1.829,93\n" in post and "De R$ 3.315,95" in post and bot["sim_nao"] == []


def test_monitor_loja_mais_barata_vale_a_loja(bot, monkeypatch):
    _shopee(monkeypatch, 1700.0)
    assert encaminhar.processar({"text": BIKE}, automatico=True) == "postado"
    assert "Por R$ 1.700,00" in bot["canal"][0][1]


def test_monitor_diferenca_absurda_pergunta(bot, monkeypatch):
    _shopee(monkeypatch, 5000.0)
    assert encaminhar.processar({"text": BIKE}, automatico=True) == "aguardando SIM/NÃO"


def test_encaminhado_manual_continua_perguntando(bot, monkeypatch):
    _shopee(monkeypatch, 2089.05)
    assert encaminhar.processar({"text": BIKE}) == "aguardando SIM/NÃO"


def test_monitor_sem_limite_por_hora_no_config():
    assert encaminhar._config_monitor()["max_por_hora"] == 0   # decisão do dono, 06/12/2026


def test_config_horario_e_repetido_de_5_dias():   # decisão do dono, 15/12/2026
    c = encaminhar._config_monitor()
    assert c["horario"] == ["07:00", "23:30"] and c["repetir_depois_horas"] == 120


def test_horario_do_monitor_em_hora_de_brasilia():
    from datetime import datetime, timedelta, timezone
    br = timezone(timedelta(hours=-3))
    h = ["07:00", "23:30"]
    ts = lambda hh, mm: datetime(2026, 12, 15, hh, mm, tzinfo=br).timestamp()
    assert not monitor.no_horario(ts(3, 0), h) and not monitor.no_horario(ts(6, 59), h) and not monitor.no_horario(ts(0, 0), h)
    assert monitor.no_horario(ts(7, 0), h) and monitor.no_horario(ts(23, 29), h)
    assert not monitor.no_horario(ts(23, 30), h)
    assert monitor.no_horario(ts(3, 0), None)                       # sem horário no config: o dia todo
    assert monitor.no_horario(ts(1, 0), ["22:00", "02:00"])         # faixa que passa da meia-noite


def test_esgotado_de_madrugada_registra_sem_postar(bot, monkeypatch, tmp_path):
    from ofertas import cupons
    monkeypatch.setenv("CUPONS_ARQ", str(tmp_path / "cupons.json"))
    assert monitor.esgotado_fora_do_horario("❌ CUPOM MELIF6 ESGOTADO ❌") == ["MELIF6"]
    assert cupons.esgotados_no_texto("Fone por R$ 89 com cupom MELIF6") == ["MELIF6"]
    assert bot["canal"] == []


def test_foto_oficial_resolve_o_encurtador_e_pede_a_previa_da_loja(monkeypatch):
    import asyncio
    pedidas = []

    async def fake(cliente, url, nome):
        pedidas.append(url)
        return "/tmp/loja.jpg" if "magazineluiza" in url else None
    monkeypatch.setattr(monitor, "foto_da_loja", fake)
    monkeypatch.setattr(monitor.encaminhar, "cadeia", lambda u: [u])
    monkeypatch.setattr(monitor.encaminhar, "melhor_da_cadeia", lambda c: ("magalu", "https://www.magazineluiza.com.br/jogo/p/241923300/"))
    m = {"text": "Jogo\nhttps://ofertou.ai/qcWr-Magalu"}
    assert asyncio.run(monitor.foto_oficial(None, m, "x")) == "/tmp/loja.jpg"
    assert pedidas == ["https://www.magazineluiza.com.br/jogo/p/241923300/"]


def test_amazon_usa_a_foto_grande_e_sem_ela_cai_na_previa(monkeypatch, tmp_path):
    import asyncio
    import io

    from PIL import Image
    monkeypatch.setenv("FOTOS_POST_DIR", str(tmp_path))
    lado = {"px": 1200}

    def baixar(url, timeout):
        assert "/images/P/B0DCKD3M48." in url
        b = io.BytesIO()
        Image.new("RGB", (lado["px"], lado["px"]), "white").save(b, "JPEG")
        return NS(content=b.getvalue(), raise_for_status=lambda: None)

    async def previa(cliente, url, nome):
        return "/tmp/previa.jpg"
    monkeypatch.setattr(monitor.requests, "get", baixar)
    monkeypatch.setattr(monitor, "foto_da_loja", previa)
    m = {"text": "Churrasqueira\nhttps://www.amazon.com.br/dp/B0DCKD3M48?tag=outro-20"}
    grande = asyncio.run(monitor.foto_oficial(None, m, "x"))
    assert Image.open(grande).size == (1200, 1200)
    lado["px"] = 1   # código sem foto
    assert asyncio.run(monitor.foto_oficial(None, m, "y")) == "/tmp/previa.jpg"
