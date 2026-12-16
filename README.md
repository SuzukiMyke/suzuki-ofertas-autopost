# suzuki-ofertas-autopost

Posts automáticos para o Instagram **@suzukiofertas** (ofertas com links de afiliado). A IA escolhe as ofertas, gera as artes
e a legenda e pede aprovação no Telegram; o dono só toca em **✅ Aprovar** no celular.
Leia também: `CLAUDE.md` (regras do projeto), `PLANO.md` (plano e decisões), `ROTINA.md` (roteiro da rotina).

> Este repositório é **público**. Nunca coloque aqui token, chave, `chat_id` do dono, IP do servidor ou qualquer dado pessoal.

## Como funciona (o dia a dia)

Tudo roda num **servidor Ubuntu do dono, ligado 24h** (`servidor.py`, serviço `suzuki-autopost` do systemd):

```
21h07  gera o CARROSSEL do dia (capa + produtos + último slide "Quer ficar por dentro das ofertas? COMENTE QUERO")
       → manda a PRÉVIA ao dono no Telegram (✅ Aprovar / ❌ Cancelar / 📋 Copiar DM dos canais)
toque  registra na hora e troca os botões por "✅ Aprovado — publica às HH:MM" (ou "❌ Cancelado")
18h    publica no Instagram pela API da Meta (só o que está APROVADO e na hora) e avisa no Telegram
       → os produtos (com link de afiliado) vão para o canal do Telegram
```

- **Nada vai ao Instagram sem o toque em Aprovar.** Depois de publicado, nada mexe no post.
- Preço sempre vem da API da Shopee, com "Preço sujeito a alteração". Legenda sem link, sem `#publi` e sem explicar a DM
  (decisão do dono): "Quer ficar por dentro das ofertas? Comente QUERO". Quem comentar recebe por DM o link dos canais
  (Telegram e WhatsApp), que o dono copia com o botão da prévia.
- A foto é a **original da loja** (com o cenário dela) só com a etiqueta de preço. Foto de fundo liso/branco (estúdio) fica de fora
  até existir cenário por IA (a decidir; custo a aprovar).
- Carrossel não tem conferência de preço (decisão do dono). Post de produto único tem (`verificar_preco.py`, tolerância de 5%).

## Aprender com vídeos (link no bot)

O dono manda o **link** de um vídeo (YouTube etc.) ao bot `@SzkResposta_bot`. O servidor (`videos.py`) baixa o vídeo em baixa resolução, tira até
12 quadros, pega a legenda pronta ou transcreve a fala (`transcrever.py`, faster-whisper "small" no processador), e grava
`videos/<data>-<id>/relatorio.md` (+ quadros reduzidos) no **repositório PRIVADO de conhecimento** (clone em `CONHECIMENTO_DIR`; sem ele nada é processado: nunca cai no repositório público). O **vídeo baixado e a pasta de trabalho são apagados** no fim,
mesmo com erro; relatórios com mais de 14 dias saem às 4h10. O bot avisa "✅ Vídeo processado". Depois a IA lê o relatório e escreve a nota
em `conhecimento/` (ou uma skill).
Programas no servidor: `ffmpeg` (apt) e, no venv, `yt-dlp` e `faster-whisper`.

## Converter ofertas encaminhadas (link no bot)

O dono **encaminha** ao `@SzkResposta_bot` uma oferta de outro canal (ou cola o link). O servidor (`ofertas/encaminhar.py`) acha o link
de Shopee, Mercado Livre ou Amazon (também escondido em palavra ou botão), troca pelo **nosso** link e confere o preço atual na loja:
- preço igual ao do post (até R$ 1,00 de diferença) → posta direto no canal, no formato do canal (🛍️ nome / De / Por / 🛒 link);
- preço diferente, ou sem como conferir → manda a prévia com o preço atual e os botões **SIM** (posta com o preço novo) / **NÃO**.
**Imagem:** se o post trouxer imagem sem logo/@/marca d'água de outro canal e sem preço escrito (conferido pelo Claude do servidor, `ofertas/imagem_post.py`), ela é reaproveitada; senão, vai a foto da loja.
Canal: `CANAL_ENCAMINHADAS` no código (hoje `@SuzukiLab`, teste). Links de cupom e de loja são pulados; vale o primeiro link de produto.
- **Shopee:** abre o link curto, acha o produto e pega preço, foto e o nosso link pela API de afiliados.
- **Mercado Livre** (sem API de afiliado): gera o `meli.la` pelo mesmo gerador do portal, com a sessão logada da conta, e lê nome,
  preço, Pix e foto da página pública do nosso link. Quando a sessão expira, o bot avisa: é só copiar o Cookie de novo.
- **Amazon:** preço e foto pela Creators API; o link curto (`link.amazon`/`amzn.to`) sai pela SiteStripe com a sessão da conta de
  associado. Sem a sessão, posta com o link da API e avisa.

