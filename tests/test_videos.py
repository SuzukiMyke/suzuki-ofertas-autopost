import subprocess
import tempfile
from datetime import date
from pathlib import Path

import pytest

import videos

VTT = """WEBVTT

00:00:00.000 --> 00:00:02.000
Olá pessoal

00:00:02.000 --> 00:00:04.000
Olá pessoal
hoje eu vou mostrar

00:00:04.000 --> 00:00:06.000
<c>hoje eu vou mostrar</c>
um gancho forte
"""


def test_links_do_texto_sem_repetir_e_sem_pontuacao():
    t = ["olha isso https://youtu.be/abc123, e também (https://www.instagram.com/reel/XyZ/).", "https://youtu.be/abc123"]
    assert videos.extrair_links(t) == ["https://youtu.be/abc123", "https://www.instagram.com/reel/XyZ/"]
    assert videos.extrair_links(["sem link aqui"]) == []


def test_legenda_vtt_tira_etiquetas_e_repeticao():
    r = videos.ler_vtt(VTT)
    textos = [f for _, f in r]
    assert textos == ["Olá pessoal", "hoje eu vou mostrar", "um gancho forte"]
    assert "<c>" not in " ".join(textos)
    assert " ".join(textos).count("hoje eu vou mostrar") == 1  # legenda rolante não repete
    assert r[0][0] == 0.0 and r[-1][0] == 4.0


def test_quadros_espalhados_e_no_maximo_12():
    q = videos.instantes_quadros(600)
    assert len(q) == videos.MAX_QUADROS and q == sorted(q) and 0 < q[0] < q[-1] < 600
    assert len(videos.instantes_quadros(3)) == 1 and videos.instantes_quadros(0) == [0.0]


def test_limpeza_so_apaga_o_que_passou_de_14_dias():
    nomes = ["2026-11-01-abc", "2026-11-20-def", "2026-11-15-ghi", "2026-11-16-jkl", "estranho"]
    assert videos.pastas_vencidas(nomes, hoje=date(2026, 11, 30)) == ["2026-11-01-abc", "2026-11-15-ghi"]  # 14 dias exatos ainda fica


def test_relatorio_tem_titulo_link_fala_com_tempo_e_quadros(tmp_path):
    info = {"title": "Gancho em 3 segundos", "uploader": "Canal X", "duration": 125, "upload_date": "20261001"}
    q = [(5.0, tmp_path / "quadro_01_00m05s.jpg")]
    rel = videos.montar_relatorio(info, "https://youtu.be/x", [(3.0, "primeira frase")], "legenda pronta", q)
    assert rel.startswith("# Gancho em 3 segundos") and "https://youtu.be/x" in rel and "[00:03] primeira frase" in rel
    assert "quadro_01_00m05s.jpg" in rel and "02:05" in rel


def test_extrai_quadros_de_um_video_de_verdade(tmp_path):
    v = tmp_path / "t.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=10:duration=8",
                    "-pix_fmt", "yuv420p", str(v)], check=True)
    r = videos.extrair_quadros(v, 8, tmp_path / "q")
    assert len(r) == len(videos.instantes_quadros(8)) and all(p.exists() and p.stat().st_size > 0 for _, p in r)


def tmp_path_repo(monkeypatch):
    d = Path(tempfile.mkdtemp())
    subprocess.run(["git", "init", "-q", str(d)], check=True)
    return d


def test_pasta_de_trabalho_some_mesmo_quando_da_erro(monkeypatch):
    antes = set(Path(tempfile.gettempdir()).glob("video-*"))
    monkeypatch.setenv("CONHECIMENTO_DIR", str(tmp_path_repo(monkeypatch)))
    monkeypatch.setattr(videos, "_yt", lambda args, timeout=0: subprocess.CompletedProcess(args, 1, "", "erro"))
    with pytest.raises(RuntimeError, match="não consegui abrir"):
        videos.processar("https://exemplo.com/video")
    assert set(Path(tempfile.gettempdir()).glob("video-*")) == antes


def test_mensagens_do_dono_viram_fila_e_aviso(monkeypatch, tmp_path):
    monkeypatch.setenv("FILA_VIDEOS", str(tmp_path / "fila.json"))
    avisos = []
    monkeypatch.setattr(videos.tg, "avisar_dono", lambda t: avisos.append(t))
    while not videos.FILA.empty():
        videos.FILA.get_nowait()
    videos.enfileirar(["oi", "veja https://youtu.be/abc"])
    assert videos.FILA.get_nowait() == "https://youtu.be/abc" and len(avisos) == 1 and "fila" in avisos[0]


