# Live de automação com agentes e vídeo de FFmpeg com Codex (estudo de 06/12/2026)

Dois vídeos que o dono mandou (relatórios no repositório privado, `videos/2026-12-06-UXJOWbxKKhM` e `...-yXwnUu2e4t0`).
UMA FONTE cada; nada testado por nós. Complementa `2026-12-06-videos-de-ia-com-agente-codex-remotion-para-reels.md`.
Li só trechos da live (92 min; ~metade do texto e as partes sobre verificador e vigia); o resto não estudei.

## Live "Claude e Codex para automatizar vídeos" (92 min, comunidade de automação)
- **Cinco níveis de automação:** conversar com a IA (2) → montar um agente que faz tarefa (3) → roda sozinho e avisa o resultado (4) → deixa
  de conferir porque já provou ser confiável (5). Subir de nível só quando a confiança vem de rodar muito tempo certo.
- **Crítico antes de entregar** (o trecho mais útil): um segundo passo dá nota a cada parte do roteiro "como um editor exigente"; exemplo dado: gancho com
  nota 8 ou mais, média acima de 7 e nenhum bloco abaixo de 6. Se não passa, reescreve até 3 vezes; se ainda não passa, **não publica e avisa o humano**.
  Também barra tema fora do público-alvo do canal.
- **Vigia por motor:** a cada 5 min confere estado e conclusão; revisão semanal dos erros, com registro (log) e passagem de contexto entre etapas.
- **Modelo barato para tarefa sem criatividade** (ex.: tradução), caro só onde precisa.
- Afirmações do próprio criador (não verificadas): publica 100+ vídeos por dia, 61% do trabalho 100% automático, 83 mil na comunidade sem tráfego pago.
  É operação de volume em canais de conteúdo, outro jogo que o nosso (1 Reel por dia, produto real, aprovação humana).

## Vídeo "Automatizei edição de vídeo com Codex e FFmpeg" (18 min)
- O agente roda FFmpeg no PC: **comprimir** aula de 679 MB para 23 MB sem perda visível, **tirar ruído e subir o volume**, **cortar silêncios**
  (2:11 → 2:00) e dar zoom em trechos. O criador avisa que cortar silêncio em aula é arriscado (às vezes a pausa é de propósito).
- Fluxo dele (n8n): vídeo no Drive → transcrição → texto de legenda/tags para YouTube, TikTok e Instagram → **agenda em horários fixos (12h e 20h, alternando)**
  → publica e atualiza planilha de status. Lembra o nosso monitor + agendamento.
- Opinião dele (não verificada): o Codex dura mais que o Claude Code antes de bater o limite de 5 h.

## O que PODERIA mudar (só proposta; nada foi alterado)
1. **Crítico de nota no Reel e no carrossel:** antes de mandar a prévia ao Telegram, um passo (a skill `ig-reel`/checklist do carrossel) dá nota ao gancho
   e à fala e, abaixo do corte, reescreve até 3 vezes ou manda avisando que não chegou. Não muda o botão Aprovar, mas mexe no que o dono vê: precisa do ok dele.
2. **Normalizar o volume da voz e comprimir o arquivo do Reel com FFmpeg** (já usamos FFmpeg em `reels/`): conferir se a voz sai em volume parecido em todo Reel. Pequeno ajuste de qualidade, sem custo.
3. **Vigia e revisão semanal:** já temos o monitor e o DIARIO; falta só um resumo semanal de falhas, que cabe no passo do checklist do carrossel (após ~5 carrosséis).
Não seguir: volume de 100 vídeos por dia e canais "dark" sem produto real.
