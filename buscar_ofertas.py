"""Gera ofertas/AAAA-MM-DD.json com as melhores ofertas do dia.

Uso: python buscar_ofertas.py [--top 10] [--keyword texto]
Não grava o histórico: isso acontece quando uma oferta é de fato usada em post.
"""
import argparse
import json
from datetime import date
from pathlib import Path

from ofertas import shopee
from artes.render import baixar_foto
from ofertas.ranking import (carregar_historico, carregar_reprovadas, filtrar_e_ranquear,
                             filtrar_fotos)

p = argparse.ArgumentParser()
p.add_argument("--top", type=int, default=10)
p.add_argument("--keyword")
a = p.parse_args()

todas = shopee.buscar_ofertas(a.keyword)
candidatas = filtrar_e_ranquear(todas, carregar_historico(), reprovadas=carregar_reprovadas())
cache = Path("saida/fotos")
ranking = filtrar_fotos(candidatas[: a.top * 3], lambda url: min(baixar_foto(url, cache).size))[: a.top]
saida = Path("ofertas") / f"{date.today().isoformat()}.json"
saida.write_text(json.dumps(ranking, indent=1, ensure_ascii=False))
print(f"{len(todas)} buscadas, {len(ranking)} selecionadas -> {saida}")
for o in ranking:
    print(f"  R$ {o['preco']:>7.2f}  -{o['desconto_pct']:.0f}%  com {o['comissao_pct']:.1f}%  {o['titulo'][:60]}")
