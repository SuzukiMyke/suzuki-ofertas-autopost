"""Gera a mesma oferta nos 3 estilos (A, B, C) em saida/estilos/. Uso: python gerar_estilos.py [indice]"""
import json
import sys
from datetime import date
from pathlib import Path

from artes.estilos import arte_a, arte_b, arte_c
from artes.render import recortar_produto

ofertas = json.loads(Path(f"ofertas/{date.today().isoformat()}.json").read_text())
o = ofertas[int(sys.argv[1]) if len(sys.argv) > 1 else 0]
rec = recortar_produto(o["foto"], Path("saida/fotos"))
saida = Path("saida/estilos")
saida.mkdir(parents=True, exist_ok=True)
for nome, fn in (("A_azul", arte_a), ("B_estudio", arte_b), ("C_promocao", arte_c)):
    fn(o, rec).save(saida / f"{nome}.jpg", quality=94)
print("ok", saida)
