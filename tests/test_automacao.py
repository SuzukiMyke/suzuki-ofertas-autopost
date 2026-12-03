"""Automação do servidor: a fila só aceita gerar prévia de carrossel com argumentos de uma lista fechada."""
import automacao


def test_argumentos_permitidos():
    assert automacao.args_validos(["--turno", "decoracao", "--hora", "10", "--tema", "natal_decor"])
    assert automacao.args_validos(["--tema", "natal_decor", "--produtos", "16"])
    for ruim in (["--forcar"], ["--turno", "a;rm -rf /"], ["--hora", "25"], ["--hora", "10", "--agora"], ["--tema", "../x"],
                 ["--turno", "10h", "--forcar"], [], "tema", ["--produtos", "99"], ["--turno"], ["--tema", "natal_decor", "&&", "ls"]):
        assert not automacao.args_validos(ruim), ruim


def test_fila_executa_um_pedido_valido_e_recusa_o_invalido(monkeypatch):
    fila = [{"id": "ruim", "args": ["--forcar"], "status": "pendente"},
            {"id": "bom", "args": ["--turno", "decoracao", "--hora", "10", "--tema", "natal_decor"], "status": "pendente"}]
    gravados, chamadas = [], []
    monkeypatch.setattr(automacao.pl, "ler_dados", lambda caminho, padrao=None: fila)
    monkeypatch.setattr(automacao.pl, "salvar_dados", lambda arquivos, msg: gravados.append((arquivos, msg)))

    class R:
        returncode, stdout, stderr = 0, "Prévia enviada", ""
    # 1ª chamada: o pedido inválido é recusado (sem executar nada)
    assert automacao.processar_fila(log=lambda m: None, executar=lambda *a, **k: chamadas.append(a) or R()) == 1
    assert fila[0]["status"] == "recusado" and not chamadas
    # 2ª chamada: o válido roda o postar_carrossel com os argumentos pedidos
    assert automacao.processar_fila(log=lambda m: None, executar=lambda *a, **k: chamadas.append(a) or R()) == 1
    assert fila[1]["status"] == "feito" and chamadas[0][0][1:] == ["postar_carrossel.py", "--turno", "decoracao", "--hora", "10", "--tema", "natal_decor"]
    # 3ª chamada: nada pendente
    assert automacao.processar_fila(log=lambda m: None, executar=lambda *a, **k: R()) == 0 and len(gravados) == 2


def test_erro_do_pedido_avisa_o_dono(monkeypatch):
    fila = [{"id": "x", "args": ["--hora", "10"], "status": "pendente"}]
    avisos = []
    monkeypatch.setattr(automacao.pl, "ler_dados", lambda caminho, padrao=None: fila)
    monkeypatch.setattr(automacao.pl, "salvar_dados", lambda arquivos, msg: None)

    class R:
        returncode, stdout, stderr = 1, "", "falhou"
    automacao.processar_fila(log=lambda m: None, avisar=avisos.append, executar=lambda *a, **k: R())
    assert fila[0]["status"] == "erro" and avisos and "falhou" in avisos[0]
