"""Vídeos de tutorial: o dono manda o LINK ao bot do Telegram; o servidor assiste e guarda um relatório pequeno.

Fluxo: link -> fila -> yt-dlp (título, legenda e vídeo em baixa resolução) -> quadros (ffmpeg) -> transcrição
(legenda pronta, ou faster-whisper local se não houver) -> relatório em `videos/<data>-<id>/` no REPOSITÓRIO PRIVADO de
conhecimento (clone local em CONHECIMENTO_DIR; nunca no repositório público) -> aviso no Telegram. O vídeo baixado e a pasta de trabalho são APAGADOS no fim (mesmo se der erro).
Limpeza: relatórios com mais de 14 dias saem do repositório de conhecimento.
Roda no servidor do dono (internet livre). Nada de segredo neste arquivo nem nos logs.
"""
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from datetime import date, datetime, timedelta
from pathlib import Path

import telegram_bot as tg

RAIZ = Path(__file__).parent
DIAS_GUARDAR = 14
MAX_QUADROS = 12
MAX_MIN_COM_VIDEO = 40       # acima disso não baixa o vídeo (nem tira quadros): só legenda pronta ou o áudio
MAX_MIN_SO_AUDIO = 120       # vídeo longo sem legenda: baixa só o áudio até este limite e transcreve
ESPACO_MINIMO_GB = 5
MAX_FRASES_DESC = 1500
FILA: "queue.Queue[str]" = queue.Queue()
_TRAVA_FILA = threading.Lock()


def _arquivo_fila() -> Path:
    return Path(os.environ.get("FILA_VIDEOS", str(Path.home() / ".suzuki-fila-videos.json")))


def _ler_fila_salva() -> list[str]:
    try:
        return [u for u in json.loads(_arquivo_fila().read_text(encoding="utf-8")) if isinstance(u, str)]
    except (OSError, ValueError):
        return []


def _gravar_fila_salva(links: list[str]) -> None:
    arq = _arquivo_fila()
    tmp = arq.with_suffix(".tmp")
    tmp.write_text(json.dumps(links, ensure_ascii=False), encoding="utf-8")
    tmp.replace(arq)  # troca atômica: nunca fica um arquivo pela metade


def _guardar(url: str) -> bool:
    """Põe o link na lista salva (sobrevive a reinício). False se já estava lá."""
    with _TRAVA_FILA:
        salvos = _ler_fila_salva()
        if url in salvos:
            return False
        _gravar_fila_salva(salvos + [url])
        return True


def _concluir(url: str) -> None:
    with _TRAVA_FILA:
        _gravar_fila_salva([u for u in _ler_fila_salva() if u != url])


# ---------- repositório privado de conhecimento ----------
_TRAVA_REPO = threading.Lock()


def _repo() -> Path:
    d = os.environ.get("CONHECIMENTO_DIR", "")
    if not d or not (Path(d) / ".git").exists():
        raise RuntimeError("repositório privado de conhecimento não configurado (CONHECIMENTO_DIR)")
    return Path(d)


