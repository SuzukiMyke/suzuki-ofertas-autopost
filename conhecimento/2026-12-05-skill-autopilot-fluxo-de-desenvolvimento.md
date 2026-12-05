# Reel "skill autopilot" no Claude Code (05/12/2026)

Fonte: 1 Reel de Instagram (2 min 10 s) de um criador de programação, enviado pelo dono em 05/12/2026. **UMA FONTE.**
A transcrição automática erra alguns termos (ex.: "cloud" = Claude, "kit rub" = GitHub, "barro autopilot" = comando `/autopilot`). O que ele diz sobre ganho de produtividade não foi verificado.

## O método que ele descreve
Uma skill própria (criada com a skill nativa `skill-creator`) que, num só comando, roda o fluxo de desenvolvimento inteiro e igual para todos:
brainstorm → plano → execução com testes primeiro (TDD) → revisão do código em 3 a 5 ciclos → branch e commits → Pull Request → mais 2 a 3 ciclos de revisão na PR → merge na `main` → pull/push na ordem certa → apagar worktree e branches antigas.
São "10 etapas". Ganchos (notificação, teste de banco) entram na própria skill; ao subir a skill no GitHub, o time todo usa o mesmo padrão.

## Estrutura do Reel (gancho)
1. Abertura de promessa ("isso vai mudar a tua vida", "ninguém faz isso").
2. Mostra o fluxo em lista rápida, sem tela de código.
3. **Fecho de isca de engajamento**: "se esse vídeo engajar, eu gravo o tutorial completo", "comenta se você entendeu". Pede comentário em troca de conteúdo futuro.

## Relação com o projeto
- Já temos parte disso: PR com testes, merge pela regra do `CLAUDE.md`, diário, skills em `.claude/skills/`. O que NÃO temos é um comando único que faça tudo na ordem (incluindo limpar worktree e branches velhas).
- A regra de ouro 1 (simplicidade) vale: não criar 10 etapas com ciclos longos de revisão; o projeto já foi cobrado por excesso de burocracia.

## O que PODERIA mudar no projeto (proposta, nada aplicado)
- Uma skill curta `/entregar` com só o essencial: rodar os testes, abrir PR, merge pela regra do `CLAUDE.md`, atualizar `DIARIO.md`, limpar branch e worktree. Seria criada com o skill-creator e só depois do ok do dono.
- Conteúdo: o fecho "comenta se entendeu" é isca de engajamento; no perfil usamos "comente QUERO" para entregar o link, que é uma troca mais honesta.
