"""Serviço do PC do dono: gera o link curto OFICIAL da Amazon (SiteStripe) com um navegador só para isso.

Decidido pelo dono em 08/12/2026: não existe API da Amazon para link curto, e o cookie copiado para o servidor caía logo
(a sessão era usada em dois lugares). Aqui um Chrome com perfil PRÓPRIO fica logado na conta de afiliados; o servidor pede
o link curto por HTTP na rede de casa. Falhou ou PC desligado: o servidor posta com o link completo (nunca encurtador de terceiros).

Uso (no PC):
  python pc/amazon_curto_pc.py login    # abre o Chrome; o dono entra na conta de afiliados UMA vez
  python pc/amazon_curto_pc.py servir   # fica ouvindo o servidor (sem janela)
Variáveis: AMAZON_PC_TOKEN (obrigatória em `servir`), AMAZON_PC_PERMITIR (IP do servidor; vazio = qualquer da rede),
AMAZON_PC_PORTA (padrão 8765), AMAZON_PC_PERFIL (pasta do perfil).
"""
import json
import os
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

PERFIL = Path(os.environ.get("AMAZON_PC_PERFIL", str(Path.home() / ".suzuki-amazon-pc" / "perfil")))
SITE = "https://www.amazon.com.br"
MARKETPLACE = "526970"   # Amazon Brasil
JS = """async (u) => {
  const r = await fetch('/associates/sitestripe/getShortUrl?longUrl=' + encodeURIComponent(u) + '&marketplaceId=%s', {credentials: 'include'});
  return {status: r.status, texto: await r.text()};
}""" % MARKETPLACE


def _abrir(p, visivel: bool):
    ctx = p.chromium.launch_persistent_context(
        str(PERFIL), channel="chrome", headless=not visivel, no_viewport=visivel,
        ignore_default_args=["--enable-automation"], args=["--disable-blink-features=AutomationControlled"])
    return ctx, (ctx.pages[0] if ctx.pages else ctx.new_page())


def curto(page, url_longa: str) -> dict:
    """{'ok': True, 'curto': 'https://amzn.to/...'} ou {'ok': False, 'motivo': '...'}."""
    if not page.url.startswith(SITE):
        page.goto(SITE + "/", wait_until="domcontentloaded", timeout=45000)
    r = page.evaluate(JS, url_longa)
    if r["status"] != 200:
        return {"ok": False, "motivo": f"http {r['status']}"}
    try:
        c = json.loads(r["texto"]).get("shortUrl")
    except ValueError:   # página de login: a sessão caiu
        return {"ok": False, "motivo": "sessão caiu (entrar de novo com: login)"}
    return {"ok": True, "curto": c} if isinstance(c, str) and c.startswith("https://") else {"ok": False, "motivo": "sem shortUrl"}


def login() -> None:
    from playwright.sync_api import sync_playwright
    PERFIL.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        ctx, page = _abrir(p, visivel=True)
        page.goto("https://associados.amazon.com.br/", wait_until="domcontentloaded")
        print("Entre na conta de afiliados da Amazon na janela que abriu (com a verificação em duas etapas).")
        print("Marque 'manter conectado' se aparecer. Quando estiver DENTRO do painel, volte aqui e aperte Enter.")
        while True:
            input()
            resultado = None
            for _ in range(3):   # a Amazon às vezes ainda está navegando: espera e tenta de novo
                try:
                    page.wait_for_load_state("domcontentloaded", timeout=15000)
                    page.goto(SITE + "/", wait_until="domcontentloaded", timeout=30000)
                    resultado = curto(page, SITE + "/dp/B09VLGXSKS?tag=teste-20")
                    break
                except Exception as e:
                    print("(ainda carregando:", type(e).__name__, ")")
                    time.sleep(3)
            print("Teste:", resultado)
            if resultado and resultado.get("ok"):
                print("PRONTO: o login ficou salvo neste perfil. Pode fechar.")
                break
            print("Ainda não deu. Termine o login na janela e aperte Enter de novo.")
        ctx.close()


