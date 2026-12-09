"""Mini-listão de achados (Reel vertical): gancho com número real -> produtos do mesmo tema -> convite com palavra-chave.
Cada produto tem a fala (voz Piper, se instalada), legenda palavra por palavra e, se houver, um CLIPE de vídeo do produto em uso.
Sem clipe, usa a foto real com zoom lento. Clipes podem vir de: IA de vídeo (pago, só com ok do dono), gravação própria ou vídeo
oficial liberado pelo programa de afiliados. Nunca de vídeo de terceiros."""
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps

from montar_post_cena import AMARELO, AZUL, W, fonte
from artes.carrossel import _logo, _quebrar
from artes.estilos import nome_exibicao
from artes.render import reais
from reels import legenda, roteiro, voz
from reels.reel import FADE, FPS, H, quadro_final, quadro_gancho, quadro_produto

FONTES_DIR = Path("/usr/share/fonts/opentype/inter")
MIN_GANCHO, MIN_PRODUTO, MIN_FINAL = 2.0, 3.0, 2.4   # produto: 2 cortes de ~2 s
RECUO_FALA = 0.15   # a fala começa um instante depois da cena


def _ffmpeg(args: list[str], cwd: Path | None = None) -> None:
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *args], capture_output=True, text=True, timeout=900, cwd=cwd)
    if r.returncode != 0:
        raise RuntimeError("ffmpeg falhou: " + (r.stderr or "")[-300:])


def sobreposicao_produto(o: dict, i: int, n: int) -> Image.Image:
    """Camada transparente para cena com CLIPE: nome em balão no alto e etiqueta de preço embaixo."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = fonte("Inter-Black.otf", 58)
    nome = nome_exibicao(o)
    w = d.textlength(nome, font=f)
    d.rounded_rectangle([(W - w) / 2 - 44, 290, (W + w) / 2 + 44, 400], 56, fill=(255, 255, 255, 235), outline=AZUL, width=6)
    d.text((W / 2, 345), nome, font=f, fill=AZUL, anchor="mm")
    fr = fonte("Inter-Black.otf", 34)
    d.ellipse([W - 56 - 110, 430, W - 56, 540], fill=(246, 2, 19, 255), outline="white", width=6)   # número em círculo: é o que a pessoa comenta (guia, 08/12/2026)
    d.text((W - 56 - 55, 485), str(i), font=fonte("Inter-Black.otf", 64), fill="white", anchor="mm")
    fp = fonte("Inter-Black.otf", 52)       # selo de preço PEQUENO: o Reel não é panfleto (dono, 06/12/2026)
    preco = reais(o["preco"])
    wp = d.textlength(preco, font=fp)
    d.rounded_rectangle([56, 1580, 56 + wp + 56, 1668], 30, fill=(255, 255, 255, 235))
    d.text((56 + 28, 1624), preco, font=fp, fill=AZUL, anchor="lm")
    desc = round(o.get("desconto_pct") or 0)
    if desc > 0:   # desconto logo ao lado do preço (só o que a API informou)
        td = f"-{desc}%"
        wd = d.textlength(td, font=fp)
        x0 = 56 + wp + 56 + 20
        d.rounded_rectangle([x0, 1580, x0 + wd + 48, 1668], 30, fill=(246, 2, 19, 255))
        d.text((x0 + 24, 1624), td, font=fp, fill="white", anchor="lm")
    return img


def _cena_foto(png: Path, dur: float, saida: Path) -> None:
    frames = round((dur + FADE) * FPS)
    _ffmpeg(["-i", str(png), "-vf", f"scale={W}:{H},zoompan=z='min(zoom+0.0005,1.07)':d={frames}:s={W}x{H}:fps={FPS},setsar=1,format=yuv420p",
             "-frames:v", str(frames), "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-r", str(FPS), "-an", str(saida)])


def camada_gancho(titulo: str) -> Image.Image:
    """Título grande no alto, sobre um escurecido, e o logo pequeno: vai POR CIMA da primeira foto em movimento."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cam = Image.new("RGBA", (W, 900))
    dc = ImageDraw.Draw(cam)
    for y in range(900):
        dc.line([(0, y), (W, y)], fill=(1, 30, 80, int(225 * (1 - y / 900) ** 1.4)))
    img.alpha_composite(cam, (0, 0))
    d = ImageDraw.Draw(img)
    f = fonte("Inter-Black.otf", 104)
    linhas = _quebrar(d, titulo, f, W - 140)[:4]
    for i, l in enumerate(linhas):
        d.text((W / 2, 250 + i * 124), l, font=f, fill="white", anchor="mm", stroke_width=5, stroke_fill=(1, 45, 107, 255))
    _logo(img, W - 56 - 150, 1700, 150)
    return img


