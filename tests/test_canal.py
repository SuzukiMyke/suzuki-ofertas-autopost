import re
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

from ofertas import canal

# 4 postagens reais do canal do dono (29/11/2026): produto ML, cupons ML, Nike com cupom, monitor Shopee com Pix
BLOCOS = re.findall(r'<div class="tgme_widget_message_wrap.*?(?=<div class="tgme_widget_message_wrap|\Z)',
                    (Path(__file__).parent / "fixtures/canal_exemplo.html").read_text(encoding="utf-8"), flags=re.S)
AGORA = datetime(2026, 11, 29, 18, 0, tzinfo=timezone.utc)


def _por_id(i):
    return next(b for b in BLOCOS if f"/{i}\"" in b)


def test_le_oferta_com_de_e_por():
    o = canal.interpretar(_por_id(2735), AGORA)
    assert o["id"] == "canal:2735" and o["loja"] == "Mercado Livre" and o["fonte"] == "canal"
    assert o["preco"] == 53.9 and o["preco_original"] == 99.0 and o["link_afiliado"] == "https://meli.la/2KiExfa"
    assert o["foto"].startswith("http") and "obs_preco" not in o


def test_pega_o_link_da_oferta_e_nao_o_do_cupom_e_marca_pix():
    o = canal.interpretar(_por_id(2739), AGORA)
    assert o["link_afiliado"] == "https://s.shopee.com.br/5AuRwzh2lH" and o["obs_preco"] == "no Pix"
    assert o["preco"] == 388.55 and o["loja"] == "Shopee"


def test_pula_cupom_postagem_sem_produto_e_marca_excluida():
    assert canal.interpretar(_por_id(2736), AGORA) is None     # só cupons do Mercado Livre
    assert canal.interpretar(_por_id(2738), AGORA) is None     # Nike com cupom


def test_pula_postagem_com_mais_de_24h():
    depois = datetime(2026, 12, 1, 18, 0, tzinfo=timezone.utc)
    assert canal.interpretar(_por_id(2735), depois) is None


def test_fonte_que_falha_nao_derruba_o_carrossel(monkeypatch, tmp_path):
    import postar_carrossel as pc
    def falha(*a, **k): raise RuntimeError("rede fora")
    monkeypatch.setattr(pc.canal, "buscar_ofertas", falha)
    monkeypatch.setattr(pc.awin, "buscar_ofertas", falha)
    assert pc._outras_fontes({}, [], tmp_path) == []


def test_artes_novas_do_carrossel():
    from artes.carrossel import slide_capa_simples, slide_produto
    o = {"titulo": "Monitor Gamer AOC 27 Full HD", "loja": "Shopee", "preco": 495.88, "desconto_pct": 17, "obs_preco": "no Pix"}
    branco = Image.new("RGB", (800, 800), "white")
    assert slide_produto(o, branco, 1, 8).size == (1080, 1350)
    assert slide_capa_simples("8 achados para garantir hoje", 8).size == (1080, 1350)


def test_foto_pequena_do_canal_passa_mas_nao_e_esticada():
    from PIL import Image
    from artes.carrossel import slide_produto
    from artes.estudio import arte_estudio
    import postar_carrossel as pc
    assert pc.LADO_MIN_OUTRAS == 500
    o = {"titulo": "Caixa de Som Bluetooth", "loja": "Mercado Livre", "preco": 199.0, "desconto_pct": 60}
    pequena = Image.new("RGB", (677, 900), (200, 60, 60))   # 677 px de largura, como as do Telegram
    assert slide_produto(o, pequena, 1, 8).size == (1080, 1350)
    assert arte_estudio(o, Image.new("RGB", (300, 300), "white")).size == (1080, 1350)


def _bloco(i, minutos_atras, agora, titulo="Garrafa Termica Inox", de="R$ 100,00", por="R$ 60,00"):
    quando = (agora.replace(microsecond=0) - __import__("datetime").timedelta(minutes=minutos_atras)).isoformat()
    return (f'<div class="tgme_widget_message_wrap js-widget_message_wrap"><div class="tgme_widget_message" data-post="suzukiofertas/{i}">'
            f'<a class="tgme_widget_message_photo_wrap" style="background-image:url(\'http://x/{i}.jpg\')"></a>'
            f'<div class="tgme_widget_message_text">🛍️ {titulo} {i}<br/><br/>De {de}<br/>Por {por}<br/><br/>🛒 Aproveite a oferta:<br/>https://amzn.to/{i}</div>'
            f'<time datetime="{quando}"></time></div></div>')


