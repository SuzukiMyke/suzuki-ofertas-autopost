from ofertas import amazon

# Formato conferido na doc oficial da Creators API (SearchItems/OffersV2), valores simulados
ITEM = {"asin": "B0TEST", "detailPageURL": "https://www.amazon.com.br/dp/B0TEST?tag=x-20&linkCode=osi",
        "itemInfo": {"title": {"displayValue": "Garrafa Térmica 1L"}},
        "images": {"primary": {"large": {"url": "https://m.media-amazon.com/images/I/x.jpg"}}},
        "offersV2": {"listings": [{"availability": {"type": "IN_STOCK"}, "condition": {"value": "New"}, "isBuyBoxWinner": True,
                                   "price": {"money": {"amount": 59.9}, "savingBasis": {"money": {"amount": 79.9}},
                                             "savings": {"percentage": 25}}}]}}


def test_normaliza_preco_foto_e_link_da_api():
    o = amazon.normalizar(ITEM)
    assert o["id"] == "amazon:B0TEST" and o["preco"] == 59.9 and o["preco_original"] == 79.9 and o["desconto_pct"] == 25
    assert o["foto"].endswith("x.jpg") and "tag=x-20" in o["link_afiliado"] and o["loja"] == "Amazon"


def test_descarta_item_sem_dado_real():
    assert amazon.normalizar({**ITEM, "images": {}}) is None
    assert amazon.normalizar({**ITEM, "offersV2": {"listings": []}}) is None
    usado = {**ITEM, "offersV2": {"listings": [{"condition": {"value": "Used"}, "price": {"money": {"amount": 9}}}]}}
    assert amazon.normalizar(usado) is None
    sem_estoque = {**ITEM, "offersV2": {"listings": [{**ITEM["offersV2"]["listings"][0], "availability": {"type": "OUT_OF_STOCK"}}]}}
    assert amazon.normalizar(sem_estoque) is None


def test_desconto_calculado_quando_a_api_nao_traz_percentual():
    l = {**ITEM["offersV2"]["listings"][0]}
    l["price"] = {"money": {"amount": 50.0}, "savingBasis": {"money": {"amount": 100.0}}}
    assert amazon.normalizar({**ITEM, "offersV2": {"listings": [l]}})["desconto_pct"] == 50


def test_desligada_sem_chaves_devolve_lista_vazia(monkeypatch):
    for v in ("AMAZON_CREATORS_CREDENTIAL_ID", "AMAZON_CREATORS_CREDENTIAL_SECRET", "AMAZON_PARTNER_TAG"):
        monkeypatch.delenv(v, raising=False)
    assert amazon.buscar_ofertas() == []


def test_busca_ligada_sem_repetir_e_ignorando_falha(monkeypatch):
    for v in ("AMAZON_CREATORS_CREDENTIAL_ID", "AMAZON_CREATORS_CREDENTIAL_SECRET", "AMAZON_PARTNER_TAG"):
        monkeypatch.setenv(v, "x")
    chamadas = []

    def falso(kw, quantidade=10, pagina=1, min_desconto=None):
        chamadas.append(kw)
        if kw == "b":
            raise RuntimeError("Amazon: falha na busca (Timeout)")
        return [ITEM]
    monkeypatch.setattr(amazon, "_buscar", falso)
    pausas = []
    r = amazon.buscar_ofertas(["a", "b", "c"], dormir=pausas.append)
    assert [o["id"] for o in r] == ["amazon:B0TEST"] and chamadas == ["a", "b", "c"] and len(pausas) == 2   # 1 req/s


def test_oferta_da_amazon_passa_pelo_ranking_como_as_outras_fontes():
    """Em 07/12/2026 a Amazon ficou de fora de todos os carrosséis: faltava `comissao_pct` e o ranking levantava KeyError."""
    from ofertas import awin
    o = amazon.normalizar(ITEM)
    assert {"comissao_pct", "vendas", "avaliacao"} <= set(o)
    assert [x["id"] for x in awin.escolher_ofertas([o], {}, por_loja=3)] == ["amazon:B0TEST"]     # não levanta KeyError


def test_link_curto_pelo_servico_do_pc_e_pausa_quando_cai(monkeypatch):
    monkeypatch.setenv("AMAZON_PARTNER_TAG", "nossa-20")
    monkeypatch.setenv("AMAZON_CURTO_PC_URL", "http://192.168.0.9:8765")
    monkeypatch.setenv("AMAZON_CURTO_PC_TOKEN", "t")
    monkeypatch.delenv("AMAZON_SITESTRIPE_COOKIE", raising=False)
    monkeypatch.setattr(amazon, "_PC_FORA_ATE", 0.0)
    monkeypatch.setattr(amazon, "_FORA_ATE", 0.0)
    chamadas = []

    class R:
        def __init__(self, status=200, corpo=None, loc=None):
            self.status_code, self._corpo, self.headers = status, corpo or {}, ({"Location": loc} if loc else {})
        def json(self):
            return self._corpo
        def close(self):
            pass

    def falso(url, **k):
        chamadas.append(url)
        if url.endswith("/curto"):
            return R(corpo={"ok": True, "curto": "https://amzn.to/abc"})
        return R(status=301, loc="https://www.amazon.com.br/dp/B09VLGXSKS?tag=nossa-20")   # o link curto abre com a nossa tag
    monkeypatch.setattr(amazon.requests, "get", falso)
    assert amazon.link_curto("https://www.amazon.com.br/dp/B09VLGXSKS?tag=nossa-20") == "https://amzn.to/abc"

    def cai(url, **k):
        chamadas.append(url)
        raise amazon.requests.RequestException("PC desligado")
    monkeypatch.setattr(amazon.requests, "get", cai)
    assert amazon.link_curto("https://www.amazon.com.br/dp/B09VLGXSKS?tag=nossa-20") is None
    n = len(chamadas)
    assert amazon.link_curto("https://www.amazon.com.br/dp/B09VLGXSKS?tag=nossa-20") is None
    assert len(chamadas) == n   # pausa de 5 min: não tenta de novo na hora
