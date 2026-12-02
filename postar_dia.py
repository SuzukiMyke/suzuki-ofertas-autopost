"""Rotina diária, passo 1: escolhe a oferta, gera a arte e a legenda, guarda tudo na branch de dados.

Uso: python3 postar_dia.py [--gancho "..."] [--indice N] [--prever]
  --prever: só gera a arte local para o agente olhar; sem prévia ao dono, sem salvar nada.
  Sem --prever: guarda e manda a prévia com botões Aprovar/Cancelar ao dono no Telegram.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

import pipeline as pl
import telegram_bot as tg
from artes.legenda import GANCHOS, legenda_oferta
from artes.original import arte_original, tem_cenario
from artes.render import baixar_foto
from ofertas import shopee
from ofertas.ranking import carregar_reprovadas, filtrar_e_ranquear, filtrar_fotos, registrar

TMP = Path("saida/rotina")


def gerar(agora=False, gancho=None, indice=0, prever=False, forcar=False):
    historico = pl.ler_dados("historico.json", {})
    todas = shopee.buscar_ofertas()
    recentes = pl.ler_dados("titulos_recentes.json", [])
    cand = [o for o in filtrar_e_ranquear(todas, historico, reprovadas=carregar_reprovadas())
            if not pl.parecido_recente(o, recentes)]
    cache = Path("saida/fotos")
    boas = filtrar_fotos(cand[:20], lambda url: min(baixar_foto(url, cache).size))
    # fundo liso (estúdio) pede cenário por IA, ainda não ativado: por ora ficam de fora
    sem = [o for o in boas if not tem_cenario(baixar_foto(o["foto"], cache))]
    boas = [o for o in boas if o not in sem]
    if sem:
        print(f"{len(sem)} oferta(s) com foto de fundo liso ficaram de fora (precisam de cenário por IA).")
    if not boas:
        sys.exit("Nenhuma oferta boa hoje: nada foi gerado.")
    if indice >= len(boas):
        sys.exit(f"Só há {len(boas)} ofertas boas hoje; índice {indice} não existe.")
    o = boas[indice]
    quando = pl.agora_brt().replace(second=0, microsecond=0) if agora else pl.data_do_post()
    dia = quando.date().isoformat()
    existente = pl.ler_dados(pl.caminho_agenda(dia)) if not prever else None
    if existente and existente.get("status") not in ("rejeitado", "cancelado", "falhou") and not forcar:
        sys.exit(f"Já existe post para {dia} (status {existente['status']}): nada a fazer. Use --forcar para refazer.")
    TMP.mkdir(parents=True, exist_ok=True)
    img_local = TMP / f"{dia}.jpg"
    arte_original(o, baixar_foto(o["foto"], cache)).save(img_local, quality=94)
    if prever:  # só para o agente OLHAR a arte (recorte quebrado? foto com pessoa?) antes de mandar ao dono
        print(f"PRÉVIA {img_local} | #{indice} | {o['id']} | {o['titulo'][:70]}")
        return
    rel = f"posts/{dia}/post.jpg"
    ag = {
        "dia": dia,
        "data_post": quando.strftime("%Y-%m-%dT%H:%M:%S"),
        "oferta": o,
        "preco_arte": o["preco"],
        "legenda": legenda_oferta(o, GANCHOS[quando.toordinal() % len(GANCHOS)], [h for h in pl.HASHTAGS if o["preco"] <= 100 or h != "#achadinhos"]),
        "imagem": rel,
        "url_imagem": pl.url_publica(rel),
        "gancho": gancho,
        "status": "aguardando",
        "geracao": pl.agora_brt().isoformat(timespec="seconds"),
    }
    registrar([o], historico, caminho=TMP / "historico.json")
    tg.pedir_aprovacao(dia, o, img_local, f"{dia} às {quando:%H:%M}")
    pl.salvar_dados({rel: img_local, pl.caminho_agenda(dia): ag,
                     "historico.json": json.loads((TMP / "historico.json").read_text()),
                     "titulos_recentes.json": recentes[-30:] + [{"dia": dia, "titulo": o["titulo"]}]},
                    f"Post do dia {dia}: {o['titulo'][:50]}")
    print(f"Prévia enviada ao dono. Post de {dia} às {quando:%H:%M} aguardando aprovação.")


if __name__ == "__main__":
    # --gancho "texto do topo da arte" (escrito pelo agente, até 10 palavras); --agora: só para teste
    gancho = sys.argv[sys.argv.index("--gancho") + 1] if "--gancho" in sys.argv else None
    indice = int(sys.argv[sys.argv.index("--indice") + 1]) if "--indice" in sys.argv else 0
    gerar(agora="--agora" in sys.argv, gancho=gancho, indice=indice, prever="--prever" in sys.argv, forcar="--forcar" in sys.argv)
