from datetime import datetime, timedelta, timezone

import pytest

import responder_comentarios as rc


@pytest.mark.parametrize("texto,esperado", [
    ("QUERO", (True, None)), ("Quero o 3!", (True, 3)), ("quero6", (True, 6)), ("2 quero 😍", (True, 2)),
    ("lindo demais", (False, None)), ("requeroso", (False, None)),
    ("Segue o perfil e comenta QUERO pra DM chegar", (False, None))])
def test_pedido(texto, esperado):
    assert rc.pedido(texto) == esperado


def _cena(monkeypatch, textos, dm_falha=False, ligado=True, autor="cliente"):
    agora = datetime.now(timezone.utc)
    hora = agora.strftime("%Y-%m-%dT%H:%M:%S+0000")
    dados = {rc.ARQ_INICIO: {"desde": (agora - timedelta(hours=1)).isoformat()},
             "agenda/x.json": {"status": "publicado", "instagram_id": "9", "ofertas": [
                 {"nome": "Copo", "link_afiliado": "https://l/1"}, {"nome": "Prato", "link_afiliado": "https://l/2"}]}}
    feito = {"dm": [], "resposta": [], "aviso": []}
    monkeypatch.setenv("RESPOSTA_AUTOMATICA", "1" if ligado else "0")
    monkeypatch.setattr(rc.pl, "listar_agendas", lambda desde: ["x"])
    monkeypatch.setattr(rc.pl, "caminho_agenda", lambda i: f"agenda/{i}.json")
    monkeypatch.setattr(rc.pl, "ler_dados", lambda c, *a: dados.get(c))
    monkeypatch.setattr(rc.pl, "salvar_dados", lambda novos, msg: dados.update(novos))
    monkeypatch.setattr(rc, "comentarios", lambda m: [
        {"id": str(i), "text": t, "timestamp": hora, "from": {"username": autor}} for i, t in enumerate(textos)])

    def dm(c, t):
        if dm_falha:
            raise RuntimeError("sem permissão")
        feito["dm"].append((c, t))
    monkeypatch.setattr(rc, "mandar_dm", dm)
    monkeypatch.setattr(rc, "responder", lambda c, t: feito["resposta"].append((c, t)))
    monkeypatch.setattr(rc.tg, "avisar_dono", feito["aviso"].append)
    return feito


def test_manda_o_item_certo_uma_vez_so(monkeypatch):
    feito = _cena(monkeypatch, ["quero 2"])
    assert rc.rodar() == 1
    assert "https://l/2" in feito["dm"][0][1] and feito["resposta"] == [("0", rc.ENVIADO)]
    assert rc.rodar() == 0 and len(feito["dm"]) == 1


def test_sem_numero_pergunta_e_nao_gasta_a_dm(monkeypatch):
    feito = _cena(monkeypatch, ["quero", "quero 9"])
    rc.rodar()
    assert feito["dm"] == [] and [t for _, t in feito["resposta"]] == [rc.QUAL_NUMERO] * 2


def test_dm_que_falha_avisa_o_dono(monkeypatch):
    feito = _cena(monkeypatch, ["quero 1"], dm_falha=True)
    rc.rodar()
    assert feito["resposta"] == [("0", rc.NAO_CHEGOU)] and len(feito["aviso"]) == 1


def test_desligado_ou_comentario_do_proprio_perfil_nao_envia(monkeypatch):
    feito = _cena(monkeypatch, ["quero 1"], ligado=False)
    assert rc.rodar() == 0 and feito["dm"] == []
    feito = _cena(monkeypatch, ["quero 1"], autor=rc.PERFIL)
    assert rc.rodar() == 0 and feito["dm"] == []