def servir() -> None:
    from playwright.sync_api import sync_playwright
    if sys.stdout is None:   # rodando com pythonw (sem janela): o que seria impresso vai para um arquivo de log
        sys.stdout = sys.stderr = open(PERFIL.parent / "servico.log", "a", buffering=1, encoding="utf-8")
    arquivo = PERFIL.parent / "token.txt"   # o token fica só neste PC e no ~/.suzuki.env do servidor
    token = os.environ.get("AMAZON_PC_TOKEN") or (arquivo.read_text().strip() if arquivo.exists() else "")
    permitido = os.environ.get("AMAZON_PC_PERMITIR", "")
    if not token:
        sys.exit("falta o token (AMAZON_PC_TOKEN ou o arquivo token.txt ao lado do perfil)")
    with sync_playwright() as p:
        estado = {"renovado": time.time()}
        navegador = {}

        def log(msg):
            print(time.strftime("[%d/%m %H:%M:%S] ") + msg, flush=True)

        def reabrir():
            """Fecha o que sobrou do navegador (se travou/morreu) e abre um novo no mesmo perfil (o login fica no perfil)."""
            try:
                if navegador.get("ctx"):
                    navegador["ctx"].close()
            except Exception:
                pass
            navegador["ctx"], navegador["page"] = _abrir(p, visivel=False)
            estado["renovado"] = time.time()

        def pedir(url_longa):
            """Link curto com autocura: falhou -> recarrega a página; falhou de novo -> reabre o navegador. Sem precisar reiniciar o PC."""
            if time.time() - estado["renovado"] > 1800:   # recarrega de vez em quando: mantém a sessão viva
                try:
                    navegador["page"].goto(SITE + "/", wait_until="domcontentloaded", timeout=45000)
                    estado["renovado"] = time.time()
                except Exception as e:
                    log(f"recarga periódica falhou ({type(e).__name__}): reabrindo o navegador")
                    reabrir()
            r = None
            for passo in ("direto", "recarregar", "reabrir"):
                try:
                    if passo == "recarregar":
                        navegador["page"].goto(SITE + "/", wait_until="domcontentloaded", timeout=45000)
                    elif passo == "reabrir":
                        reabrir()
                    r = curto(navegador["page"], url_longa)
                    if r.get("ok"):
                        if passo != "direto":
                            log(f"recuperou sozinho no passo '{passo}'")
                        return r
                    log(f"passo '{passo}': {r.get('motivo')}")
                    if str(r.get("motivo", "")).startswith("sessão caiu") and passo == "recarregar":
                        break   # login perdido: reabrir o navegador não adianta (só o comando login resolve)
                except Exception as e:
                    r = {"ok": False, "motivo": type(e).__name__}
                    log(f"passo '{passo}': erro {type(e).__name__}: {str(e)[:150]}")
            return r

        reabrir()

        class H(BaseHTTPRequestHandler):
            def _json(self, codigo, corpo):
                dados = json.dumps(corpo).encode()
                self.send_response(codigo)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(dados)))
                self.end_headers()
                self.wfile.write(dados)

            def do_GET(self):
                q = parse_qs(urlparse(self.path).query)
                if permitido and self.client_address[0] != permitido:
                    return self._json(403, {"ok": False, "motivo": "origem não permitida"})
                if (q.get("token") or [""])[0] != token:
                    return self._json(403, {"ok": False, "motivo": "token"})
                if urlparse(self.path).path == "/saude":   # teste de verdade: pede o link curto de um produto fixo (a Amazon devolve sempre o mesmo)
                    return self._json(200, pedir(SITE + "/dp/B09VLGXSKS?tag=teste-20"))
                if urlparse(self.path).path != "/curto" or not q.get("url"):
                    return self._json(404, {"ok": False, "motivo": "rota"})
                self._json(200, pedir(q["url"][0]))

            def log_message(self, *a):
                pass

        porta = int(os.environ.get("AMAZON_PC_PORTA", "8765"))
        log(f"ouvindo na porta {porta}")
        HTTPServer(("0.0.0.0", porta), H).serve_forever()


if __name__ == "__main__":
    {"login": login, "servir": servir}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: sys.exit(__doc__))()
