"""Ofertas da Amazon Brasil pela Creators API (sucessora da PA-API 5.0).

Formato conferido na documentação oficial em 02/12/2026 (affiliate-program.amazon.com/creatorsapi/docs):
- Token OAuth 2.0 (client_credentials) em api.amazon.com/auth/o2/token para a Versão 3.1 (América do Norte, inclui BR), escopo
  "creatorsapi::default", validade 1 h. Para outra versão (3.2 Europa, 3.3 Ásia) o endereço muda: ver TOKEN_POR_VERSAO.
- Busca: POST https://creatorsapi.amazon/catalog/v1/searchItems, cabeçalhos Authorization: Bearer, x-marketplace: www.amazon.com.br.
- Até 10 itens por chamada; limite inicial de 1 requisição por segundo e 8640 por dia.
Segredos só por variável de ambiente (nunca no código/git/log): AMAZON_CREATORS_CREDENTIAL_ID, AMAZON_CREATORS_CREDENTIAL_SECRET,
AMAZON_CREATORS_VERSION (padrão 3.1) e AMAZON_PARTNER_TAG. Sem elas o módulo fica DESLIGADO e devolve lista vazia.
Regras do programa de Associados: usar o link que a API devolve sem alterar parâmetros (detailPageURL); preço sempre da API
no momento, com o aviso "Preço sujeito a alteração"; o link vai só na DM/canal, nunca na legenda.
"""
import hashlib
import json
import os
import re
import time
from pathlib import Path

import requests

from ofertas.links import NAVEGADOR

MARKETPLACE = "www.amazon.com.br"
API = "https://creatorsapi.amazon/catalog/v1/searchItems"
TOKEN_POR_VERSAO = {"3.1": "https://api.amazon.com/auth/o2/token",
                    "3.2": "https://api.amazon.co.uk/auth/o2/token",
                    "3.3": "https://api.amazon.co.jp/auth/o2/token"}
RECURSOS = ["itemInfo.title", "images.primary.large", "offersV2.listings.price",
            "offersV2.listings.condition", "offersV2.listings.availability"]
BUSCAS_PADRAO = ["organizador", "cozinha", "acessórios celular", "garrafa térmica", "fone de ouvido", "ferramentas"]
INTERVALO = 1.1   # limite de 1 requisição por segundo
_token: dict = {"valor": None, "expira": 0.0}


def configurada() -> bool:
    return all(os.environ.get(v) for v in ("AMAZON_CREATORS_CREDENTIAL_ID", "AMAZON_CREATORS_CREDENTIAL_SECRET", "AMAZON_PARTNER_TAG"))


def _pegar_token() -> str:
    if _token["valor"] and time.time() < _token["expira"] - 60:
        return _token["valor"]
    url = TOKEN_POR_VERSAO.get(os.environ.get("AMAZON_CREATORS_VERSION", "3.1"), TOKEN_POR_VERSAO["3.1"])
    try:
        r = requests.post(url, timeout=30, json={
            "grant_type": "client_credentials", "scope": "creatorsapi::default",
            "client_id": os.environ["AMAZON_CREATORS_CREDENTIAL_ID"],
            "client_secret": os.environ["AMAZON_CREATORS_CREDENTIAL_SECRET"]})
        r.raise_for_status()
        corpo = r.json()
    except (requests.RequestException, ValueError) as e:   # a mensagem da biblioteca pode trazer detalhes: só o tipo
        raise RuntimeError(f"Amazon: falha ao obter token ({type(e).__name__})") from None
    _token["valor"], _token["expira"] = corpo["access_token"], time.time() + int(corpo.get("expires_in", 3600))
    return _token["valor"]


def _buscar(keywords: str, quantidade: int = 10, pagina: int = 1, min_desconto: int | None = None) -> list[dict]:
    corpo = {"keywords": keywords, "itemCount": quantidade, "itemPage": pagina, "marketplace": MARKETPLACE,
             "partnerTag": os.environ["AMAZON_PARTNER_TAG"], "resources": RECURSOS, "condition": "New"}
    if min_desconto:
        corpo["minSavingPercent"] = min_desconto
    try:
        r = requests.post(API, timeout=30, json=corpo, headers={
            "Authorization": f"Bearer {_pegar_token()}", "Content-Type": "application/json", "x-marketplace": MARKETPLACE})
        r.raise_for_status()
        return r.json().get("searchResult", {}).get("items") or []
    except (requests.RequestException, ValueError) as e:
        raise RuntimeError(f"Amazon: falha na busca ({type(e).__name__})") from None


