"""Reel vertical (1080x1920, ~13 s) montado SÓ com as fotos reais dos produtos e os preços, no estilo do carrossel.
Versão 1: sem voz e sem música (custo zero). Cada produto fica ~2,8 s com um zoom lento; entre eles, transição suave (xfade).
Estrutura: gancho (pergunta) -> produtos -> convite ('COMENTE <palavra>')."""
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

from artes.carrossel import _gradiente, _logo, _quebrar
from artes.estudio import arte_estudio
from artes.original import arte_original, tem_cenario
from montar_post_cena import AMARELO, VERMELHO, W, fonte

H = 1920
SEG_PRODUTO, SEG_GANCHO, SEG_FINAL, FADE, FPS = 2.8, 2.2, 2.6, 0.4, 30


def quadro_gancho(titulo: str) -> Image.Image:
    img = Image.new("RGBA", (W, H), (1, 36, 90, 255))
    _gradiente(img, 0, H, (3, 78, 231), 120)
    d = ImageDraw.Draw(img)
    _logo(img, (W - 240) // 2, 520, 240)
    f = fonte("Inter-Black.otf", 100)
    linhas = _quebrar(d, titulo, f, W - 160)[:4]
    for i, l in enumerate(linhas):
        d.text((W / 2, 900 + i * 118), l, font=f, fill="white", anchor="mm")
    return img.convert("RGB")


def quadro_final(palavra: str, total_txt: str | None = None) -> Image.Image:
    img = Image.new("RGBA", (W, H), (1, 36, 90, 255))
    _gradiente(img, 0, H, (3, 78, 231), 120)
    d = ImageDraw.Draw(img)
    _logo(img, (W - 240) // 2, 460, 240)
    f = fonte("Inter-Black.otf", 96)
    for i, l in enumerate(("Quer não perder", "ofertas assim?")):
        d.text((W / 2, 880 + i * 112), l, font=f, fill="white", anchor="mm")
    d.rectangle([W / 2 - 100, 1090, W / 2 + 100, 1098], fill=AMARELO)
    fc = fonte("Inter-Black.otf", 52)   # cabe "COMENTE QUERO + O NÚMERO" em uma linha
    t = f"COMENTE {palavra} + O NÚMERO"
    wt = d.textlength(t, font=fc)
    d.rounded_rectangle([W / 2 - wt / 2 - 56, 1160, W / 2 + wt / 2 + 56, 1290], 65, fill=VERMELHO)
    d.text((W / 2, 1225), t, font=fc, fill="white", anchor="mm")
    d.text((W / 2, 1360), f"TUDO POR {total_txt}" if total_txt else "SALVE PARA COMPRAR DEPOIS", font=fonte("Inter-Black.otf", 64 if total_txt else 40), fill=AMARELO, anchor="mm")
    return img.convert("RGB")


def quadro_produto(o: dict, foto: Image.Image, i: int, n: int, compacto: bool = False) -> Image.Image:
    """Foto com cenário e boa resolução: a original da loja em tela cheia (formato story) + preço; senão, o cartão estúdio vertical."""
    if tem_cenario(foto) and min(foto.size) >= 700:
        return arte_original(o, foto, "story", rotulo=f"{i} / {n}")
    return arte_estudio(o, foto, f"{i} / {n}", altura=H, compacto=compacto)


def montar_video(quadros: list[Image.Image], destino: Path, duracoes: list[float] | None = None) -> Path:
    """Junta os quadros (1080x1920) num MP4 H.264 com zoom lento e transições; inclui trilha de áudio silenciosa (aceita pelo Instagram)."""
    duracoes = duracoes or [SEG_PRODUTO] * len(quadros)
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        arqs = []
        for k, im in enumerate(quadros):
            p = Path(tmp) / f"q{k}.png"
            im.convert("RGB").save(p)
            arqs.append(p)
        cmd = ["ffmpeg", "-loglevel", "error", "-y"]
        for p in arqs:
            cmd += ["-i", str(p)]
        partes = []
        for k, dur in enumerate(duracoes):
            frames = round((dur + FADE) * FPS)
            partes.append(f"[{k}:v]scale={W}:{H},zoompan=z='min(zoom+0.0005,1.07)':d={frames}:s={W}x{H}:fps={FPS},setsar=1,format=yuv420p[v{k}]")
        ult = "v0"
        for k in range(1, len(quadros)):
            off = round(sum(duracoes[:k]) - FADE * k, 3)   # cada transição começa FADE antes do fim da cena anterior
            partes.append(f"[{ult}][v{k}]xfade=transition=fade:duration={FADE}:offset={off}[x{k}]")
            ult = f"x{k}"
        total = sum(duracoes) - FADE * (len(quadros) - 1) + FADE
        cmd += ["-f", "lavfi", "-t", f"{total:.2f}", "-i", "anullsrc=r=44100:cl=stereo",
                "-filter_complex", ";".join(partes), "-map", f"[{ult}]", "-map", f"{len(quadros)}:a",
                "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-r", str(FPS),
                "-c:a", "aac", "-shortest", "-movflags", "+faststart", str(destino)]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        if r.returncode != 0 or not destino.exists():
            raise RuntimeError("ffmpeg não gerou o Reel: " + (r.stderr or "")[-300:])
    return destino


def montar_reel(ofertas: list[dict], fotos: list[Image.Image], titulo: str, palavra: str, destino: Path) -> Path:
    n = len(ofertas)
    quadros = [quadro_gancho(titulo)] + [quadro_produto(o, f, i, n) for i, (o, f) in enumerate(zip(ofertas, fotos), 1)] + [quadro_final(palavra)]
    duracoes = [SEG_GANCHO] + [SEG_PRODUTO] * n + [SEG_FINAL]
    return montar_video(quadros, destino, duracoes)


def duracao(arquivo: Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(arquivo)],
                       capture_output=True, text=True, timeout=60)
    return float(r.stdout.strip() or 0)
