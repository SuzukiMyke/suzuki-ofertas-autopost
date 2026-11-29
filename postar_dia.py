"""Rotina diária, passo 1: escolhe a oferta, gera a arte e a legenda, guarda tudo na branch de dados.

Uso: python3 postar_dia.py            (imprime o JSON que o agente leva ao Metricool como RASCUNHO)
Depois do Metricool: python3 postar_dia.py --registrar AAAA-MM-DD ID UUID
"""
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

import pipeline as pl
from artes.legenda import GANCHOS, legenda_oferta
from artes.render import baixar_foto, recortar_produto, arte_oferta
from ofertas import shopee
from ofertas.ranking import carregar_reprovadas, filtrar_e_ranquear, filtrar_fotos, registrar

TMP = Path("saida/rotina")


def gerar():
    historico = pl.ler_dados("historico.json", {})
    todas = shopee.buscar_ofertas()
    cand = filtrar_e_ranquear(todas, historico, reprovadas=carregar_reprovadas())
    cache = Path("saida/fotos")
    boas = filtrar_fotos(cand[:12], lambda url: min(baixar_foto(url, cache).size))
    if not boas:
        sys.exit("Nenhuma oferta boa hoje: nada foi gerado.")
    o = boas[0]
    quando = pl.data_do_post()
    dia = quando.date().isoformat()
    TMP.mkdir(parents=True, exist_ok=True)
    img_local = TMP / f"{dia}.jpg"
    arte_oferta(o, recortar_produto(o["foto"], cache), ("OFERTA", "DO DIA")).save(img_local, quality=94)
    rel = f"posts/{dia}/post.jpg"
    ag = {
        "dia": dia,
        "data_post": quando.strftime("%Y-%m-%dT%H:%M:%S"),
        "oferta": o,
        "preco_arte": o["preco"],
        "legenda": legenda_oferta(o, GANCHOS[quando.toordinal() % len(GANCHOS)], pl.HASHTAGS),
        "imagem": rel,
        "url_imagem": pl.url_publica(rel),
        "status": "gerado",
        "geracao": pl.agora_brt().isoformat(timespec="seconds"),
    }
    registrar([o], historico, caminho=TMP / "historico.json")
    pl.salvar_dados({rel: img_local, pl.caminho_agenda(dia): ag,
                     "historico.json": json.loads((TMP / "historico.json").read_text())},
                    f"Post do dia {dia}: {o['titulo'][:50]}")
    print(json.dumps({"agenda": pl.caminho_agenda(dia), "data_post": ag["data_post"],
                      "info_metricool": pl.info_metricool(ag)}, ensure_ascii=False, indent=1))


def registrar_metricool(dia, id_, uuid):
    ag = pl.ler_dados(pl.caminho_agenda(dia))
    ag.update({"metricool_id": id_, "metricool_uuid": uuid, "status": "agendado"})
    pl.salvar_dados({pl.caminho_agenda(dia): ag}, f"Metricool registrado para {dia}")
    print("registrado")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--registrar", nargs=3, metavar=("DIA", "ID", "UUID"))
    a = p.parse_args()
    registrar_metricool(*a.registrar) if a.registrar else gerar()