def normalizar(item: dict) -> dict | None:
    """Formato comum às fontes. Sem foto, preço, link ou estoque: None (nunca inventar)."""
    listagens = (item.get("offersV2") or {}).get("listings") or []
    novas = [l for l in listagens if (l.get("condition") or {}).get("value", "New") == "New"
             and (l.get("availability") or {}).get("type", "IN_STOCK") in ("IN_STOCK", "IN_STOCK_SCARCE")]
    if not novas:
        return None
    lst = next((l for l in novas if l.get("isBuyBoxWinner")), novas[0])
    preco_info = lst.get("price") or {}
    preco = float((preco_info.get("money") or {}).get("amount") or 0)
    titulo = ((item.get("itemInfo") or {}).get("title") or {}).get("displayValue")
    foto = (((item.get("images") or {}).get("primary") or {}).get("large") or {}).get("url")
    if not (preco > 0 and titulo and foto and item.get("asin") and item.get("detailPageURL")):
        return None
    base = float(((preco_info.get("savingBasis") or {}).get("money") or {}).get("amount") or 0)
    pct = float((preco_info.get("savings") or {}).get("percentage") or 0)
    if not pct and base > preco:
        pct = round((1 - preco / base) * 100, 1)
    return {
        "fonte": "amazon", "id": f"amazon:{item['asin']}", "titulo": titulo, "foto": foto, "loja": "Amazon",
        "preco": preco, "preco_original": base if base > preco else None, "desconto_pct": pct,
        "link_produto": item["detailPageURL"], "link_afiliado": item["detailPageURL"],   # o link da API já leva a tag: não editar
        # formato comum às fontes: o ranking exige estes campos (sem eles: KeyError e a fonte inteira era ignorada, 07/12/2026); a API não os traz
        "comissao_pct": 0.0, "vendas": 0, "avaliacao": 0.0,
    }


_ASIN = re.compile(r"/(?:dp|gp/product|gp/aw/d|d)/([A-Z0-9]{10})(?:[/?#]|$)")
SITESTRIPE = "https://www.amazon.com.br/associates/sitestripe/getShortUrl"


class SemElegibilidade(RuntimeError):
    """A Amazon recusou a consulta porque a conta não está elegível (menos de 10 vendas em 30 dias, pela regra dela)."""


def buscar_por_asin(asin: str) -> dict | None:
    """Preço, título e foto atuais de um produto (getItems da Creators API)."""
    corpo = {"itemIds": [asin], "itemIdType": "ASIN", "marketplace": MARKETPLACE,
             "partnerTag": os.environ["AMAZON_PARTNER_TAG"], "resources": RECURSOS}
    try:
        r = requests.post(API.replace("searchItems", "getItems"), timeout=30, json=corpo, headers={
            "Authorization": f"Bearer {_pegar_token()}", "Content-Type": "application/json", "x-marketplace": MARKETPLACE})
        if r.status_code == 403 and "AssociateNotEligible" in r.text:
            raise SemElegibilidade("Amazon: a conta não está elegível para consultar o produto")
        r.raise_for_status()
        itens = (r.json().get("itemsResult") or {}).get("items") or []
    except (requests.RequestException, ValueError) as e:
        raise RuntimeError(f"Amazon: falha ao consultar o produto ({type(e).__name__})") from None
    return normalizar(itens[0]) if itens else None


def _arquivo_sessao() -> Path:
    return Path(os.environ.get("AMAZON_SESSAO_ARQ", str(Path.home() / ".suzuki-amazon-sessao.json")))


def _sessao_siteStripe() -> requests.Session:
    """Sessão da conta de associado. A Amazon troca os cookies de login a cada uso (Set-Cookie); se ficarmos com o
    cookie antigo, a sessão cai em horas. Por isso o frasco de cookies é guardado em arquivo (permissão 600) e
    atualizado depois de cada chamada. Quando o dono cola um cookie novo no ~/.suzuki.env, a sessão guardada é trocada."""
    env = os.environ.get("AMAZON_SITESTRIPE_COOKIE", "")
    origem = hashlib.sha256(env.encode()).hexdigest()
    cookies = {}
    try:
        guardado = json.loads(_arquivo_sessao().read_text(encoding="utf-8"))
        if guardado.get("origem") == origem:
            cookies = guardado.get("cookies") or {}
    except (OSError, ValueError):
        pass
    if not cookies:
        for parte in env.split(";"):
            nome, sep, valor = parte.strip().partition("=")
            if sep:
                cookies[nome.strip()] = valor.strip()
    s = requests.Session()
    s.headers.update({"User-Agent": NAVEGADOR, "Accept": "application/json", "X-Requested-With": "XMLHttpRequest",
                      "Referer": "https://www.amazon.com.br/"})
    for nome, valor in cookies.items():
        s.cookies.set(nome, valor, domain=".amazon.com.br", path="/")
    s._origem = origem
    return s


