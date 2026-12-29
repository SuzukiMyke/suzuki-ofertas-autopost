import json

import pytest

from ofertas import imagem_post, tema_ia


@pytest.fixture(autouse=True)
def _sem_claude_de_verdade(monkeypatch):
    """Nenhum teste chama o Claude: a conferência de tema aprova tudo, salvo quando o teste define outra resposta."""
    monkeypatch.setattr(tema_ia, "_chamar", lambda prompt, entrada: json.dumps([{"n": i, "ok": True} for i in range(1, 500)]))


@pytest.fixture(autouse=True)
def _sem_foto_da_amazon(monkeypatch):
    """Nenhum teste baixa imagem da Amazon: o endereço inválido faz a busca devolver "sem foto"."""
    monkeypatch.setattr(imagem_post, "FOTO_AMAZON", "invalido://{}")
