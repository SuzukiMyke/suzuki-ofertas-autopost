"""Miolo da rotina diária: gerar post, guardar estado, decidir se o preço mudou demais.

Publica direto pela API da Meta, mas só depois do toque em "Aprovar" no Telegram.
Estado e imagens ficam na branch pública `claude/autopost-dados` (sem dado pessoal), porque cada
sessão agendada começa do zero e a imagem precisa de URL pública para a API do Instagram.
"""
import re
import json
import shutil
import threading
import subprocess
import tempfile
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

REPO = "SuzukiMyke/suzuki-ofertas-autopost"
BRANCH_DADOS = "claude/autopost-dados"
HORA_POST = 12            # hora (America/Sao_Paulo) da publicação
FUSO = "America/Sao_Paulo"
TOLERANCIA = 0.05         # variação de preço aceita antes de refazer/cancelar (decidido pelo dono)
DESCONTO_MIN = 10         # abaixo disso deixou de ser oferta
HORA_CARROSSEL = 18       # carrossel sai às 18h (horário de pico do perfil)
LIMITE_GERACAO_S = 3600   # tempo máximo para gerar um carrossel: o Claude lê os nomes de cada categoria e pode tentar várias (dono, 22/12/2026: pode demorar)
HASHTAGS = ["#achadinhos", "#ofertas", "#promoção", "#shopee"]


def url_publica(caminho: str) -> str:
    return f"https://raw.githubusercontent.com/{REPO}/{BRANCH_DADOS}/{caminho}"


# ---------- decisão de preço ----------
def decidir(preco_arte: float, atual: dict | None, tolerancia: float = TOLERANCIA) -> tuple[str, str]:
    """('manter'|'refazer'|'cancelar', motivo). `atual` é a oferta de agora (None = saiu do ar)."""
    if atual is None:
        return "cancelar", "produto fora do ar ou sem estoque"
    novo = atual["preco"]
    var = (novo - preco_arte) / preco_arte
    if abs(var) <= tolerancia:
        return "manter", f"preço quase igual (variação {var:+.1%})"
    if novo > preco_arte and atual["desconto_pct"] < DESCONTO_MIN:
        return "cancelar", f"preço subiu {var:+.1%} e deixou de ser oferta"
    return "refazer", f"preço mudou {var:+.1%}: de R$ {preco_arte:.2f} para R$ {novo:.2f}"


# ---------- repetição ----------
DIAS_SEM_PARECIDO = 30       # mesmo produto (anúncio parecido): não repete em 30 dias (dono, 19/12/2026: "não pode ficar repetindo produto em curto prazo")
DIAS_SEM_MESMO_TIPO = 14     # mesmo TIPO de item (3+ palavras de tipo em comum): não repete em 14 dias
PALAVRAS_MESMO_TIPO = 3      # com 2 palavras o catálogo secava: casa 63 -> 6, cozinha 51 -> 0 candidatos (medido no servidor em 21/12/2026); com 3 sobram 41 e 24


# Itens cujo nome sozinho já diz o tipo: 2 palavras não chegam às 3 da regra geral (26/12/2026: fita isolante, soquete e brocas voltaram 4 dias depois).
NOMES_DE_TIPO = ("fita isolante", "soquete", "broca", "trena")
NOMES_DE_TIPO_30 = ("mop", "limpa vidro", "roupeiro", "gancho", "kit viagem")   # 30/12/2026: voltaram depois dos 14 dias (ou 4, no roupeiro): 30 dias


def _nomes_de_tipo(titulo: str) -> set[str]:
    t = titulo.lower()
    return {n for n in NOMES_DE_TIPO + NOMES_DE_TIPO_30 if re.search(rf"\b{n}s?\b", t)}


def parecido_recente(o: dict, recentes: list[dict], hoje: date | None = None) -> bool:
    """True se já postamos algo do mesmo tipo (títulos parecidos) nos últimos dias."""
    from ofertas.ranking import _mesmo_produto, _tipo
    hoje = hoje or agora_brt().date()
    corte, corte_tipo = hoje - timedelta(days=DIAS_SEM_PARECIDO), hoje - timedelta(days=DIAS_SEM_MESMO_TIPO)
    tipo_o = _tipo(o["titulo"])
    for r in recentes:
        dia = date.fromisoformat(r["dia"])
        if dia >= corte and _mesmo_produto(o, {"titulo": r["titulo"]}):
            return True
        if dia >= corte_tipo and len(tipo_o & _tipo(r["titulo"])) >= PALAVRAS_MESMO_TIPO:
            return True
        comuns = _nomes_de_tipo(o["titulo"]) & _nomes_de_tipo(r["titulo"])
        if comuns and (dia >= corte_tipo or (dia >= corte and comuns & set(NOMES_DE_TIPO_30))):
            return True
    return False


