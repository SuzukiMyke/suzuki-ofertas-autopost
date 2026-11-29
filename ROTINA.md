# Rotina diária (roda sozinha; o dono só aprova no Metricool)

Fuso: America/Sao_Paulo. Post do Instagram às **12h**, publicado pela API da Meta (@suzukiofertas), depois do OK do dono no Telegram.
Estado e imagens ficam na branch pública `claude/autopost-dados` (nunca dado pessoal ali).

## Preparar a sessão (sempre)
1. Código está na branch `claude/confident-edison-deiukp`: `git fetch origin claude/confident-edison-deiukp && git checkout claude/confident-edison-deiukp`.
2. `pip install -q -r requirements.txt`. Variáveis já existem no ambiente: TELEGRAM_BOT_TOKEN, TELEGRAM_DONO_CHAT_ID, SHOPEE_APP_ID, SHOPEE_SECRET. Nunca imprimir nem gravar.

## Passo 1 — gerar e pedir aprovação (todo dia ~21h)
0. **Olhar a arte antes de mandar ao dono:** `python3 postar_dia.py --prever --gancho "..."` e abrir a imagem impressa (Read). Se o recorte do produto estiver quebrado, com pessoa/mão cortada, manchas, borda branca forte ou foto confusa, tentar a próxima oferta com `--indice 1`, `--indice 2`... (até 5). Se nenhuma servir, avisar o dono e não gerar post.
1. O agente escolhe um **gancho** para o topo da arte (veja regras abaixo) e roda `python3 postar_dia.py --gancho "..."`: escolhe a oferta, gera arte e legenda, guarda na branch de dados e manda ao dono no Telegram a prévia com botões ✅ Aprovar / ❌ Cancelar.
2. Se falhar, avisar o dono: `python3 -c "import telegram_bot as t; t.avisar_dono('⚠️ ...')"`.

## Passo 2 — conferir preço (todo dia 11:30, 30 min antes de publicar)
1. `python3 verificar_preco.py` e ler o JSON (`acao`): `nada` | `manter` | `refazer` | `cancelar`. O próprio script aplica tudo:
   - `manter`: manda a cola ao dono e o post ao canal de teste; avisa se ainda não foi aprovado.
   - `refazer`: gera a arte com o preço novo e pede NOVA aprovação (aprovação anterior vale só para a arte antiga).
   - `cancelar`: avisa o dono; o post não sai.
   - `nada`: já tratado, sem post, ou a hora já passou (depois de postado ninguém mexe).

## Passo 3 — aprovar e publicar (GitHub Actions, a cada 5 min, não é sessão do Claude)
`.github/workflows/publicar.yml` roda `aprovar_e_publicar.py`: registra os toques do dono e publica pela API da Meta
só o que está **aprovado** e cuja hora (12h) já chegou. Nunca publica sem o toque em Aprovar; nunca mexe depois de publicado.
Segredos do workflow (Settings > Secrets > Actions): TELEGRAM_BOT_TOKEN, TELEGRAM_DONO_CHAT_ID, INSTAGRAM_TOKEN (token de usuário do sistema, não expira), INSTAGRAM_USER_ID.

## Regras
- Tolerância de preço: 5%. Acima disso refaz (ou cancela se deixou de ser oferta ou saiu do ar).
- Custo zero: nada de IA paga aqui. Sem limite de 20 posts: o Metricool deixou de ser usado para publicar.
- Canal do Telegram: por enquanto só o de teste `@SuzukiLab`.

## Regras da arte (modelo 'destaque', artes/destaque.py)
- Gancho: até 10 palavras (o código recusa mais que isso), em geral uma pergunta ou surpresa curta, em até 2 linhas
  (ex.: "Omelete sem óleo?"). Só fale do que o produto realmente tem (foto e título da API); nada inventado. **Não cite valores em R$ nem percentuais no gancho**: o preço pode mudar até 5% antes de publicar.
- Uma ideia, um ponto de foco, um pedido ("Comente QUERO"); margem lateral de 76 px; texto com contraste forte.
- Fonte das regras: skills públicas social-graphics e social-graphic, lidas e adaptadas à mão (nada instalado).