def _repo_com_remoto(tmp_path, monkeypatch):
    bare = tmp_path / "remoto.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True)
    clone = tmp_path / "conhecimento"
    subprocess.run(["git", "clone", "-q", str(bare), str(clone)], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(clone), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "ini"], check=True)
    subprocess.run(["git", "-C", str(clone), "push", "-q", "origin", "HEAD:main"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(clone), "branch", "-q", "--set-upstream-to=origin/main"], check=True, capture_output=True)
    monkeypatch.setenv("CONHECIMENTO_DIR", str(clone))
    return bare, clone


def test_relatorio_vai_para_o_repositorio_privado_e_a_limpeza_apaga(tmp_path, monkeypatch):
    bare, clone = _repo_com_remoto(tmp_path, monkeypatch)
    q = tmp_path / "quadro.jpg"
    q.write_bytes(b"jpg")
    novo = f"{date.today().isoformat()}-novo"  # data fixa vencia depois de DIAS_GUARDAR
    videos.gravar_privado({"videos/2026-01-01-velho/relatorio.md": "# velho", "videos/2026-01-01-velho/quadro.jpg": q}, "novo")
    videos.gravar_privado({f"videos/{novo}/relatorio.md": "# novo"}, "novo2")
    no_remoto = subprocess.run(["git", "-C", str(bare), "ls-tree", "-r", "--name-only", "main"], capture_output=True, text=True).stdout
    assert "videos/2026-01-01-velho/quadro.jpg" in no_remoto and f"videos/{novo}/relatorio.md" in no_remoto
    assert videos.listar_relatorios() == ["2026-01-01-velho", novo]
    assert videos.limpar_antigos() == 1
    no_remoto = subprocess.run(["git", "-C", str(bare), "ls-tree", "-r", "--name-only", "main"], capture_output=True, text=True).stdout
    assert "velho" not in no_remoto and novo in no_remoto


def test_sem_repositorio_privado_configurado_nao_processa_nada(monkeypatch):
    monkeypatch.delenv("CONHECIMENTO_DIR", raising=False)
    with pytest.raises(RuntimeError, match="não configurado"):
        videos.processar("https://youtu.be/x")


def test_fila_sobrevive_a_reinicio_e_nao_repete_link(monkeypatch, tmp_path):
    monkeypatch.setenv("FILA_VIDEOS", str(tmp_path / "fila.json"))
    avisos = []
    monkeypatch.setattr(videos.tg, "avisar_dono", lambda t: avisos.append(t))
    while not videos.FILA.empty():
        videos.FILA.get_nowait()
    videos.enfileirar(["https://youtu.be/a", "https://youtu.be/b"])
    videos.enfileirar(["mandei de novo https://youtu.be/a"])  # em outra mensagem: não entra duas vezes
    assert videos.FILA.qsize() == 2 and any("já está na fila" in a for a in avisos)
    # "reinício": a fila em memória some, o arquivo fica
    while not videos.FILA.empty():
        videos.FILA.get_nowait()
    monkeypatch.setattr(videos.threading, "Thread", lambda **k: type("T", (), {"start": lambda self: None})())
    videos.iniciar()
    assert [videos.FILA.get_nowait(), videos.FILA.get_nowait()] == ["https://youtu.be/a", "https://youtu.be/b"]
    videos._concluir("https://youtu.be/a")
    assert videos._ler_fila_salva() == ["https://youtu.be/b"]


def test_resumo_ia_usa_so_texto_sem_ferramentas_e_nao_quebra(monkeypatch):
    chamadas = []
    class R: returncode, stdout = 0, " 1) Trata de X\n2) Ideia Y \n"
    def falso(cmd, **kw):
        chamadas.append((cmd, kw)); return R()
    monkeypatch.setattr(videos.subprocess, "run", falso)
    assert videos.resumo_ia("relatório de teste") == "1) Trata de X\n2) Ideia Y"
    cmd, kw = chamadas[0]
    assert "--tools" in cmd and cmd[cmd.index("--tools") + 1] == "" and "-p" in cmd   # sem ferramentas
    assert kw["input"] == "relatório de teste"
    # falha do programa -> None, sem exceção
    monkeypatch.setattr(videos.subprocess, "run", lambda *a, **k: (_ for _ in ()).throw(OSError("sem claude")))
    assert videos.resumo_ia("x") is None
    R.returncode = 1
    monkeypatch.setattr(videos.subprocess, "run", lambda *a, **k: R())
    assert videos.resumo_ia("x") is None


