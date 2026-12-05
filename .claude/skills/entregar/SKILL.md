---
name: entregar
description: >-
  Entrega o trabalho pronto do projeto na ordem certa: testes, Pull Request, merge pela regra do CLAUDE.md,
  entrada no DIARIO.md e limpeza SEGURA da branch e da worktree da própria sessão. Use quando o dono disser
  "entregar", "fechar", "mergear" ou quando o trabalho estiver pronto e testado.
---

# entregar

Fluxo curto (regra de ouro 1: simplicidade). Um passo por vez, comandos simples.

## 1. Antes de começar
- Confirmar em qual branch está (`git branch --show-current`) e que não é `main`. Se for, criar branch própria antes.
- Ler as regras de PR e merge do `CLAUDE.md`. Mudança no passo de aprovação, em gastos pagos, em segredos ou em `.github/workflows/` **espera o ok do dono**: parar e perguntar.

## 2. Testes
- `python -m pytest tests` (Windows) ou `python3 -m pytest tests`. Só seguir com tudo passando.
- Se mexeu no que o carrossel mostra, conferir a prévia real antes do merge (regra do CLAUDE.md).

## 3. Diário
- Acrescentar entrada curta NO TOPO de `DIARIO.md` (feito / decidido / pendente). Repositório público: nada de token, `chat_id`, IP ou dado pessoal.

## 4. Pull Request e merge
- `git add` só do que mudou, commit com a linha de atribuição da sessão, `git push -u origin HEAD`.
- `gh pr create` com título claro. Depois `gh pr merge <n> --squash` quando a regra do CLAUDE.md permitir.
- Conferir que o PR ficou `MERGED` (`gh pr view <n> --json state`) antes de qualquer limpeza.

## 5. Limpeza (só depois do merge confirmado)
Travas, todas valem:
1. Apagar só a **branch e a worktree desta própria sessão**. Nunca as de outras sessões (local, nuvem, servidor, Codex).
2. **Nunca** apagar `main` nem `claude/autopost-dados` (guarda a fila do servidor e as imagens).
3. Usar `git branch -d` (recusa branch não mergeada). **Nunca** `-D`, nunca `--force`, nunca `git stash` (é compartilhado entre worktrees).
4. Se a branch está em uso por uma worktree, não forçar: remover a worktree primeiro (`git worktree remove <caminho>`) só se for a desta sessão e sem mudanças pendentes (`git status` limpo).
5. Qualquer dúvida: **não apagar** e avisar o dono em uma linha. Sobra de branch é inofensiva; apagar errado não é.
6. Terminar com `git fetch origin` e, se estiver numa worktree, deixar a `main` atualizada com `git pull --ff-only origin main` na pasta principal, sem trocar a branch de outra sessão.

## Resposta ao dono
Uma frase com o link do PR e o que mudou, mais o que ficou pendente. Nunca dizer "pronto" se algo falhou: dizer o que falhou.