def test_le_o_canal_inteiro_das_ultimas_24_horas_e_para_na_pagina_mais_velha(monkeypatch):
    """Antes eram 2 páginas (menos de 1 h do canal, 29 ofertas de 292). Agora lê até passar de 24 h e não pede página à toa."""
    agora = datetime(2026, 12, 7, 20, 0, tzinfo=timezone.utc)
    paginas = {None: [_bloco(300, 5, agora), _bloco(299, 30, agora)], "299": [_bloco(298, 600, agora), _bloco(297, 900, agora)],
               "297": [_bloco(296, 1500, agora), _bloco(295, 1600, agora)], "295": [_bloco(294, 1700, agora)]}
    pedidas = []

    class R:
        def __init__(self, html): self.text = html
        def raise_for_status(self): pass

    def get(url, timeout=0, headers=None):
        chave = url.split("before=")[1] if "before=" in url else None
        pedidas.append(chave)
        return R("".join(paginas[chave]))
    monkeypatch.setattr(canal.requests, "get", get)
    ofertas = canal.buscar_ofertas(agora)
    assert [o["id"] for o in ofertas] == ["canal:300", "canal:299", "canal:298", "canal:297"]     # as de mais de 24 h ficam de fora
    assert pedidas == [None, "299", "297"]                                                          # parou na página que já passou de 24 h
    assert [o["id"] for o in canal.ULTIMAS] == [o["id"] for o in ofertas]


def test_marca_o_que_ja_esta_no_canal_para_nao_repostar(monkeypatch):
    import aprovar_e_publicar as ap
    import postar_carrossel as pc
    agora = datetime(2026, 12, 7, 20, 0, tzinfo=timezone.utc)
    no_canal = canal.interpretar(_bloco(300, 5, agora, titulo="Garrafa Termica Inox Stanley 1L"), agora)
    monkeypatch.setattr(canal, "ULTIMAS", [no_canal])
    mesmo = {"id": "shopee:1", "fonte": "shopee", "titulo": "Garrafa Térmica Inox Stanley 1L"}
    outro = {"id": "shopee:2", "fonte": "shopee", "titulo": "Mochila Escolar Reforçada"}
    do_canal = {**no_canal}
    assert pc.marcar_ja_no_canal([mesmo, outro, do_canal]) == 1
    assert mesmo.get("ja_no_canal") and not outro.get("ja_no_canal") and not do_canal.get("ja_no_canal")
    assert [ap.deve_postar_no_canal(o) for o in (mesmo, outro, do_canal)] == [False, True, False]      # só o que ainda não foi ao canal


def test_canal_nao_e_cortado_em_3_por_loja(monkeypatch, tmp_path):
    """Diag de 07/12/2026: 292 ofertas do canal viravam 9 (3 por loja). O canal é a fonte principal: passa mais, sem repetir tipo no carrossel."""
    import postar_carrossel as pc
    itens = [{"fonte": "canal", "id": f"canal:{i}", "titulo": f"Produto{i} Unico{i}", "foto": f"http://x/{i}.jpg", "loja": "Amazon", "preco": 20.0 + i,
              "preco_original": 100.0, "desconto_pct": 50.0 - i, "comissao_pct": 0.0, "vendas": 0, "avaliacao": 0.0,
              "link_produto": "x", "link_afiliado": "x"} for i in range(10)]
    monkeypatch.setattr(pc.canal, "buscar_ofertas", lambda: itens)
    monkeypatch.setattr(pc.awin, "buscar_ofertas", lambda: [])
    monkeypatch.setattr(pc.amazon, "buscar_ofertas", lambda: [])
    monkeypatch.setattr(pc, "filtrar_fotos", lambda lista, f, **k: list(lista))
    assert len(pc._outras_fontes({}, [], tmp_path)) == 10        # antes: 3 (só 3 da Amazon)
