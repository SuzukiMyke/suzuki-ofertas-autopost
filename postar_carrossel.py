"""Gera o carrossel de ofertas (capa + produtos + último slide chamando para os canais), guarda e pede aprovação.

Uso: python3 postar_carrossel.py [--produtos N] [--agora] [--forcar] [--prever]
O 'Comente QUERO' fica só no último slide; a DM do QUERO leva para os canais (Telegram e WhatsApp).
Os produtos, com link de afiliado, vão para o canal do Telegram quando o carrossel é publicado.
"""
import json
import sys
from pathlib import Path

import pipeline as pl
import telegram_bot as tg
from artes.carrossel import resumo, slide_capa, slide_final, slide_produto
from artes.estilos import nome_exibicao
from artes.original import tem_cenario
from artes.render import AVISO, baixar_foto
from ofertas import shopee
from ofertas.ranking import (_mesmo_produto, carregar_reprovadas, filtrar_e_ranquear, filtrar_fotos,
                             registrar)

TMP = Path("saida/carrossel")
HASHTAGS = ["#achadinhos", "#ofertas", "#promoção", "#shopee"]
TITULOS = ["{n} achadinhos com preço bom hoje", "{n} ofertas que valem o clique", "{n} achados para garantir hoje"]


def legenda_carrossel(ofertas: list[dict], titulo: str) -> str:
    itens = "\n".join(f"{i}. {nome_exibicao(o)}" for i, o in enumerate(ofertas, 1))
    return (f"{titulo} 🔥\n\n{itens}\n\n{AVISO}.\n\n"
            "Comente QUERO que eu te envio o link dos nossos canais de ofertas 📩\n\n" + " ".join(HASHTAGS))


def escolher(n: int, historico: dict, recentes: list[dict]) -> list[dict]:
    cache = Path("saida/fotos")
    cand = [o for o in filtrar_e_ranquear(shopee.buscar_ofertas(), historico, reprovadas=carregar_reprovadas())
            if not pl.parecido_recente(o, recentes)]
    boas = filtrar_fotos(cand[:40], lambda url: min(baixar_foto(url, cache).size))
    boas = [o for o in boas if tem_cenario(baixar_foto(o["foto"], cache))]  # fundo liso espera o cenário por IA
    escolhidas: list[dict] = []
    for o in boas:  # sem dois produtos do mesmo tipo no mesmo carrossel
        if not any(_mesmo_produto(o, e) for e in escolhidas):
            escolhidas.append(o)
        if len(escolhidas) == n:
            break
    return escolhidas


def gerar(n=8, agora=False, forcar=False, prever=False):
    historico = pl.ler_dados("historico.json", {})
    recentes = pl.ler_dados("titulos_recentes.json", [])
    ofertas = escolher(n, historico, recentes)
    if len(ofertas) < 4:
        sys.exit(f"Só {len(ofertas)} ofertas boas hoje (mínimo 4): nenhum carrossel gerado.")
    n = len(ofertas)
    quando = pl.agora_brt().replace(second=0, microsecond=0) if agora else pl.data_do_post(hora=pl.HORA_CARROSSEL)
    dia = quando.date().isoformat()
    id_post = f"{dia}-carrossel"
    existente = pl.ler_dados(pl.caminho_agenda(id_post)) if not prever else None
    if existente and existente.get("status") not in ("rejeitado", "cancelado", "falhou") and not forcar:
        sys.exit(f"Já existe carrossel para {dia} (status {existente['status']}): nada a fazer.")

    cache = Path("saida/fotos")
    fotos = [baixar_foto(o["foto"], cache) for o in ofertas]
    titulo = TITULOS[quando.toordinal() % len(TITULOS)].format(n=n)
    lam = [slide_capa(ofertas[0], fotos[0], titulo, n)]
    lam += [slide_produto(o, f, i, n) for i, (o, f) in enumerate(zip(ofertas, fotos), 1) if i > 1]
    lam.append(slide_final())
    TMP.mkdir(parents=True, exist_ok=True)
    arquivos, urls = {}, []
    for k, im in enumerate(lam, 1):
        loc = TMP / f"{id_post}-{k:02d}.jpg"
        im.save(loc, quality=93)
        rel = f"posts/{id_post}/slide-{k:02d}.jpg"
        arquivos[rel] = loc
        urls.append(pl.url_publica(rel))
    resumo_img = TMP / f"{id_post}-resumo.jpg"
    resumo(lam).save(resumo_img, quality=88)
    if prever:
        print(f"PRÉVIA {resumo_img} | {n} produtos | " + "; ".join(o["id"] for o in ofertas))
        return
    ag = {"id": id_post, "tipo": "carrossel", "dia": dia, "data_post": quando.strftime("%Y-%m-%dT%H:%M:%S"),
          "legenda": legenda_carrossel(ofertas, titulo), "ofertas": ofertas,
          "urls_imagens": urls, "urls_produtos": urls[:n],  # lâmina 1 = capa (produto 1); 2..n = produtos
          "status": "aguardando", "geracao": pl.agora_brt().isoformat(timespec="seconds")}
    registrar(ofertas, historico, caminho=TMP / "historico.json")
    tg.pedir_aprovacao_carrossel(id_post, resumo_img, f"{dia} às {quando:%H:%M}", titulo)
    arquivos.update({pl.caminho_agenda(id_post): ag, "historico.json": json.loads((TMP / "historico.json").read_text()),
                     "titulos_recentes.json": recentes[-60:] + [{"dia": dia, "titulo": o["titulo"]} for o in ofertas]})
    pl.salvar_dados(arquivos, f"Carrossel {id_post}: {n} produtos")
    print(f"Prévia enviada ao dono. Carrossel {id_post} com {n} produtos aguardando aprovação.")


if __name__ == "__main__":
    n = int(sys.argv[sys.argv.index("--produtos") + 1]) if "--produtos" in sys.argv else 8
    gerar(n, agora="--agora" in sys.argv, forcar="--forcar" in sys.argv, prever="--prever" in sys.argv)
