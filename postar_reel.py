"""Prévia de um Reel PRONTO (vídeo já aprovado pelo dono) no Telegram, com Aprovar/Cancelar. Nada é publicado aqui.

Uso (no servidor, pela fila): python postar_reel.py --id 2026-12-23-reel
Entrada na branch de dados: reels/<id>.json = {"data_post", "legenda", "link", "preco", "lembrete"} e reels/<id>.mp4.
Antes de mandar a prévia, confere o preço do link na API e testa se o Instagram aceita o vídeo (cria o container, NÃO publica).
Com o toque em Aprovar, `aprovar_e_publicar.py` publica na hora marcada, só se o link existir e o preço ainda bater."""
import argparse
from datetime import datetime
from pathlib import Path

import instagram
import pipeline as pl
import telegram_bot as tg
from ofertas import shopee

TMP = Path("saida/reels")


def problema_de_preco(link: str, preco: float) -> str | None:
    """None se o link leva a um produto com o preço do vídeo; senão, o motivo. Erro de rede/API levanta exceção."""
    try:
        o = shopee.converter(link)
    except ValueError as e:
        return str(e)
    if o.get("preco") is None:
        return "o produto saiu da vitrine de afiliados (sem preço oficial)"
    if abs(o["preco"] - preco) >= 0.01:
        return f"o preço na Shopee agora é R$ {o['preco']:.2f} e o vídeo diz R$ {preco:.2f}".replace(".", ",")
    return None


def gerar(id_post: str) -> str:
    existente = pl.ler_dados(pl.caminho_agenda(id_post))
    if existente and existente.get("status") != "aguardando":
        return f"o post {id_post} já está '{existente.get('status')}': nada a fazer"
    spec = pl.ler_dados(f"reels/{id_post}.json")
    if not spec:
        raise SystemExit(f"falta reels/{id_post}.json na branch de dados")
    video = pl.baixar_dados(f"reels/{id_post}.mp4", TMP / f"{id_post}.mp4")
    url = pl.url_publica(f"reels/{id_post}.mp4")
    avisos = []
    try:
        motivo = problema_de_preco(spec["link"], spec["preco"])
        if motivo:
            avisos.append(f"Se nada mudar, NÃO publico: {motivo}.")
    except Exception as e:
        avisos.append(f"Não consegui conferir o preço agora ({type(e).__name__}); confiro de novo na hora de publicar.")
    try:
        instagram.testar_reel(url, spec["legenda"])
    except Exception as e:
        avisos.append(f"O Instagram não aceitou o vídeo no teste: {e}")
    ag = {"id": id_post, "tipo": "reel", "status": "aguardando", "url_video": url, "data_post": spec["data_post"],
          "legenda": spec["legenda"], "link": spec["link"], "preco": spec["preco"], "lembrete": spec.get("lembrete", "")}
    pl.salvar_dados({pl.caminho_agenda(id_post): ag}, f"Reel {id_post} aguardando aprovação")
    quando = f"{datetime.fromisoformat(spec['data_post']):%d/%m às %H:%M}"
    tg.pedir_aprovacao_reel(id_post, video, quando, spec["legenda"], spec["link"], " ".join(avisos))
    return f"prévia do Reel {id_post} enviada" + (" | " + " ".join(avisos) if avisos else " | preço e vídeo ok")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--id", required=True)
    print(gerar(p.parse_args().id))


if __name__ == "__main__":
    main()
