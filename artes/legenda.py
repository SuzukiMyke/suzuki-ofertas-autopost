"""Legendas: 1ª linha gancho, preço, um pedido só, '#publi | link de afiliado', 3-5 hashtags."""
from artes.render import AVISO, nome_curto, reais

GANCHOS = [
    "Isso aqui está com preço de queima 🔥",
    "Achei e já salvei pra você 👇",
    "Esse preço não costuma durar 😱",
]


def _preco(o: dict) -> str:
    if o["preco_original"]:
        return f"De {reais(o['preco_original'])} por {reais(o['preco'])} (-{o['desconto_pct']:.0f}%)"
    return f"Por {reais(o['preco'])}"


def legenda_oferta(o: dict, gancho: str, hashtags: list[str]) -> str:
    from artes.estilos import nome_exibicao
    assert 3 <= len(hashtags) <= 5
    return (
        f"{gancho}\n\n"
        f"{nome_exibicao(o)}\n"
        f"{_preco(o)}\n"
        f"{AVISO}.\n\n"
        f"Comente QUERO que eu te envio o link no direct 📩\n\n"
        f"#publi | link de afiliado\n\n"
        + " ".join(hashtags)
    )


def legenda_carrossel(ofertas: list[dict], gancho: str, hashtags: list[str]) -> str:
    assert 3 <= len(hashtags) <= 5
    itens = "\n".join(
        f"{i}. {nome_curto(o['titulo'])}: {reais(o['preco'])}\n   {o['link_afiliado']}"
        for i, o in enumerate(ofertas, 1)
    )
    return (
        f"{gancho}\n\n{itens}\n\n"
        f"{AVISO}.\n\n"
        f"Salve este post para não perder 🔖\n\n"
        f"#publi | links de afiliado\n\n" + " ".join(hashtags)
    )