# ---------- datas ----------
def agora_brt() -> datetime:
    """Hora de Brasília como datetime sem fuso (o container roda em UTC)."""
    return datetime.now(ZoneInfo(FUSO)).replace(tzinfo=None)


def data_do_post(agora: datetime | None = None, hora: int | None = None) -> datetime:
    """Próxima publicação às 12h (horário de Brasília, sem fuso no objeto): hoje se ainda der, senão amanhã."""
    agora = agora or agora_brt()
    alvo = agora.replace(hour=HORA_POST if hora is None else hora, minute=0, second=0, microsecond=0)
    return alvo if alvo - agora > timedelta(hours=1) else alvo + timedelta(days=1)


# ---------- aprovação e publicação ----------
def deve_publicar(ag: dict, agora: datetime) -> bool:
    """Só publica o que o dono aprovou, e só a partir da hora marcada. Nunca republica."""
    return ag.get("status") == "aprovado" and agora >= datetime.fromisoformat(ag["data_post"])


# ---------- estado na branch de dados ----------
def _git(*args, cwd=None):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


def _existe_remota() -> bool:
    try:
        _git("fetch", "origin", BRANCH_DADOS)
        return True
    except subprocess.CalledProcessError:
        return False


def ler_dados(caminho: str, padrao=None):
    """Lê um arquivo JSON da branch de dados; `padrao` se ainda não existir."""
    if not _existe_remota():
        return padrao
    try:
        return json.loads(_git("show", f"origin/{BRANCH_DADOS}:{caminho}"))
    except subprocess.CalledProcessError:
        return padrao


def baixar_dados(caminho: str, destino: Path) -> Path:
    """Copia um arquivo (ex.: imagem) da branch de dados para `destino`."""
    _existe_remota()
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(subprocess.run(["git", "show", f"origin/{BRANCH_DADOS}:{caminho}"],
                                       check=True, capture_output=True).stdout)
    return destino


_TRAVA_GIT = threading.Lock()  # o servidor grava de duas threads (botões e vídeos)


def salvar_dados(arquivos: dict[str, "Path | str | dict | None"], mensagem: str) -> None:
    """Grava arquivos na branch de dados e dá push. Valor: Path (copia), dict (JSON), str (texto) ou None (apaga)."""
    with _TRAVA_GIT:
        _salvar_dados(arquivos, mensagem)


def _salvar_dados(arquivos, mensagem):
    existe = _existe_remota()
    with tempfile.TemporaryDirectory() as tmp:
        wt = Path(tmp) / "wt"
        _git("worktree", "add", "--detach", str(wt), f"origin/{BRANCH_DADOS}" if existe else "HEAD")
        try:
            _git("checkout", "-B", BRANCH_DADOS, cwd=wt)
            for rel, conteudo in arquivos.items():
                alvo = wt / rel
                if conteudo is None:  # apagar arquivo ou pasta
                    shutil.rmtree(alvo, ignore_errors=True) if alvo.is_dir() else alvo.unlink(missing_ok=True)
                    continue
                alvo.parent.mkdir(parents=True, exist_ok=True)
                if isinstance(conteudo, Path):
                    shutil.copy(conteudo, alvo)
                elif isinstance(conteudo, dict) or isinstance(conteudo, list):
                    alvo.write_text(json.dumps(conteudo, indent=1, ensure_ascii=False), encoding="utf-8")
                else:
                    alvo.write_text(conteudo, encoding="utf-8")
            _git("add", "-A", cwd=wt)
            _git("-c", "user.name=autopost", "-c", "user.email=autopost@users.noreply.github.com",
                 "commit", "-m", mensagem, cwd=wt)
            _git("push", "-u", "origin", BRANCH_DADOS, cwd=wt)
        finally:
            _git("worktree", "remove", "--force", str(wt))


def listar_agendas(desde: date) -> list[str]:
    """Ids dos posts na fila (agenda/<id>.json) cujo dia (primeiros 10 caracteres do id) é >= `desde`."""
    if not _existe_remota():
        return []
    try:
        saida = _git("ls-tree", "--name-only", f"origin/{BRANCH_DADOS}", "agenda/")
    except subprocess.CalledProcessError:
        return []
    ids = [Path(l).stem for l in saida.split()]
    return sorted(i for i in ids if i[:10] >= desde.isoformat())


def listar_pastas(prefixo: str) -> list[str]:
    """Nomes das subpastas de `prefixo/` na branch de dados (ex.: 'videos')."""
    if not _existe_remota():
        return []
    try:
        saida = _git("ls-tree", "-d", "--name-only", f"origin/{BRANCH_DADOS}", f"{prefixo}/")
    except subprocess.CalledProcessError:
        return []
    return sorted(Path(l).name for l in saida.split())


def caminho_agenda(dia: date | str) -> str:
    return f"agenda/{dia}.json"