- **Posts de cupom** (`ofertas/cupons.py`): lista de cupons do ML (cada cupom com codigo) vira o post do dono: imagem `brand/cupom-mercado-livre.jpg`, o texto dele e UM link so, o da lista dele (`ML_LISTA_LINK`); os links 'Valido na lista' dos outros afiliados saem (levam ao perfil e a lista do outro, com a tag dele). So entram cupons que nao sairam nas ultimas 24 h. Cupons da Shopee viram o post com os 2 links de resgate do dono (`SHOPEE_RESGATE_1/2`), com a imagem do post de origem (a tela de resgate do site) quando nao tem logo de outro canal, que tambem entram em todo post de produto da Shopee. 'Cupom esgotado' so e avisado para cupom que o proprio canal postou (na ultima semana), como resposta ao post original. Post de produto do ML com cupom sai no formato do dono (`CUPOM: CODIGO` + aviso). Os cupons postados ficam em `~/.suzuki-cupons.json`.
- **Awin (Nike, Kabum, adidas, Polishop, LG, Mizuno, Fut Fanatics), Netshoes (Rakuten) e Magalu (Magazine Voce):** sem API de preco, entao so se troca o link pelo nosso e vale o preco do post (`ofertas/parceiros.py`). Awin: `cread.php` com o ID de afiliado (`AWIN_PUBLISHER_ID`, padrao 3135264) e o codigo de cada loja. Netshoes: `RAKUTEN_ID` no `~/.suzuki.env` (o `id` do link de afiliado da Rakuten). Magalu: troca a loja de outro afiliado por `magazinemykesuzuki` (`MAGALU_LOJA`). Cupom nominal da Netshoes: o codigo do canal de origem vira `SUZUKI`. Os links encurtados dos canais (tinyurl, is.gd, tidd.ly, ofertou.ai, pobres.com.br...) sao abertos ate a loja. Reserva e Decathlon (Awin) ficam de fora ate termos o codigo deles.

**Como copiar o Cookie** (Chrome, logado na conta): abra a página (ML: `mercadolivre.com.br/afiliados/linkbuilder`;
Amazon: qualquer produto em `amazon.com.br` com a barra SiteStripe), aperte F12 → aba **Rede** (Network) → recarregue → clique na
primeira linha → **Cabeçalhos de solicitação** → copie o valor inteiro de `cookie`. Cole no `~/.suzuki.env` do servidor entre aspas
e reinicie o serviço. O Cookie é a sessão da conta: nunca mandar por chat nem pôr no git.

## Monitor de canais (ofertas em tempo real)

`monitor.py` roda dentro do `servidor.py` e usa uma **conta própria do Telegram** (número só para isso, com verificação em duas
etapas) para "ouvir" os canais de `monitor_canais.json`. Post novo com link de loja → o mesmo conversor das encaminhadas, em
modo automático: posta sem aviso, só manda SIM/NÃO quando a loja mostra outro preço, não repete produto
(`repetir_depois_horas`, hoje 120 h: só reposta antes disso se o preço cair), respeita `desconto_minimo` (%), `max_por_hora` (0 = sem limite) e
`horario` (hoje 07:00 às 23:30, hora de Brasília: de madrugada não posta; aviso de cupom esgotado só é registrado). A conta só lê os canais.
**Ligar (uma vez, no servidor):**
1. `.venv/bin/pip install telethon`
2. Gravar `TG_API_ID` e `TG_API_HASH` (de my.telegram.org, com a conta do monitor) no `~/.suzuki.env`.
3. `.venv/bin/python entrar_monitor.py`: pede o número, o código e a senha de duas etapas (o dono digita) e confere os canais.
4. `sudo systemctl restart suzuki-autopost`. O log mostra `monitor: ouvindo N canal(is)`.
Para mudar canais ou regras, edite `monitor_canais.json` (via PR). O servidor reinicia sozinho quando a `main` muda.

## Peças do sistema

| O quê | Para quê |
|---|---|
| `servidor.py` | roda 24h no servidor: ouve o Telegram, publica no horário, gera o carrossel às 21h07, processa links de vídeo |
| `videos.py`, `transcrever.py` | link de vídeo -> relatório pequeno (legenda/transcrição + quadros); apaga o vídeo e os relatórios velhos |
| `postar_carrossel.py`, `artes/carrossel.py` | escolhe ofertas, monta as lâminas (4:5, 1080x1350) e a legenda, pede aprovação |
| `artes/original.py` | foto original + etiqueta de preço; `tem_cenario()` separa foto com cenário de fundo liso |
| `postar_dia.py`, `verificar_preco.py` | post de uma foto só e conferência de preço (uso manual / workflows de teste) |
| `aprovar_e_publicar.py` | registra os toques e publica o que está aprovado (usado pelo servidor) |
| `instagram.py` | publica foto e carrossel pela API da Meta (login unificado, token de usuário do sistema) |
| `telegram_bot.py` | prévia com botões, botões que somem, cola, avisos, post no canal |
| `pipeline.py` | regras (horários, tolerância, repetição) e estado na branch de dados |
| `ofertas/` | cliente da Shopee Affiliate API e ranking (desconto, comissão, vendas, avaliação; sem repetir; sem marca de terceiros) |
| `ofertas/encaminhar.py`, `links.py`, `mercadolivre.py` | conversor de ofertas encaminhadas (links, preço, SIM/NÃO, post no canal) |
| `servidor/suzuki-autopost.service` | modelo do serviço do systemd |
| `.github/workflows/` | `publicar.yml` (**desligado**, reserva), `gerar*.yml` e `conferir.yml` (só disparo manual de teste) |

