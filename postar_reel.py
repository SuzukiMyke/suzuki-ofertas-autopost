"""Prévia de um Reel PRONTO (vídeo já aprovado pelo dono) no Telegram, com Aprovar/Cancelar. Nada é publicado aqui.

Uso (no servidor, pela fila): python postar_reel.py --id 2026-12-23-reel
Entrada na branch de dados: reels/<id>.json = {"data_post", "legenda", "link", "preco", "lembrete"} e reels/<id>.mp4.
Antes de mandar a prévia, confere o preço do link na API e testa se o Instagram aceita o vídeo (cria o container, NÃO publica).
Com o toque em Aprovar, `aprovar_e_publicar.py` publica na hora marcada, só se o link existir e o preço ainda bater.
Preço só na legenda (dono, 02/01/2027): se a legenda tiver a marca {preco}, o vídeo não diz o valor e o servidor escreve o preço
do momento ao publicar; se subir mais de 10% desde a prévia (ou cair a menos da metade, sinal de leitura errada), não publica e avisa."""
import argparse
from datetime import datetime
from pathlib import Path

import instagram
import pipeline as pl
from contexto import trava_cta
import telegram_bot as tg
from ofertas import mercadolivre, shopee

TMP = Path("saida/reels")


def _do_mercado_livre(link: str) -> bool:
    return any(d in link.lower() for d in ("meli.la/", "mercadolivre.com"))


def oferta_do_link(link: str) -> dict:
    """Nome e preço de agora. Mercado Livre: lê a página do nosso próprio link (sem login); o resto é API da Shopee."""
    if not _do_mercado_livre(link):
        return shopee.converter(link)
    o = mercadolivre.ler_pagina(mercadolivre._pagina(link))
    return {**o, "nome": o["titulo"]}


MARCA = "{preco}"
ALTA_MAXIMA, QUEDA_MAXIMA = 1.10, 0.5


def reais(valor: float) -> str:
    return "R$ " + f"{valor:,.2f}".translate(str.maketrans(",.", ".,"))


def preco_para_legenda(link: str, base: float | None = None) -> tuple[float | None, str | None]:
    """(preço de agora, None) se dá para publicar; senão (None, motivo). `base`: preço que o dono viu na prévia. Erro de rede/API levanta exceção."""
    try:
        atual = oferta_do_link(link).get("preco")
    except ValueError as e:
        return None, str(e)
    if atual is None:
        return None, "o produto saiu da vitrine de afiliados (sem preço oficial)"
    if base and atual > base * ALTA_MAXIMA + 0.001:
        return None, f"o preço subiu mais de 10%: era {reais(base)} na prévia e agora é {reais(atual)}"
    if base and atual < base * QUEDA_MAXIMA:
        return None, f"o preço caiu a menos da metade ({reais(base)} para {reais(atual)}); confira se a loja está certa"
    return atual, None


def problema_de_preco(link: str, preco: float) -> str | None:
    """None se o link leva a um produto com o preço do vídeo; senão, o motivo. Erro de rede/API levanta exceção."""
    try:
        o = oferta_do_link(link)
    except ValueError as e:
        return str(e)
    if o.get("preco") is None:
        return "o produto saiu da vitrine de afiliados (sem preço oficial)"
    if abs(o["preco"] - preco) >= 0.01:
        loja = "no Mercado Livre" if _do_mercado_livre(link) else "na Shopee"
        return f"o preço {loja} agora é R$ {o['preco']:.2f} e o vídeo diz R$ {preco:.2f}".replace(".", ",")
    return None


def com_trava(legenda: str) -> str:
    """A trava de seguidor entra como 1ª linha (dono, 22/12/2026) e substitui o pedido antigo de comentário."""
    linhas = legenda.splitlines()
    pedido = [x for x in linhas if x.lower().startswith(("comenta ", "comente ", "segue o perfil e comenta"))]
    resto = "\n".join(x for x in linhas if x not in pedido).strip()
    return trava_cta(numero=any("número" in x for x in pedido)) + "\n\n" + resto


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
    modelo, preco = com_trava(spec["legenda"]), spec["preco"]
    try:
        if MARCA in modelo:
            atual, motivo = preco_para_legenda(spec["link"])
            preco = atual or preco   # a trava dos 10% conta a partir do preço desta prévia
        else:
            motivo = problema_de_preco(spec["link"], preco)
        if motivo:
            avisos.append(f"Se nada mudar, NÃO publico: {motivo}.")
    except Exception as e:
        avisos.append(f"Não consegui conferir o preço agora ({type(e).__name__}); confiro de novo na hora de publicar.")
    legenda = modelo.replace(MARCA, reais(preco))
    try:
        instagram.testar_reel(url, legenda)
    except Exception as e:
        avisos.append(f"O Instagram não aceitou o vídeo no teste: {e}")
    ag = {"id": id_post, "tipo": "reel", "status": "aguardando", "url_video": url, "data_post": spec["data_post"],
          "legenda": legenda, "link": spec["link"], "preco": preco, "lembrete": f"📌 Comente e fixe no Reel: {legenda.splitlines()[0]}"}
    if MARCA in modelo:
        ag["legenda_modelo"] = modelo
    pl.salvar_dados({pl.caminho_agenda(id_post): ag}, f"Reel {id_post} aguardando aprovação")
    quando = f"{datetime.fromisoformat(spec['data_post']):%d/%m às %H:%M}"
    tg.pedir_aprovacao_reel(id_post, video, quando, legenda, spec["link"], " ".join(avisos))
    return f"prévia do Reel {id_post} enviada" + (" | " + " ".join(avisos) if avisos else " | preço e vídeo ok")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--id", required=True)
    print(gerar(p.parse_args().id))


if __name__ == "__main__":
    main()
