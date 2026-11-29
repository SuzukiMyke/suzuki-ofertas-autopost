# Rotina diária (roda sozinha; o dono só aprova no Metricool)

Fuso: America/Sao_Paulo. Post do Instagram às **12h**. Marca Metricool `suzukiofertas` (blogId 8137623).
Estado e imagens ficam na branch pública `claude/autopost-dados` (nunca dado pessoal ali).

## Preparar a sessão (sempre)
1. Código está na branch `claude/confident-edison-deiukp`: `git fetch origin claude/confident-edison-deiukp && git checkout claude/confident-edison-deiukp`.
2. `pip install -q -r requirements.txt`. Variáveis já existem no ambiente: TELEGRAM_BOT_TOKEN, TELEGRAM_DONO_CHAT_ID, SHOPEE_APP_ID, SHOPEE_SECRET. Nunca imprimir nem gravar.
3. Carregar as ferramentas do Metricool (ToolSearch "Metricool") antes de usar.

## Passo 1 — gerar e agendar (todo dia ~21h)
1. `python3 postar_dia.py` → imprime JSON com `agenda`, `data_post` e `info_metricool`.
2. `createScheduledPost` com blogId 8137623, `date` = data_post + "-03:00", `info` = `info_metricool` EXATAMENTE como veio (é RASCUNHO: `draft: true`; não mudar).
3. Do resultado, pegar `data.id` e `data.uuid` e rodar `python3 postar_dia.py --registrar AAAA-MM-DD ID UUID`.
4. Se algo falhar, avisar o dono: `python3 -c "import telegram_bot as t; t.avisar_dono('⚠️ ...')"`. Nunca publicar direto.

## Passo 2 — conferir preço (todo dia 11:30, 30 min antes de publicar)
1. `python3 verificar_preco.py` → JSON com `acao`:
   - `nada`: não fazer nada (sem post, já tratado, ou a hora já passou — depois de postado ninguém mexe).
   - `manter`: nada a fazer (cola e canal do Telegram já foram enviados pelo script).
   - `refazer`: `updateScheduledPost` (id/uuid do JSON, blogId 8137623) com `info` = `info_metricool` do JSON. Depois ler o novo `id` no resultado de `getScheduledPosts` do dia e anotar se precisar.
   - `cancelar`: `updateScheduledPost` mantendo o conteúdo e `draft: true` (tira da fila) — o script já avisou o dono no Telegram.
2. Se o post ainda estiver como rascunho não aprovado (11:30), avisar o dono com `avisar_dono`.

## Regras
- Tolerância de preço: 5%. Acima disso refaz (ou cancela se deixou de ser oferta ou saiu do ar).
- Custo zero: nada de IA paga aqui.
- Canal do Telegram: por enquanto só o de teste `@SuzukiLab`.
