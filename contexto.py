"""Bloco de contexto da marca para prompts enviados a outros modelos.
Fonte única: `.claude/skills/contexto-redes/SKILL.md` (bloco depois de "Bloco de contexto (copiar)"). Se o arquivo não for achado, usa a cópia abaixo."""
import re
from pathlib import Path

RESERVA = (
    'Você escreve para o Instagram @suzukiofertas: ofertas de lojas online para brasileiros que querem preço bom. Português do Brasil, simples e direto, '
    'frases curtas, no máximo 2 emojis.\n'
    'Vocabulário: "achado" é coisa BARATA (até R$ 100); acima disso diga "oferta". Nunca "melhor", "grátis", "garantido", "só hoje" nem urgência falsa.\n'
    'Use SOMENTE os dados que eu der (nome, preço, desconto). Não invente característica, medida, material nem benefício de saúde. '
    'Preço no formato "R$ 49,90" e "Preço sujeito a alteração".\n'
    'Sem #publi e sem link na legenda; a 1ª linha da legenda é "Segue o perfil e comenta PALAVRA pra DM chegar 📩". Todos os produtos de um conjunto ficam no mesmo patamar de preço.'
)
SKILL = Path(__file__).parent / ".claude/skills/contexto-redes/SKILL.md"


def trava_cta(palavra: str = "QUERO", numero: bool = False) -> str:
    """1ª linha da legenda e texto do comentário fixado (dono, 22/12/2026): pede para seguir antes de comentar."""
    return f"Segue o perfil e comenta {palavra}{' + o número' if numero else ''} pra DM chegar 📩"


def bloco() -> str:
    try:
        t = SKILL.read_text(encoding="utf-8")
        m = re.search(r"Bloco de contexto \(copiar\):\*\*\s*```\s*\n(.*?)\n```", t, re.S)
        return m.group(1).strip() if m else RESERVA
    except OSError:
        return RESERVA
