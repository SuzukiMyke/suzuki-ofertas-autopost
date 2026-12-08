import shutil
import subprocess
import wave
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

from reels import legenda, roteiro, voz
from reels.listao import montar_listao
from reels.reel import duracao

pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="sem ffmpeg")


def _foto():
    f = Image.new("RGB", (900, 900), (236, 239, 240))
    ImageDraw.Draw(f).rectangle([300, 100, 600, 800], fill=(240, 90, 150))
    return f


def _ofertas():
    return [{"id": "a", "titulo": "Mini Liquidificador Portátil", "loja": "Shopee", "preco": 49.9, "desconto_pct": 40, "uso": "para bater vitaminas e sucos"},
            {"id": "b", "titulo": "Escova Secadora", "loja": "Polishop BR", "marca": "Polishop", "preco": 59.5, "desconto_pct": 5},
            {"id": "c", "titulo": "Fruteira com Tampa", "loja": "Shopee", "preco": 29.0, "desconto_pct": 30}]


def _voz_falsa(texto: str, destino: Path) -> float:
    d = 0.3 * len(texto.split())
    with wave.open(str(destino), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050)
        w.writeframes(b"\x00\x00" * int(22050 * d))
    return d


def _sem_voz(texto, destino):
    raise voz.VozIndisponivel("sem voz")


def test_gancho_so_diz_numeros_verdadeiros():
    ofs = _ofertas()
    assert roteiro.gancho(ofs, 0) == "Achados do dia"
    assert roteiro.teto_redondo([60.0]) == 70 and roteiro.teto_redondo([9.9]) == 10      # sempre acima do maior preço
    seg = roteiro.montar(ofs, "OFERTA")
    assert [t for t, _ in seg] == ["gancho", "produto", "produto", "produto", "final"]
    assert "É pra bater vitaminas e sucos." in seg[1][1] and "Tá saindo por R$ 49,90, com 40 por cento de desconto!" in seg[1][1]
    assert "5 por cento" not in seg[2][1] and "Sai por R$ 59,50!" in seg[2][1]      # desconto pequeno não é falado
    assert seg[3][1].startswith("E pra fechar:") and "30 por cento" in seg[3][1]
    assert "Gostou? Comenta OFERTA" in seg[4][1] and seg[4][1].startswith("Tudo isso por R$ 138,40") and "alteração" not in seg[4][1]     # o aviso não é falado


def test_legenda_palavra_por_palavra(tmp_path):
    arq = legenda.gerar_ass([(1.0, 3.0, "Mini liquidificador portátil para sucos")], tmp_path / "l.ass")
    t = arq.read_text(encoding="utf-8")
    assert t.count("Dialogue:") == 5 and "PlayResY: 1920" in t and "&H18C6FE&" in t     # uma linha por palavra, a dita em amarelo
    assert legenda._limpo("a{b}\\c") == "a b  c".replace("  ", " ") or "{" not in legenda._limpo("a{b}\\c")


def test_listao_com_voz_sai_vertical_com_audio_e_duracao_coerente(tmp_path):
    out, com_voz = montar_listao(_ofertas(), [_foto()] * 3, "OFERTA", tmp_path / "l.mp4", sintetizar=_voz_falsa)
    assert com_voz and out.exists()
    info = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height", "-of", "csv=p=0", str(out)],
                          capture_output=True, text=True).stdout
    assert "h264,1080,1920" in info and "aac" in info and 8 < duracao(out) < 40


def test_listao_sem_voz_instalada_ainda_sai_com_legenda(tmp_path):
    out, com_voz = montar_listao(_ofertas(), [_foto()] * 3, "LINK", tmp_path / "s.mp4", sintetizar=_sem_voz)
    assert not com_voz and out.exists() and duracao(out) > 8


def test_listao_aceita_clipe_de_video_do_produto(tmp_path):
    clipe = tmp_path / "clipe.mp4"      # clipe de teste (qualquer vídeo, qualquer tamanho): fica no lugar da foto
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=duration=2:size=640x360:rate=30", "-pix_fmt", "yuv420p", str(clipe)], check=True)
    out, _ = montar_listao(_ofertas(), [_foto()] * 3, "OFERTA", tmp_path / "c.mp4", clipes={"b": clipe}, sintetizar=_voz_falsa)
    assert out.exists() and duracao(out) > 8


def test_valores_por_extenso_para_a_voz():
    pe = roteiro.por_extenso
    assert [pe(n) for n in (0, 1, 15, 21, 70, 100, 101, 250)] == ["zero", "um", "quinze", "vinte e um", "setenta", "cem", "cento e um", "duzentos e cinquenta"]
    assert [pe(n) for n in (1000, 2000, 3100, 1250, 4200, 1001, 12500)] == [
        "mil", "dois mil", "três mil e cem", "mil duzentos e cinquenta", "quatro mil e duzentos", "mil e um", "doze mil e quinhentos"]


