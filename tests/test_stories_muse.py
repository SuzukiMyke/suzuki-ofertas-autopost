from PIL import Image

import stories_muse as sm


def test_lista_dos_stories_mantem_o_numero_e_pula_quem_nao_tem_link(monkeypatch, tmp_path):
    monkeypatch.setattr(sm, "baixar_foto", lambda url, cache: Image.new("RGB", (10, 10)))
    ag = {"id": "2026-12-23-carrossel-10h", "dia": "2026-12-23", "data_post": "2026-12-23T10:00:00", "geracao": "g", "tema": "cat_jardim",
          "ofertas": [{"id": "a", "titulo": "Regador Plástico", "preco": 24.6, "foto": "f", "link_afiliado": "https://s.shopee.com.br/x", "loja": "Vendedor", "uso": "para regar plantas"},
                      {"id": "b", "titulo": "Sem link", "preco": 10, "foto": "f"},
                      {"id": "c", "titulo": "Vaso", "preco": 30, "foto": "f", "link_afiliado": "https://amzn.to/y", "obs_preco": "no Pix"}]}
    saida = sm.arquivos(ag, tmp_path)
    itens = saida["stories/stories-2026-12-23-10h.json"]
    assert [(i["numero"], i["loja"], i["preco"]) for i in itens] == [(1, "shopee", 24.6), (3, "amazon", 30)]
    assert itens[0]["gancho"] == "Para regar plantas" and itens[1]["gancho"] == "Achadinho de hoje" and itens[1]["obs_preco"] == "no Pix"
    assert itens[0]["foto_url"].endswith("posts/2026-12-23-carrossel-10h/foto-01.jpg") and "posts/2026-12-23-carrossel-10h/foto-03.jpg" in saida