def _git(repo: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        raise RuntimeError(f"git {args[0]} falhou: {r.stderr.strip()[-160:]}")
    return r.stdout


def gravar_privado(arquivos: dict, mensagem: str) -> None:
    """Grava no repositório privado e dá push. Valor: Path (copia), str (texto) ou None (apaga arquivo/pasta)."""
    repo = _repo()
    with _TRAVA_REPO:
        _git(repo, "pull", "--rebase", "-q")
        for rel, cont in arquivos.items():
            alvo = repo / rel
            if cont is None:
                shutil.rmtree(alvo, ignore_errors=True) if alvo.is_dir() else alvo.unlink(missing_ok=True)
                continue
            alvo.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(cont, alvo) if isinstance(cont, Path) else alvo.write_text(cont, encoding="utf-8")
        _git(repo, "add", "-A")
        if not _git(repo, "status", "--porcelain").strip():
            return
        _git(repo, "-c", "user.name=autopost", "-c", "user.email=autopost@users.noreply.github.com", "commit", "-q", "-m", mensagem)
        _git(repo, "push", "-q")


def listar_relatorios() -> list[str]:
    pasta = _repo() / "videos"
    return sorted(p.name for p in pasta.iterdir() if p.is_dir()) if pasta.exists() else []


# ---------- links ----------
def extrair_links(textos: list[str]) -> list[str]:
    links = []
    for t in textos:
        for u in re.findall(r"https?://[^\s<>\"']+", t):
            u = u.rstrip(".,;)")
            if u not in links:
                links.append(u)
    return links


def enfileirar(textos: list[str]) -> None:
    """Chamado com as mensagens do dono: cada link entra na fila e o dono é avisado."""
    for u in extrair_links(textos):
        if not _guardar(u):
            _avisar("🎬 Esse link já está na fila.")
            continue
        FILA.put(u)
        _avisar(f"🎬 Recebi o link e coloquei na fila ({FILA.qsize()} na fila).")


def _avisar(texto: str) -> None:
    try:
        tg.avisar_dono(texto)
    except Exception:  # aviso nunca derruba o processamento
        pass


# ---------- legenda (WebVTT) ----------
def _segundos(tempo: str) -> float:
    partes = tempo.replace(",", ".").split(":")
    h, m, s = ([0] * (3 - len(partes)) + [float(p) for p in partes])
    return h * 3600 + m * 60 + s


def ler_vtt(texto: str) -> list[tuple[float, str]]:
    """[(segundo, frase)] sem etiquetas e sem a repetição das legendas 'rolantes' do YouTube
    (cada bloco traz a linha anterior + a nova: fica só a nova)."""
    saida, ultima_linha = [], ""
    for bloco in re.split(r"\n\s*\n", texto):
        linhas = [l for l in bloco.strip().splitlines() if l.strip()]
        for i, l in enumerate(linhas):
            m = re.match(r"(\d[\d:.,]*)\s*-->\s*(\d[\d:.,]*)", l)
            if not m:
                continue
            falas = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", x)).strip() for x in linhas[i + 1:]]
            falas = [f for f in falas if f]
            if not falas:
                break
            novas = falas[1:] if len(falas) > 1 and falas[0] == ultima_linha else falas
            if novas != [ultima_linha]:
                saida.append((_segundos(m.group(1)), " ".join(novas)))
            ultima_linha = falas[-1]
            break
    return saida


def mmss(seg: float) -> str:
    seg = int(seg)
    return f"{seg // 60:02d}:{seg % 60:02d}"


# ---------- quadros ----------
def instantes_quadros(duracao: float, maximo: int = MAX_QUADROS) -> list[float]:
    """Momentos espalhados pelo vídeo (do começo, com mais peso no início, onde o gancho aparece)."""
    if duracao <= 0:
        return [0.0]
    n = max(1, min(maximo, int(duracao // 5) + 1))
    return [round(duracao * (i + 0.5) / n, 2) for i in range(n)]


def medir_duracao(video: Path) -> float:
    """Duração real do arquivo (para quando o site não informa); 0 se não conseguir."""
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                           capture_output=True, text=True, timeout=60)
        return float(r.stdout.strip() or 0)
    except (OSError, ValueError, subprocess.SubprocessError):
        return 0.0


def extrair_quadros(video: Path, duracao: float, destino: Path) -> list[tuple[float, Path]]:
    destino.mkdir(parents=True, exist_ok=True)
    quadros = []
    for k, t in enumerate(instantes_quadros(duracao), 1):
        arq = destino / f"quadro_{k:02d}_{mmss(t).replace(':', 'm')}s.jpg"
        r = subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(t), "-i", str(video), "-frames:v", "1",
                            "-vf", "scale=480:-2", "-q:v", "6", str(arq)], capture_output=True, timeout=120)
        if r.returncode == 0 and arq.exists():
            quadros.append((t, arq))
    return quadros


# ---------- transcrição ----------
def transcrever_fala(video: Path, pasta: Path) -> list[tuple[float, str]]:
    wav = pasta / "audio.wav"
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", str(wav)],
                       capture_output=True, timeout=600)
    if r.returncode != 0 or not wav.exists():
        raise RuntimeError("não consegui extrair o áudio do vídeo")
    r = subprocess.run(["nice", "-n", "10", sys.executable, str(RAIZ / "transcrever.py"), str(wav)],
                       capture_output=True, text=True, timeout=3 * 3600)
    if r.returncode != 0:
        raise RuntimeError("falha na transcrição da fala: " + r.stderr.strip()[-200:])
    return [(float(a), b) for a, b in json.loads(r.stdout)]


