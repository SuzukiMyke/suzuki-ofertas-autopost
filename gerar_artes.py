"""Etapa 2: gera 3 posts de oferta única + 1 carrossel em saida/AAAA-MM-DD/.

Uso: python gerar_artes.py [ofertas/AAAA-MM-DD.json]
"""
import json
import sys
from datetime import date
from pathlib import Path

from artes.legenda import GANCHOS, legenda_carrossel, legenda_oferta
from artes.render import arte_capa, arte_final, arte_oferta, baixar_foto

arq = Path(sys.argv[1] if len(sys.argv) > 1 else f"ofertas/{date.today().isoformat()}.json")
ofertas = json.loads(arq.read_text())
saida = Path("saida") / arq.stem
cache = Path("saida/fotos")
saida.mkdir(parents=True, exist_ok=True)

legendas = []
tags = ["#achadinhos", "#ofertas", "#promoção", "#shopee"]

# 3 posts de oferta única (3 melhores do ranking)
for i, o in enumerate(ofertas[:3], 1):
    arte_oferta(o, baixar_foto(o["foto"], cache)).save(saida / f"oferta{i}.jpg", quality=92)
    legendas.append((f"oferta{i}", legenda_oferta(o, GANCHOS[(i - 1) % len(GANCHOS)], tags)))

# carrossel Top 5 até R$ 100 (já ordenado pelo ranking)
top5 = [o for o in ofertas if o["preco"] <= 100][:5]
arte_capa(["TOP 5", "ACHADINHOS", "ATÉ R$ 100"], "Os preços estão absurdos 👇".replace(" 👇", "")).save(
    saida / "carrossel_0_capa.jpg", quality=92)
for i, o in enumerate(top5, 1):
    arte_oferta(o, baixar_foto(o["foto"], cache), posicao=i).save(saida / f"carrossel_{i}.jpg", quality=92)
arte_final().save(saida / f"carrossel_{len(top5) + 1}_final.jpg", quality=92)
legendas.append(("carrossel", legenda_carrossel(top5, "5 achadinhos até R$ 100 que valem cada centavo 🔥", tags)))

(saida / "legendas.md").write_text(
    "\n\n---\n\n".join(f"## {nome}\n\n{txt}" for nome, txt in legendas), encoding="utf-8")
print(f"Artes em {saida}/")