def test_para_voz_troca_so_o_dinheiro_e_a_legenda_fica_intacta():
    assert roteiro.para_voz("3 achados que cabem em R$ 3.100") == "3 achados que cabem em três mil e cem reais"
    assert roteiro.para_voz("3 achados por menos de R$ 70") == "3 achados por menos de setenta reais"
    assert roteiro.para_voz("custa R$ 49,90 hoje") == "custa quarenta e nove reais e noventa centavos hoje"
    assert roteiro.para_voz("R$ 1 e R$ 1,01") == "um real e um real e um centavo"
    assert roteiro.para_voz("com 40 por cento de desconto") == "com 40 por cento de desconto"
    seg = roteiro.montar([{"id": str(i), "titulo": f"Produto {i}", "preco": 1000.0 + i * 100, "desconto_pct": 0} for i in range(3)], "OFERTA")
    assert seg[0][1] == "3 ofertas por R$ 3.300,00"    # Top 3 com total (guia, 08/12/2026; antes: capa sem número). Mais caro que R$ 100: "ofertas"


def test_a_voz_recebe_o_texto_por_extenso(tmp_path):
    recebidos = []
    def voz_espia(texto, destino):
        recebidos.append(texto)
        return _voz_falsa(texto, destino)
    ofs = [{"id": str(i), "titulo": f"Notebook {i}", "loja": "Shopee", "preco": 1400.0 + 100 * i, "desconto_pct": 0} for i in range(3)]
    montar_listao(ofs, [_foto()] * 3, "OFERTA", tmp_path / "v.mp4", sintetizar=voz_espia)
    assert recebidos[0].startswith("Olha só: 3 ofertas por") and "R$" not in recebidos[0] and "reais" in recebidos[0]     # a voz fala o total por extenso


def test_velocidade_da_voz_e_limitada_e_acelera_o_audio(monkeypatch, tmp_path):
    monkeypatch.delenv("VOZ_VELOCIDADE", raising=False)
    assert voz.velocidade() == voz.VELOCIDADE_PADRAO > 1.0                     # ritmo rápido por padrão
    monkeypatch.setenv("VOZ_VELOCIDADE", "9"); assert voz.velocidade() == 1.35  # acima disso perde clareza
    monkeypatch.setenv("VOZ_VELOCIDADE", "0.5"); assert voz.velocidade() == 1.0
    monkeypatch.setenv("VOZ_VELOCIDADE", "abc"); assert voz.velocidade() == voz.VELOCIDADE_PADRAO
    wav = tmp_path / "a.wav"
    _voz_falsa("um dois três quatro cinco seis sete oito nove dez", wav)       # 3,0 s de áudio
    antes = voz.duracao_wav(wav)
    voz.acelerar(wav, 1.5)
    assert abs(voz.duracao_wav(wav) - antes / 1.5) < 0.15


def test_sintetizar_chama_o_piper_e_depois_acelera(monkeypatch, tmp_path):
    monkeypatch.setenv("VOZ_VELOCIDADE", "1.25")
    monkeypatch.setattr(voz, "_piper", lambda texto, destino: _voz_falsa(texto, destino))
    d = voz.sintetizar("um dois três quatro cinco seis sete oito nove dez", tmp_path / "s.wav")
    assert abs(d - 3.0 / 1.25) < 0.15
    monkeypatch.setattr(voz, "_piper", lambda t, d: (_ for _ in ()).throw(voz.VozIndisponivel("sem voz")))
    with pytest.raises(voz.VozIndisponivel):
        voz.sintetizar("x", tmp_path / "t.wav")


def test_foto_pequena_enche_o_quadro_do_reel_em_movimento():
    from reels.listao import _quadrado
    q = _quadrado(Image.new("RGB", (300, 300), (200, 30, 30)))
    assert q.size == (1500, 1500) and q.getpixel((20, 750))[0] > 150      # a borda é foto, não faixa de cor


def test_titulo_sem_acento_ganha_acento_para_a_voz_e_a_legenda():
    assert roteiro.acentuar("Porta Sabonete Liquido") == "Porta Sabonete Líquido"
    assert roteiro.acentuar("ESCOVA ELETRICA portatil") == "ESCOVA ELÉTRICA portátil"
    assert roteiro.acentuar("Led Papai Noel") == "Led Papai Noel"                   # o que não está na lista fica como está
    o = {"id": "z", "titulo": "Sabonete Liquido Natal", "preco": 19.9, "desconto_pct": 0}
    assert "Líquido" in roteiro.fala_produto(o) and "Tá saindo por R$ 19,90!" in roteiro.fala_produto(o)


def test_fala_de_conversa_muda_a_abertura_e_so_usa_dados_reais():
    o = {"id": "q", "titulo": "Escova Secadora", "preco": 59.5, "desconto_pct": 0}
    falas = [roteiro.fala_produto(o, i, 4) for i in (1, 2, 3, 4)]
    assert len({f.split(":")[0] for f in falas}) == 4                      # aberturas diferentes, não soa lista lida
    assert all("!" in f and "melhor" not in f.lower() for f in falas)
    assert roteiro.fala_gancho("Achados do dia") == "Bora ver os achados do dia!" and roteiro.fala_gancho("Ofertas de hoje") == "Bora ver as ofertas de hoje!"
    assert roteiro.fala_gancho("TOP achados do dia") == "Bora ver os top achados do dia!"       # o título sorteado muda por dia; nunca "tOP"
