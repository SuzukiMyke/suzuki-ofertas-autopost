"""Teste (só leitura): por que o link curto da Amazon (SiteStripe) não sai? Mostra o que a Amazon responde.

Uso no servidor:  cd ~/suzuki-ofertas-autopost && .venv/bin/python testar_sitestripe.py B09VLGXSKS
Não posta nada. Nunca imprime o cookie nem dados da conta: só código HTTP, tipo de resposta, nomes dos campos e o link curto.
"""
import json
import re
import sys

import requests

from ofertas import amazon
from ofertas.links import NAVEGADOR
from testar_sessao_ml import carregar_env


def main(asin):
    carregar_env()
    import os
    cookie = os.environ.get("AMAZON_SITESTRIPE_COOKIE", "")
    print("cookie presente:", bool(cookie), "| tamanho:", len(cookie))
    nomes = sorted({p.split("=", 1)[0].strip() for p in cookie.split(";") if "=" in p})
    print("nomes dos cookies que mantêm o login:", [n for n in nomes if n in ("at-acbbr", "sess-at-acbbr", "x-acbbr", "session-id", "ubid-acbbr")])
    for longa in (f"https://www.amazon.com.br/dp/{asin}", f"https://www.amazon.com.br/dp/{asin}?tag={os.environ.get('AMAZON_PARTNER_TAG', '')}"):
        r = requests.get(amazon.SITESTRIPE, timeout=30, allow_redirects=False,
                         params={"longUrl": longa, "marketplaceId": "526970"},
                         headers={"Cookie": cookie, "Accept": "application/json", "X-Requested-With": "XMLHttpRequest",
                                  "Referer": "https://www.amazon.com.br/", "User-Agent": NAVEGADOR})
        print("\nlongUrl:", longa.split("?")[0], "(com tag)" if "tag=" in longa else "(sem tag)")
        print("HTTP", r.status_code, "| tipo:", r.headers.get("Content-Type"), "| redireciona para:",
              (r.headers.get("Location") or "-").split("?")[0])
        try:
            j = r.json()
            print("campos da resposta:", sorted(j.keys()) if isinstance(j, dict) else type(j).__name__)
            print("shortUrl:", j.get("shortUrl") if isinstance(j, dict) else None)
            print("ok/erro:", {k: j.get(k) for k in ("ok", "isOk", "error", "errorMessage", "status") if isinstance(j, dict) and k in j})
        except ValueError:
            titulo = re.search(r"<title>(.*?)</title>", r.text, re.S)
            print("não é JSON. título da página:", (titulo.group(1).strip()[:80] if titulo else "-"), "| início:", json.dumps(r.text[:80]))
    tag = os.environ.get("AMAZON_PARTNER_TAG", "")
    print("\ntag configurada:", tag or "(vazia!)")
    longa = f"https://www.amazon.com.br/dp/{asin}?tag={tag}&linkCode=ogi&th=1&psc=1"
    for i in range(3):
        r = requests.get(amazon.SITESTRIPE, timeout=30, allow_redirects=False,
                         params={"longUrl": longa, "marketplaceId": "526970"},
                         headers={"Cookie": cookie, "Accept": "application/json", "X-Requested-With": "XMLHttpRequest",
                                  "Referer": "https://www.amazon.com.br/", "User-Agent": NAVEGADOR})
        try:
            curto = r.json().get("shortUrl")
        except ValueError:
            curto = None
        print(f"tentativa {i + 1}: HTTP {r.status_code} | shortUrl: {curto}")
        if curto:
            d = requests.get(curto, allow_redirects=False, timeout=20, headers={"User-Agent": NAVEGADOR})
            local = d.headers.get("Location") or ""
            print("   abre:", local.split("?")[0], "| tem a nossa tag:", f"tag={tag}" in local, "| HTTP", d.status_code)
            break
        import time
        time.sleep(2)
    print("\nlink curto pela função do bot:", amazon.link_curto(longa))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "B09VLGXSKS")
