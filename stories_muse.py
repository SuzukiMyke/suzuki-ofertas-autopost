"""Lista dos produtos de um carrossel para o Muse montar os Stories com adesivo de link (dono, 23/12/2026).

Grava na branch de dados `stories/stories-<dia>-<10h|18h>.json` (uma lista, um objeto por produto) e uma cópia da foto de cada um. Nada aqui publica: o
Muse só monta e publica depois que o carrossel correspondente for aprovado (campo `status` do arquivo em `aprovacao_url`). Formato e regras em
`conhecimento/stories-muse.md`.

Uso avulso (refazer o arquivo de um carrossel que já existe): `python3 stories_muse.py 2026-12-23-carrossel-10h`
"""
import sys
from pathlib import Path

import pipeline as pl
from artes.estilos import nome_exibicao
from artes.render import AVISO, baixar_foto
from reels.roteiro import TETO_ATE


def _loja(o: dict) -> str:
    """Marketplace pelo link (em oferta da Shopee o campo `loja` é o nome do vendedor)."""
    link = o["link_afiliado"].lower()
    for loja, trechos in (("shopee", ("shopee",)), ("amazon", ("amazon.", "amzn.")), ("mercadolivre", ("mercadolivre", "mercadolibre", "meli."))):
        if any(t in link for t in trechos):
            return loja
    return (o.get("loja") or o.get("fonte") or "").lower().replace(" br", "")


def _gancho(o: dict) -> str:
    """Só o 'para que serve' já filtrado da legenda; sem ele, uma chamada neutra (nada inventado sobre o produto)."""
    if o.get("uso"):
        return o["uso"][0].upper() + o["uso"][1:]
    return "Achadinho de hoje" if o["preco"] <= TETO_ATE else "Oferta de hoje"


def nome_do_arquivo(ag: dict) -> str:
    return f"stories/stories-{ag['dia']}-{ag['data_post'][11:13]}h.json"


def arquivos(ag: dict, pasta: Path = Path("saida/stories")) -> dict:
    """{caminho na branch de dados: conteúdo}. Produto sem link, sem preço ou sem foto fica de fora; `numero` continua o do selo do carrossel."""
    saida, itens = {}, []
    pasta.mkdir(parents=True, exist_ok=True)
    for numero, o in enumerate(ag["ofertas"], 1):
        if not (o.get("link_afiliado") and o.get("foto") and o.get("preco")):
            continue
        try:
            foto = baixar_foto(o["foto"], Path("saida/fotos"))
            local = pasta / f"{ag['id']}-{numero}.jpg"
            foto.convert("RGB").save(local, quality=93)
        except Exception as e:
            print(f"[stories] produto {numero} sem foto: {type(e).__name__}: {str(e)[:100]}")
            continue
        rel = f"posts/{ag['id']}/foto-{numero:02d}.jpg"   # cópia fixa: o endereço da foto vinda do canal expira
        saida[rel] = local
        item = {"numero": numero, "nome_curto": nome_exibicao(o), "gancho": _gancho(o), "preco": o["preco"], "foto_url": pl.url_publica(rel),
                "link_afiliado": o["link_afiliado"], "loja": _loja(o), "tema": ag.get("tema"), "gerado_em": ag["geracao"], "data_post": ag["data_post"],
                "carrossel_id": ag["id"], "aprovacao_url": pl.url_publica(pl.caminho_agenda(ag["id"])), "aviso": AVISO}
        if o.get("obs_preco"):
            item["obs_preco"] = o["obs_preco"]   # ex.: "no Pix": precisa aparecer junto do preço
        itens.append(item)
    saida[nome_do_arquivo(ag)] = itens
    return saida


if __name__ == "__main__":
    ag = pl.ler_dados(pl.caminho_agenda(sys.argv[1]))
    if not ag:
        sys.exit(f"não há carrossel {sys.argv[1]}")
    pl.salvar_dados(arquivos(ag), f"Stories do {ag['id']}")
    print(pl.url_publica(nome_do_arquivo(ag)))
