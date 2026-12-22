"""Marca d'água com o Instagram (@suzukiofertas) nas fotos das postagens (dono, 21/12/2026), para divulgar o perfil.
Pequena, embaixo à direita; só muda de canto para não cobrir o produto. Se algo falhar, a foto segue sem marca."""
import hashlib
import io
import tempfile
from pathlib import Path

SELO = Path(__file__).resolve().parent.parent / "brand" / "marca-instagram.png"
LARGURA = 0.25        # parte da largura da foto
MARGEM = 0.02         # das laterais
LIVRE = 0.005         # até 0,5% de contornos o canto conta como sem nada embaixo
MARGEM_ALTURA = 0.06  # de cima e de baixo: o celular corta as bordas da foto na prévia do Telegram (dono, 22/12/2026)
LADO_MINIMO = 2560    # foto menor que isso é ampliada (máximo que o Telegram guarda), para a marca não perder nitidez no zoom


def _abrir(foto):
    from PIL import Image
    if str(foto).startswith("http"):
        import requests
        r = requests.get(str(foto), timeout=20, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        return Image.open(io.BytesIO(r.content))
    return Image.open(foto)


def _canto(base, larg: int, alt: int, m: int, mv: int) -> tuple[int, int]:
    """Sempre embaixo à direita; só muda se ali taparia o produto (dono, 22/12/2026). Aí vale o primeiro canto livre
    e, se nenhum estiver livre, o que tapa menos."""
    from PIL import ImageFilter
    bordas = base.convert("L").filter(ImageFilter.FIND_EDGES).point(lambda v: 255 if v > 30 else 0)
    w, h = base.size
    cantos = [(w - larg - m, h - alt - mv), (m, h - alt - mv), (w - larg - m, mv), (m, mv)]
    def tapado(c):   # parte do canto que tem desenho (contornos)
        x, y = c
        return bordas.crop((x, y, x + larg, y + alt)).histogram()[255] / (larg * alt)
    return next((c for c in cantos if tapado(c) <= LIVRE), None) or min(cantos, key=tapado)


def aplicar(foto):
    """Devolve o caminho de uma cópia com a marca; se não der (sem foto, download falhou...), devolve a original."""
    if not foto:
        return foto
    try:
        from PIL import Image
        base = _abrir(foto).convert("RGBA")
        base = Image.alpha_composite(Image.new("RGBA", base.size, "white"), base).convert("RGB")
        if max(base.size) < LADO_MINIMO:
            f = LADO_MINIMO / max(base.size)
            base = base.resize((round(base.width * f), round(base.height * f)), Image.LANCZOS)
        selo = Image.open(SELO).convert("RGBA")
        larg = round(base.width * LARGURA)
        alt = round(larg * selo.height / selo.width)
        selo = selo.resize((larg, alt), Image.LANCZOS)
        base.paste(selo, _canto(base, larg, alt, round(base.width * MARGEM), round(base.height * MARGEM_ALTURA)), selo)
        pasta = Path(tempfile.gettempdir()) / "suzuki-marca"
        pasta.mkdir(exist_ok=True)
        saida = pasta / f"{hashlib.sha1(str(foto).encode()).hexdigest()[:16]}.jpg"
        base.save(saida, "JPEG", quality=95, subsampling=0)
        return str(saida)
    except Exception:
        return foto


def apagar(caminho: str) -> None:
    """Apaga a cópia marcada depois do envio (são centenas por dia)."""
    Path(caminho).unlink(missing_ok=True)
