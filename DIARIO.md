# Diário do projeto

Cada sessão (local, nuvem ou servidor) lê este arquivo ao começar e, antes de terminar, escreve uma entrada **no topo** (a mais nova primeiro).
Regras e formato em `CLAUDE.md` ("Diário"). Repositório público: nada de token, chat_id, IP ou dado pessoal aqui.

Formato de cada entrada (poucas linhas, sem enfeite):

```
## AAAA-MM-DD · quem (local/nuvem/servidor + assunto)
- Feito: ...
- Decidido (e por quem): ...
- Pendente / quem precisa agir: ...
```

---

## 2026-12-02 · local (Windows): Hermes, GitHub CLI e leitura do estado do projeto
- Feito: Hermes Agent instalado no PC do dono e configurado só como **ponte para outros modelos** (fallback para `claude-sonnet-5`); `HERMES.md` foi criado e removido (PRs #34 e #35), a única fonte de regras é o `CLAUDE.md`. GitHub CLI instalado e logado no PC: sessão local agora abre e mergeia PR sozinha. Este `DIARIO.md` criado.
- Feito (omeleteira): cena do Gemini com luz integrada (v4, base da v5 feita na nuvem em 29/11, que o dono já postou). Preço conferido na Shopee em 02/12: R$ 105,90 (de R$ 149,15, -29%), "manter".
- Decidido (pelo dono): Claude Code é o agente principal; Hermes só para acessar outros modelos. Estado do projeto passa a ser registrado neste diário, porque a sessão local não consegue ler as conversas da nuvem (API recusa: "requer dispositivo confiável").
- Estado lido dos commits e da branch `claude/autopost-dados` (a nuvem completa): produção no servidor Ubuntu 24h; carrossel às 21h07, aprovação por botão no Telegram, publicação às 18h pela API da Meta; publicados 28/11, 30/11, 01/12 (10h e 18h); o de 02/12 às 18h aguardava aprovação. Em andamento: Reel vertical grátis, Story de oferta, temas por dia (quarta até R$ 30, sexta combo R$ 200), notas de 21 vídeos de achadinhos.
- Pendente: a sessão "02 · Servidor: temas, Story e Reel" estava **aguardando resposta do dono**. Cenário por IA para fotos de fundo liso e IA de vídeo para Reels: decisão de custo do dono. As sessões 00 e 01 da nuvem devem acrescentar aqui o que sabem.
