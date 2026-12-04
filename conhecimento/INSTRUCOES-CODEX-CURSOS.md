# Roteiro para o Codex estudar os cursos do dono

Para quem lê: você é o Codex, aberto na pasta deste projeto. Leia `CLAUDE.md` e `PLANO.md` antes. Responda em português, curto e direto.
O projeto é o Instagram @suzukiofertas (ofertas de afiliado, feito por IA; o dono só aprova no Telegram). Este repositório é PÚBLICO.

## Tarefa
Estudar os cursos que o dono tem em uma pasta do PC dele (ele diz o caminho) e anotar o que ajuda a conduzir o projeto:
agentes, skills, automação, Claude Code, e qualquer coisa sobre Instagram, Reels e venda de afiliado.

## Como
1. Comece pelo índice: liste módulos e aulas, diga quantas horas há e proponha ao dono por quais começar. Não comece pelo fim.
2. Vídeos: use transcrição LOCAL (a skill `.claude/skills/watch/`: `python .claude/skills/watch/scripts/watch.py <arquivo> --engine local`).
   Não envie vídeo do curso a serviço externo (Gemini etc.). PDFs e textos: leia direto.
3. Uma nota por módulo ou assunto em `conhecimento/`, nome curto em português, por exemplo `curso-claude-agentes.md`.
   Conteúdo: o que a aula ensina, método, passos e o que PODERIA mudar no projeto. Marque cada afirmação como CONFIRMADO (2+ fontes),
   UMA FONTE ou CONFLITO. Nada inventado.
4. NUNCA copie aula, transcrição inteira, slide ou código do curso para este repositório (o conteúdo tem dono e o repositório é público).
   Só resumo de método com palavras suas. Se precisar guardar algo maior, só no PC do dono, fora do repositório.
5. Se um método virar prática repetida, proponha uma skill em `.claude/skills/` e peça o ok do dono.

## Entrega (igual à das outras sessões)
- Branch própria, Pull Request só de documentação, e merge pela regra do `CLAUDE.md` (a `main` é protegida: só por PR).
- Antes de terminar, acrescente uma entrada curta NO TOPO de `DIARIO.md` (feito / decidido / pendente).
- Antes de começar: `git pull` e leia as entradas de cima do `DIARIO.md`, para não repetir o que já foi estudado.

## Limites
Não gastar dinheiro nem ativar item pago; não publicar, aprovar ou agendar nada; nada de segredos, token, chat_id ou dado pessoal no repositório;
não mexer em `.github/workflows/` nem no passo de aprovação. Mudança de produto (carrossel, legenda, Reel) só como PROPOSTA ao dono.