# ---------- relatório ----------
def montar_relatorio(info: dict, url: str, trecho: list[tuple[float, str]], fonte: str,
                     quadros: list[tuple[float, Path]]) -> str:
    desc = (info.get("description") or "").strip()[:MAX_FRASES_DESC]
    linhas = [f"# {info.get('title') or 'Vídeo sem título'}", "",
              f"- **Link:** {url}", f"- **Canal:** {info.get('uploader') or info.get('channel') or '?'}",
              f"- **Duração:** {mmss(info.get('duration') or 0)}", f"- **Data do vídeo:** {info.get('upload_date') or '?'}",
              f"- **Processado em:** {datetime.now():%d/%m/%Y %H:%M}", f"- **Transcrição:** {fonte}", ""]
    if desc:
        linhas += ["## Descrição do autor", "", desc, ""]
    linhas += ["## O que é dito (com tempo)", ""]
    linhas += [f"[{mmss(t)}] {f}" for t, f in trecho] or ["(sem fala ou legenda disponível)"]
    if quadros:
        linhas += ["", "## Quadros (imagens reduzidas)", ""]
        linhas += [f"- `{q.name}` (aos {mmss(t)})" for t, q in quadros]
    return "\n".join(linhas) + "\n"


def _id_pasta(info: dict) -> str:
    vid = re.sub(r"[^A-Za-z0-9_-]", "", str(info.get("id") or "video"))[:20] or "video"
    return f"{date.today().isoformat()}-{vid}"


# ---------- processamento ----------
def _yt(args: list[str], timeout=1800) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-m", "yt_dlp", "--no-playlist", "--no-warnings", *args],
                          capture_output=True, text=True, timeout=timeout)


