# Rotina diária (roda sozinha; o dono só aprova no Metricool)

Fuso: America/Sao_Paulo. Post do Instagram às **12h**, publicado pela API da Meta (@suzukiofertas), depois do OK do dono no Telegram.
Estado e imagens ficam na branch pública `claude/autopost-dados` (nunca dado pessoal ali).

## Preparar a sessão (sempre)
1. Código está na branch `claude/confident-edison-deiukp`: `git fetch origin claude/confident-edison-deiukp && git checkout claude/confident-edison-deiukp`.
2. `pip install -q -r requirements.txt`. Variáveis já existem no ambiente: TELEGRAM_BOT_TOKEN, TELEGRAM_DONO_CHAT_ID, SHOPEE_APP_ID, SHOPEE_SECRET. Nunca imprimir nem gravar.

## Passo 1 — gerar e pedir aprovação (todo dia ~21h)
0. **Olhar a arte antes de mandar ao dono:** `python3 postar_dia.py --prever` e abrir a imagem impressa (Read). Se a foto for pequena, tiver texto da loja em cima, ou estiver confusa, tentar a próxima oferta com `--indice 1`, `--indice 2`... (até 5). Se nenhuma servir, avisar o dono e não gerar post.
1. Roda `python3 postar_dia.py`: escolhe a oferta, gera arte e legenda, guarda na branch de dados e manda ao dono no Telegram a prévia com botões ✅ Aprovar / ❌ Cancelar.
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

## Regras da arte (modelo 'original', artes/original.py)
- **Foto com cenário** (a da loja já traz ambiente): usa a foto ORIGINAL inteira, sem recorte e sem trocar o fundo, só com a
  etiqueta de preço (e desconto) e o logo pequeno. Feed em 4:5 (1080x1350); story/reels em 9:16 (1080x1920).
- **Foto de fundo liso** (estúdio): precisa de cenário por IA (a validar; custo a aprovar). Enquanto isso, essas ofertas ficam de fora.
- O modelo 'destaque' (produto recortado sobre fundo colorido, estilo panfleto) está **aposentado**: o dono achou que piorava a imagem.
- Sem "Comente QUERO" na imagem do carrossel, só no último slide. Sem `#publi`. Preço da API com "Preço sujeito a alteração" na legenda.
- Antes de mandar ao dono, olhar a arte (`--prever`): foto pequena, texto da loja em cima ou foto confusa → `--indice N`.