def test_gatilho_so_vale_para_o_texto_nao_para_o_link():
    assert videos.pede_resumo(["mandei"]) and videos.pede_resumo(["Pronto, terminei!"]) and videos.pede_resumo(["me dá o resumo"])
    assert not videos.pede_resumo(["https://youtu.be/pronto-mandei"])      # palavra dentro do link não conta
    assert not videos.pede_resumo(["bom dia"])


def _lote_isolado(monkeypatch, tmp_path):
    monkeypatch.setenv("LOTE_VIDEOS", str(tmp_path / "lote.json"))
    monkeypatch.setenv("FILA_VIDEOS", str(tmp_path / "fila.json"))
    import queue
    monkeypatch.setattr(videos, "FILA", queue.Queue())     # fila nova: outros testes deixam contagem pendente na global
    videos._PEDIDO["feito"] = False
    avisos = []
    monkeypatch.setattr(videos, "_avisar", avisos.append)
    return avisos


def test_resumo_do_lote_espera_a_fila_acabar_e_sai_uma_vez(monkeypatch, tmp_path):
    avisos = _lote_isolado(monkeypatch, tmp_path)
    monkeypatch.setenv("RESUMO_NO_TELEGRAM", "1")
    repo = tmp_path / "repo"
    for n in ("2026-12-01-a", "2026-12-01-b"):
        (repo / "videos" / n).mkdir(parents=True)
        (repo / "videos" / n / "relatorio.md").write_text(f"# Vídeo {n}\n\ntexto", encoding="utf-8")
    monkeypatch.setattr(videos, "_repo", lambda: repo)
    gravados, disparos = [], []
    monkeypatch.setattr(videos, "gravar_privado", lambda arq, msg: gravados.append(arq))
    monkeypatch.setattr(videos, "resumo_ia", lambda txt, prompt=None, **k: disparos.append(txt) or "1. A\n2. B")
    class T:  # roda a thread na hora, para o teste ser direto
        def __init__(self, target, args=(), **k): self.t, self.a = target, args
        def start(self): self.t(*self.a)
    monkeypatch.setattr(videos.threading, "Thread", T)

    videos._gravar_lote(["2026-12-01-a", "2026-12-01-b"])
    videos.FILA.put("https://x/1")          # um vídeo ainda na fila
    videos.enfileirar(["mandei"])           # pediu o resumo: tem que esperar
    assert disparos == [] and any("Quando terminar" in a for a in avisos)
    videos.FILA.get(); videos.FILA.task_done()   # fila acabou
    videos._talvez_resumir()
    assert len(disparos) == 1 and "VÍDEO 1" in disparos[0] and "VÍDEO 2" in disparos[0]
    assert any("Resumo de 2 vídeo" in a for a in avisos) and videos._ler_lote() == []
    videos._talvez_resumir()                # não repete
    assert len(disparos) == 1 and gravados


def test_mandei_sem_video_novo_avisa_e_nao_chama_a_ia(monkeypatch, tmp_path):
    avisos = _lote_isolado(monkeypatch, tmp_path)
    monkeypatch.setattr(videos, "resumo_ia", lambda *a, **k: (_ for _ in ()).throw(AssertionError('não devia chamar a IA')))
    videos.enfileirar(["mandei"])
    assert any("Não tenho vídeo novo" in a for a in avisos)


def test_padrao_so_avisa_o_fim_do_lote_sem_chamar_a_ia(monkeypatch, tmp_path):
    avisos = _lote_isolado(monkeypatch, tmp_path)
    monkeypatch.delenv("RESUMO_NO_TELEGRAM", raising=False)
    monkeypatch.setattr(videos, "resumo_ia", lambda *a, **k: (_ for _ in ()).throw(AssertionError("não devia chamar a IA")))
    videos._resumir_lote(["a", "b"])
    assert len(avisos) == 1 and "Terminei os 2 vídeo" in avisos[0] and "chat da Claude" in avisos[0]


def test_resumo_do_lote_com_falha_da_ia_ainda_lista_os_videos(monkeypatch, tmp_path):
    avisos = _lote_isolado(monkeypatch, tmp_path)
    monkeypatch.setenv("RESUMO_NO_TELEGRAM", "1")
    repo = tmp_path / "repo"; (repo / "videos" / "v1").mkdir(parents=True)
    (repo / "videos" / "v1" / "relatorio.md").write_text("# Título do vídeo\n", encoding="utf-8")
    monkeypatch.setattr(videos, "_repo", lambda: repo)
    monkeypatch.setattr(videos, "resumo_ia", lambda *a, **k: None)
    videos._resumir_lote(["v1"])
    assert any("não consegui gerar o resumo" in a and "Título do vídeo" in a for a in avisos)