def _guardar_sessao(s: requests.Session) -> None:
    atuais = {c.name: c.value for c in s.cookies}
    if "at-acbbr" not in atuais:   # sem o marcador de login não é uma sessão logada: não sobrescreve a guardada
        return
    arq = _arquivo_sessao()
    arq.write_text(json.dumps({"origem": s._origem, "cookies": atuais}), encoding="utf-8")
    try:
        arq.chmod(0o600)
    except OSError:
        pass


_FORA_ATE = 0.0   # sessão da SiteStripe caída: não perde tempo tentando de novo até esta hora


_PC_FORA_ATE = 0.0


def _link_curto_pc(url_longa: str) -> str | None:
    """Link curto pelo serviço do PC do dono (pc/amazon_curto_pc.py: Chrome próprio, logado na conta de afiliados).
    Precisa de AMAZON_CURTO_PC_URL e AMAZON_CURTO_PC_TOKEN no servidor. PC desligado ou sessão caída: None (5 min de pausa)."""
    base, token = os.environ.get("AMAZON_CURTO_PC_URL", ""), os.environ.get("AMAZON_CURTO_PC_TOKEN", "")
    global _PC_FORA_ATE
    if not base or not token or time.time() < _PC_FORA_ATE:
        return None
    try:
        r = requests.get(base.rstrip("/") + "/curto", params={"url": url_longa, "token": token}, timeout=25)
        corpo = r.json() if r.status_code == 200 else {}
    except (requests.RequestException, ValueError):
        _PC_FORA_ATE = time.time() + 300
        return None
    curto = corpo.get("curto") if corpo.get("ok") else None
    if isinstance(curto, str) and curto.startswith("https://"):
        return curto
    _PC_FORA_ATE = time.time() + 300
    return None


def link_curto(url_longa: str) -> str | None:
    """Link curto oficial (o mesmo do botão 'Texto' da SiteStripe), feito com a sessão da conta de associado
    (AMAZON_SITESTRIPE_COOKIE, renovada sozinha a cada uso). Sem a sessão, ou se ela caiu, devolve None e quem chamou
    usa o link limpo com a nossa tag."""
    tag = os.environ.get("AMAZON_PARTNER_TAG", "")
    if not (os.environ.get("AMAZON_SITESTRIPE_COOKIE") or os.environ.get("AMAZON_CURTO_PC_URL")) or not tag:
        return None
    if f"tag={tag}" not in url_longa:   # o link curto guarda a URL como veio: sem a tag, sairia sem comissão
        url_longa = re.sub(r"([?&])tag=[^&]*&?", r"\1", url_longa).rstrip("?&")
        url_longa += ("&" if "?" in url_longa else "?") + f"tag={tag}"
    curto = _link_curto_pc(url_longa)
    if curto and _leva_a_tag(curto, tag):
        return curto
    global _FORA_ATE
    if time.time() < _FORA_ATE or not os.environ.get("AMAZON_SITESTRIPE_COOKIE"):
        return None
    s = _sessao_siteStripe()
    for tentativa in range(3):   # a Amazon às vezes responde 503 "Algo deu errado": tenta de novo
        if tentativa:
            time.sleep(2)
        try:
            r = s.get(SITESTRIPE, timeout=30, allow_redirects=False,
                      params={"longUrl": url_longa, "marketplaceId": "526970"})
            if r.status_code == 200:
                _guardar_sessao(s)   # cookies novos da Amazon: a sessão se renova
            curto = r.json().get("shortUrl") if r.status_code == 200 else None
        except (requests.RequestException, ValueError):   # sessão caída: a Amazon devolve a página de login
            curto = None
        if isinstance(curto, str) and curto.startswith("https://") and _leva_a_tag(curto, tag):
            return curto
    _FORA_ATE = time.time() + 1800   # 30 min sem tentar: o post sai logo com o link completo
    return None


