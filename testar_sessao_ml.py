"""Teste (só leitura): a página do produto aberta com a sessão do ML (ML_COOKIE) mostra preço e cupons do anúncio?

Uso no servidor:  cd ~/suzuki-ofertas-autopost && .venv/bin/python testar_sessao_ml.py https://meli.la/XXXX
Não posta nada e não mexe na conta. Nunca imprime o cookie, nome, e-mail ou endereço: só preço e trechos sobre cupom.
"""
import html
import os
import re
import sys
from pathlib import Path

import requests

from ofertas import mercadolivre as ml


def carregar_env():
    """Lê ~/.suzuki.env se as variáveis não estiverem no ambiente (o serviço carrega; o terminal não)."""
    arq = Path.home() / ".suzuki.env"
    if os.environ.get("ML_COOKIE") or not arq.exists():
        return
    for linha in arq.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*(?:export\s+)?([A-Z_][A-Z0-9_]*)\s*=\s*(.*)$", linha)
        if m:
            os.environ.setdefault(m.group(1), m.group(2).strip().strip('"').strip("'"))


def limpar(trecho: str) -> str:
    t = trecho.replace("\\u002F", "/")
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"\s+", " ", t).strip()


def main(link):
    carregar_env()
    if not os.environ.get("ML_COOKIE"):
        print("ML_COOKIE não encontrado no ~/.suzuki.env")
        return
    produto = ml.url_produto(link)
    print("produto:", produto)
    s = ml._sessao()
    r = s.get(produto, timeout=30)
    print("HTTP", r.status_code, "| caiu na verificação/login:", any(k in r.url for k in ("/gz/", "/jms/", "/login")))
    t = r.text
    print("parece logado:", bool(re.search(r'"(?:isLogged(?:In)?|logged)"\s*:\s*true', t)))
    precos = re.findall(r'<meta itemprop="price" content="([^"]+)"', t)
    print("preço na página (itemprop):", precos[:3])
    vistos = 0
    for m in re.finditer(r"(?i)cupom|cupón|coupon", t):
        trecho = limpar(t[max(0, m.start() - 160):m.start() + 200])
        if any(k in trecho.lower() for k in ("@", "nickname", "email", "e-mail", "endereço", "cep", "nav-icon", "source_page",
                                              "te compartieron", "inténtalo", "aplicar cupón")):
            continue
        if not re.search(r"\d", trecho):   # só trechos com número (%, R$): os que dizem quanto o cupom vale
            continue
        print("--- cupom:", trecho[:300])
        vistos += 1
        if vistos >= 12:
            break
    print("trechos de cupom com valor:", vistos)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "https://meli.la/2Aik7Q6")