**Estado e imagens** ficam na branch pública `claude/autopost-dados` (`agenda/<id>.json`, `posts/…`, `historico.json`,
`titulos_recentes.json`). Status: `aguardando` → `aprovado` → `publicado` (ou `rejeitado`, `cancelado`, `falhou`).

## Segredos (nenhum está no código)

| Nome | Onde fica |
|---|---|
| `TELEGRAM_BOT_TOKEN`, `TELEGRAM_DONO_CHAT_ID` | servidor (`~/.suzuki.env`, permissão 600) e Secrets do GitHub |
| `INSTAGRAM_TOKEN`, `INSTAGRAM_USER_ID` | servidor e Secrets do GitHub (token de usuário do sistema; não expira) |
| `SHOPEE_APP_ID`, `SHOPEE_SECRET` | servidor e Secrets do GitHub |
| `ML_COOKIE`, `ML_ETIQUETA` | servidor: sessão da conta de afiliado do ML e a etiqueta em uso (conversor de encaminhadas) |
| `TG_API_ID`, `TG_API_HASH` | servidor: chave da API do Telegram da conta do monitor de canais (my.telegram.org) |
| `AMAZON_SITESTRIPE_COOKIE` | servidor: sessão da conta de associado (link curto da Amazon); sem ela, link da API |
| `TELEGRAM_CANAL` | servidor: canal onde o bot posta (carrossel e conversor). Canal **privado** usa o ID numérico (`-100…`): encaminhe qualquer mensagem do canal ao bot e ele responde com o ID. Padrão `@SuzukiLab` (teste). |

O servidor acessa o GitHub por uma **deploy key** (escrita só neste repositório). Os logs do servidor nunca mostram segredos.

## Serviços externos

- **Meta (app "Suzuki Ofertas Posts")**: caso de uso Instagram, login unificado; portfólio "Suzuki Ofertas"; `@suzukiofertas` é conta
  profissional e testadora do app; modo de desenvolvimento. Limite da API: bem acima do necessário (~100 publicações/24h).
- **Telegram**: bot `@SzkResposta_bot`; canal de teste `@SuzukiLab` (o real, `t.me/SuzukiOfertas`, só quando o dono mandar).
- **Metricool**: não publica mais (plano com limite de 20 agendamentos/mês). Serve só para métricas.
- **GitHub Actions / cron-job.org**: desligados (o servidor 24h substituiu). `publicar.yml` desativado e o job do cron-job.org pausado.
  Para voltar à reserva: reativar os dois e **parar o serviço do servidor** (só um pode ouvir o Telegram).

## Como operar

```bash
# no servidor (ssh suzuki@IP-do-servidor)
systemctl is-active suzuki-autopost            # tem que dizer "active"
journalctl -u suzuki-autopost -n 30 --no-pager # últimos registros (sem segredos)
cd ~/suzuki-ofertas-autopost && git pull -q && sudo systemctl restart suzuki-autopost   # atualizar o código
.venv/bin/python postar_carrossel.py --prever  # só gera as lâminas para olhar (não envia nada)

# em qualquer máquina
python3 -m pytest tests                        # testes (sem rede)
```

- **Pausar tudo:** `sudo systemctl stop suzuki-autopost`.
- **Token do Instagram:** se parar de funcionar, gere outro em developers.facebook.com → app → Casos de uso → "Gerar tokens de acesso"
  e troque `INSTAGRAM_TOKEN` no `~/.suzuki.env` do servidor (e no Secret do GitHub, de reserva); depois reinicie o serviço.
- **Código novo:** vai por pull request para a `main`; o servidor se atualiza sozinho às 21h07 ou com o `git pull` acima.

## Estado atual (30/11/2026)

Pronto e funcionando: carrossel de ofertas gerado no servidor → aprovação por botão no Telegram → publicação no horário pela API da Meta.
Em espera por decisão do dono: cenário por IA para fotos de fundo liso (custo), canal real do Telegram, Reels com voz
(antes, avaliar o plugin de aprender com vídeos).