def _quadrado(foto: Image.Image, lado: int = 1500) -> Image.Image:
    """Foto inteira dentro de um quadrado (sem cortar nem deformar); o que sobra nas bordas é a própria foto desfocada."""
    f = foto.convert("RGB")
    q = ImageOps.fit(f, (lado, lado), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
    f = ImageOps.contain(f, (lado, lado), Image.LANCZOS)     # também AUMENTA foto pequena, para encher o quadro
    q.paste(f, ((lado - f.width) // 2, (lado - f.height) // 2))
    return q


def _cena_movimento(foto: Image.Image, camada: Path, dur: float, saida: Path, tmp: Path, variante: int = 0) -> None:
    """Cena sem parada: fundo desfocado da própria foto + foto em zoom lento, e um CORTE no meio para um plano mais
    fechado (outro recorte e outro sentido de movimento). `variante` alterna o lado para cada produto não repetir."""
    png = tmp / f"mov{saida.stem}.png"
    _quadrado(foto).save(png)
    frames = round((dur + FADE) * FPS)
    a = frames // 2
    b = frames - a
    sinal = 1 if variante % 2 == 0 else -1
    z1 = f"z='1.0+0.0014*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
    z2 = f"z='1.45+0.0010*on':x='iw/2-(iw/zoom/2)+({sinal}*on*1.2)':y='ih/2-(ih/zoom/2)-on*0.6'"
    fc = (f"[0:v]split=3[a][b][c];"
          f"[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=45:6,eq=brightness=-0.15,setsar=1,format=yuv420p[bg];"
          f"[b]zoompan={z1}:d={a}:s=1000x1000:fps={FPS}[f1];"
          f"[c]zoompan={z2}:d={b}:s=1000x1000:fps={FPS}[f2];"
          f"[f1][f2]concat=n=2:v=1:a=0,setsar=1[fg];"
          f"[bg][fg]overlay=40:460,format=yuv420p[m];[m][1:v]overlay=0:0,format=yuv420p[v]")
    _ffmpeg(["-i", str(png), "-i", str(camada), "-filter_complex", fc, "-map", "[v]", "-frames:v", str(frames),
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-r", str(FPS), "-an", str(saida)])


def _cena_clipe(clipe: Path, camada: Path, dur: float, saida: Path) -> None:
    _ffmpeg(["-stream_loop", "-1", "-i", str(clipe), "-i", str(camada), "-filter_complex",
             f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1,format=yuv420p[b];"
             "[b][1:v]overlay=0:0,format=yuv420p[v]", "-map", "[v]", "-t", f"{dur + FADE:.2f}",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-r", str(FPS), "-an", str(saida)])


def montar_listao(ofertas: list[dict], fotos: list[Image.Image], palavra: str, destino: Path,
                  clipes: dict[str, Path] | None = None, sintetizar=voz.sintetizar, movimento: bool = True) -> tuple[Path, bool]:
    """Devolve (arquivo, com_voz). `clipes`: {id da oferta: arquivo de vídeo do produto em uso}."""
    clipes = clipes or {}
    seg = roteiro.montar(ofertas, palavra)
    n = len(ofertas)
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        # 1) falas (voz) ou estimativa de tempo, se a voz não estiver instalada
        com_voz, fala_d, wavs = True, [], []
        for k, (_, texto) in enumerate(seg):
            if com_voz:
                try:
                    fala_d.append(sintetizar(roteiro.para_voz(roteiro.fala_gancho(texto) if seg[k][0] == "gancho" else texto), tmp / f"fala{k}.wav"))   # a voz lê os valores por extenso
                    wavs.append(tmp / f"fala{k}.wav")
                    continue
                except voz.VozIndisponivel:
                    com_voz, wavs, fala_d = False, [], fala_d[:0]
                    for kk, (_, tx) in enumerate(seg[:k]):
                        fala_d.append(0.38 * len(tx.split()))
            fala_d.append(0.38 * len(texto.split()))
        minimos = [MIN_GANCHO] + [MIN_PRODUTO] * n + [MIN_FINAL]
        dur = [max(d + 0.15, m) for d, m in zip(fala_d, minimos)]   # pouca folga depois da fala: ritmo rápido
        # 2) cenas
        cenas = []
        for k, (tipo, texto) in enumerate(seg):
            png, mp4 = tmp / f"q{k}.png", tmp / f"c{k}.mp4"
            if tipo == "gancho":
                if movimento:
                    camada_gancho(texto).save(png); _cena_movimento(fotos[0], png, dur[k], mp4, tmp, 1)
                else:
                    quadro_gancho(texto).save(png); _cena_foto(png, dur[k], mp4)
            elif tipo == "final":
                qf = quadro_final(palavra, reais(roteiro.total(ofertas))).convert("RGBA")
                ImageDraw.Draw(qf).text((W / 2, 1520), "Preço sujeito a alteração", font=fonte("Inter-Black.otf", 38), fill="white", anchor="mm")
                qf.convert("RGB").save(png); _cena_foto(png, dur[k], mp4)
            else:
                o, f = ofertas[k - 1], fotos[k - 1]
                clipe = clipes.get(o["id"])
                if clipe and Path(clipe).exists():
                    sobreposicao_produto(o, k, n).save(png); _cena_clipe(Path(clipe), png, dur[k], mp4)
                elif movimento:
                    sobreposicao_produto(o, k, n).save(png); _cena_movimento(f, png, dur[k], mp4, tmp, k)
                else:
                    quadro_produto(o, f, k, n, compacto=True).convert("RGB").save(png); _cena_foto(png, dur[k], mp4)
            cenas.append(mp4)
        # 3) legenda e junção (xfade), áudio e legenda queimada
        inicio = [round(sum(dur[:k]) - FADE * k, 3) for k in range(len(seg))]
        legenda.gerar_ass([(inicio[k] + RECUO_FALA, inicio[k] + RECUO_FALA + fala_d[k], seg[k][1]) for k in range(len(seg))
                           if not (movimento and seg[k][0] == "gancho")], tmp / "leg.ass")   # o título já está grande na tela: sem legenda repetida
        total = sum(dur) + FADE
        cmd = []
        for c in cenas:
            cmd += ["-i", str(c)]
        for w in wavs:
            cmd += ["-i", str(w)]
        if not com_voz:
            cmd += ["-f", "lavfi", "-t", f"{total:.2f}", "-i", "anullsrc=r=44100:cl=stereo"]
        partes, ult = [], "0:v"
        for k in range(1, len(cenas)):
            partes.append(f"[{ult}][{k}:v]xfade=transition=fade:duration={FADE}:offset={inicio[k]}[x{k}]")
            ult = f"x{k}"
        fd = f":fontsdir={FONTES_DIR}" if FONTES_DIR.exists() else ""
        partes.append(f"[{ult}]subtitles=leg.ass{fd}[v]")
        if com_voz:
            nc = len(cenas)
            for j in range(len(wavs)):
                ms = round((inicio[j] + RECUO_FALA) * 1000)
                partes.append(f"[{nc + j}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={ms}|{ms}[a{j}]")
            partes.append("".join(f"[a{j}]" for j in range(len(wavs))) + f"amix=inputs={len(wavs)}:normalize=0:duration=longest[a]")
            mapa_audio = "[a]"
        else:
            mapa_audio = f"{len(cenas)}:a"
        _ffmpeg([*cmd, "-filter_complex", ";".join(partes), "-map", "[v]", "-map", mapa_audio, "-t", f"{total:.2f}",
                 "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-r", str(FPS),
                 "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(destino.resolve())], cwd=tmp)
    return destino, com_voz
