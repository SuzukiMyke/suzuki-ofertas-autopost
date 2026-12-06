# Checklist de conferência do carrossel (a partir das 5 regras, experimento de 06/12/2026)

Origem: `2026-12-06-carrossel-5-regras-flopa-vs-viraliza.md` (UMA FONTE, a testar). Usar ao conferir a **prévia** de um carrossel, antes do toque em Aprovar.
É uma lista de olhar, não um portão: não bloqueia nada e não muda o código (regra de ouro 1).

1. **Ordem de leitura:** o olho vai do título para a foto e para o preço, de cima para baixo e da esquerda para a direita?
2. **Formato 1080x1350 (4:5):** já garantido por teste (`tests/test_artes.py`). Nada a conferir.
3. **Contraste:** o título e o preço continuam legíveis no celular com brilho baixo? Nenhum texto cinza em fundo escuro.
4. **Função por slide:** a capa para o scroll? Cada slide seguinte tem um papel claro (produto, preço, fecho com a chamada)? Nenhum slide "solto".
5. **Imagem integrada:** a foto real do produto tem luz e sombra que combinam com o fundo, sem parecer colada? (A foto continua sempre a real da loja.)

## Como registrar o resultado do experimento
Depois de uns 5 carrosséis, anotar no `DIARIO.md` em 1 linha quais itens falharam mais vezes (ex.: "contraste do preço"). Só então propor mudança na arte.
