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