def processar(url: str) -> str:
    """Processa um link e devolve o nome da pasta do relatório. Apaga tudo o que baixou."""
    _repo()  # sem o repositório privado configurado, nem começa (nada de cair no repositório público)
    livre = shutil.disk_usage(tempfile.gettempdir()).free / 1e9
    if livre < ESPACO_MINIMO_GB:
        raise RuntimeError(f"pouco espaço em disco ({livre:.1f} GB livres)")
    pasta = Path(tempfile.mkdtemp(prefix="video-"))
    try:
        r = _yt(["--skip-download", "--dump-single-json", url], timeout=300)
        if r.returncode != 0:  # falha passageira é comum (Instagram): tenta mais uma vez
            time.sleep(5)
            r = _yt(["--skip-download", "--dump-single-json", url], timeout=300)
        if r.returncode != 0:
            motivo = (r.stderr.strip().splitlines() or ["sem detalhe"])[-1][:200]
            raise RuntimeError(f"não consegui abrir o link: {motivo}")
        info = json.loads(r.stdout)
        duracao = float(info.get("duration") or 0)
        _yt(["--skip-download", "--write-subs", "--write-auto-subs", "--sub-langs", "pt.*,en.*", "--sub-format", "vtt",
             "-o", str(pasta / "legenda"), url], timeout=300)
        vtts = sorted(pasta.glob("legenda*.vtt"), key=lambda p: (".pt" not in p.name, p.name))
        trecho, fonte = [], ""
        if vtts:
            trecho, fonte = ler_vtt(vtts[0].read_text(encoding="utf-8", errors="replace")), f"legenda pronta ({vtts[0].suffixes[-2].lstrip('.')})"
        quadros: list[tuple[float, Path]] = []
        if duracao <= MAX_MIN_COM_VIDEO * 60:  # duração 0 = o site não informou: baixa (limite de 400 MB) e mede
            r = _yt(["-f", "bv*[height<=480]+ba/b[height<=480]/b", "--max-filesize", "400M",
                     "-o", str(pasta / "video.%(ext)s"), url], timeout=3600)
            arquivos = [p for p in pasta.glob("video.*")]
            if arquivos:
                video = arquivos[0]
                duracao = duracao or medir_duracao(video)
                info.setdefault("duration", duracao)
                quadros = extrair_quadros(video, duracao, pasta / "quadros")
                if not trecho:
                    trecho, fonte = transcrever_fala(video, pasta), "transcrição local (faster-whisper)"
                video.unlink(missing_ok=True)  # o vídeo nunca fica guardado
        elif not trecho:
            if not duracao or duracao > MAX_MIN_SO_AUDIO * 60:
                raise RuntimeError(f"vídeo longo (mais de {MAX_MIN_SO_AUDIO} min) e sem legenda pronta")
            _yt(["-f", "ba/b", "--max-filesize", "300M", "-o", str(pasta / "video.%(ext)s"), url], timeout=3600)
            arquivos = list(pasta.glob("video.*"))
            if not arquivos:
                raise RuntimeError("não consegui baixar o áudio do vídeo longo")
            trecho, fonte = transcrever_fala(arquivos[0], pasta), "transcrição local do áudio (faster-whisper)"
            arquivos[0].unlink(missing_ok=True)
        nome = _id_pasta(info)
        arquivos = {f"videos/{nome}/relatorio.md": montar_relatorio(info, url, trecho, fonte or "nenhuma", quadros)}
        arquivos.update({f"videos/{nome}/{q.name}": q for _, q in quadros})
        gravar_privado(arquivos, f"Vídeo processado: {str(info.get('title'))[:60]}")
        return nome
    finally:
        shutil.rmtree(pasta, ignore_errors=True)


def trabalhar() -> None:
    """Thread de fundo: um vídeo por vez."""
    while True:
        url = FILA.get()
        try:
            nome = processar(url)
            _avisar(f"✅ Vídeo processado: {nome}\nPode me pedir para estudá-lo.")
        except Exception as e:
            _avisar(f"⚠️ Não consegui processar o vídeo: {tg_limpo(e)}")
        finally:
            _concluir(url)  # processou ou deu erro: sai da lista salva (o dono é avisado do erro e pode reenviar)
            FILA.task_done()


def tg_limpo(e: Exception) -> str:
    return str(e).replace("\n", " ")[:200]


def iniciar() -> threading.Thread:
    pendentes = _ler_fila_salva()  # links que estavam na fila quando o servidor parou
    for u in pendentes:
        FILA.put(u)
    if pendentes:
        _avisar(f"🎬 Servidor reiniciou: retomei {len(pendentes)} vídeo(s) que estavam na fila.")
    t = threading.Thread(target=trabalhar, daemon=True, name="videos")
    t.start()
    return t


# ---------- limpeza ----------
def pastas_vencidas(nomes: list[str], hoje: date | None = None, dias: int = DIAS_GUARDAR) -> list[str]:
    corte = (hoje or date.today()) - timedelta(days=dias)
    velhas = []
    for n in nomes:
        try:
            if date.fromisoformat(n[:10]) < corte:
                velhas.append(n)
        except ValueError:
            continue
    return velhas


def limpar_antigos() -> int:
    velhas = pastas_vencidas(listar_relatorios())
    if velhas:
        gravar_privado({f"videos/{n}": None for n in velhas}, f"Limpeza: {len(velhas)} relatório(s) de vídeo antigos")
    return len(velhas)