def _leva_a_tag(curto: str, tag: str) -> bool:
    """Confere que o link curto abre o produto com a NOSSA tag (sem ela não há comissão)."""
    try:
        r = requests.get(curto, allow_redirects=False, stream=True, timeout=20, headers={"User-Agent": NAVEGADOR})
        r.close()
        return f"tag={tag}" in (r.headers.get("Location") or "")
    except requests.RequestException:
        return False


def ler_preco_pix(html: str, preco_api: float) -> float | None:
    """Preço à vista no Pix que a página mostra ("X% off à vista no Pix"); só vale se for menor que o da API."""
    if not re.search(r"\d+% off à vista", html):
        return None
    i = html.find('id="corePriceDisplay_desktop_feature_div"')
    trecho = html[i:i + 15000] if i >= 0 else ""
    inteiro, centavos = re.search(r'a-price-whole">([\d.]+)', trecho), re.search(r'a-price-fraction">(\d+)', trecho)
    if not (inteiro and centavos):
        return None
    valor = float(inteiro.group(1).replace(".", "") + "." + centavos.group(1))
    return valor if 0.5 * preco_api < valor < preco_api else None


def preco_pix(asin: str, preco_api: float) -> float | None:
    try:
        r = requests.get(f"https://www.amazon.com.br/dp/{asin}", timeout=30, headers={
            "User-Agent": NAVEGADOR, "Accept-Language": "pt-BR,pt;q=0.9", "Accept": "text/html,application/xhtml+xml"})
        return ler_preco_pix(r.text, preco_api) if r.status_code == 200 else None
    except requests.RequestException:
        return None


def converter(url: str) -> dict:
    """Link de outra pessoa (amzn.to, link.amazon ou longo) -> produto com o NOSSO link (curto quando possível)."""
    from ofertas.links import seguir
    m = _ASIN.search(url) or _ASIN.search(seguir(url))
    if not m:
        raise ValueError("não achei o código do produto (ASIN) nesse link da Amazon")
    if not configurada():
        raise RuntimeError("Amazon: faltam as chaves da Creators API no servidor")
    try:
        o = buscar_por_asin(m.group(1))
    except SemElegibilidade:
        # plano B (dono, 22/12/2026): sem a consulta, vale o que o outro canal postou (preço, nome e foto), com o NOSSO link
        o = {"fonte": "amazon", "id": f"amazon:{m.group(1)}", "titulo": None, "foto": None, "loja": "Amazon", "preco": None,
             "preco_original": None, "confia_no_post": True}
        return _com_nosso_link(o, f"https://www.amazon.com.br/dp/{m.group(1)}?tag={os.environ['AMAZON_PARTNER_TAG']}", m.group(1))
    if not o:
        raise ValueError("a Amazon não devolveu esse produto (indisponível ou sem estoque novo)")
    pix = preco_pix(m.group(1), o["preco"])
    if pix:   # a API só tem o preço cheio; o do Pix vem da página pública do produto
        o.update({"preco": pix, "pix": True, "preco_outros": o["preco"]})
    return _com_nosso_link(o, o["link_afiliado"], m.group(1))


def _com_nosso_link(o: dict, url_longa: str, asin: str) -> dict:
    """Põe no produto o NOSSO link: curto quando possível; senão o limpo com a nossa tag."""
    curto = link_curto(url_longa)
    o["link_curto_ok"] = bool(curto)
    # sem a sessão da SiteStripe: link limpo do produto com a nossa tag (metade do tamanho e não depende de sessão)
    o["link_afiliado"] = curto or f"https://www.amazon.com.br/dp/{asin}?tag={os.environ['AMAZON_PARTNER_TAG']}"
    return o


def buscar_ofertas(buscas: list[str] | None = None, min_desconto: int = 15, dormir=time.sleep) -> list[dict]:
    """Desligada (sem chaves) devolve []. Falha de uma busca é ignorada; sem repetir produto."""
    if not configurada():
        return []
    saida, vistos = [], set()
    for i, kw in enumerate(buscas or BUSCAS_PADRAO):
        if i:
            dormir(INTERVALO)
        try:
            itens = _buscar(kw, min_desconto=min_desconto)
        except RuntimeError as e:
            print(f"[amazon] busca '{kw}' ignorada: {e}")
            continue
        for it in itens:
            o = normalizar(it)
            if o and o["id"] not in vistos:
                vistos.add(o["id"])
                saida.append(o)
    return saida
