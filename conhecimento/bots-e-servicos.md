# Bots, serviços e canais (mapa para não esquecer)

Atualizado em 06/12/2026. Repositório público: **sem token, sem ID de canal, sem IP**. Token só no cofre/`.env` do servidor.
Regra: **um bot = um programa ouvindo** (dois ouvintes do mesmo bot dão erro 409). Antes de reutilizar um bot, conferir aqui.

## Bots do Telegram

| Bot | Para que serve | Onde roda | Confirmado por |
|---|---|---|---|
| `@SuzukiAuto_bot` | **Ponte Telegram–WhatsApp** (lê o canal e manda ao WhatsApp). Admin do canal Suzuki Ofertas. **Não revogar o token sem atualizar o `.env` da ponte.** | Servidor, contêiner `hideki-bridge` | Conferido no servidor (`getMe`) em 06/12 |
| `@SuzukiLab_Bot` | **Só testes.** Worker de postagem automática: recebe oferta encaminhada, converte o link, posta no canal Suzuki Lab (privado). | Servidor, contêiner `suzuki-mobile-worker` | Log do worker + código |
| `@SuzukiOfertas_bot` | Recebe os dados da **extensão do Chrome** (projeto `SuzukiOfertas-Auto`, adaptador da extensão). | PC do dono, sob demanda | Dono (não conferi se só envia ou também escuta) |
| `@SzkNotify_bot` | **Avisos de erro** dos canais e pontes. | Não achei no código local | Dono |
| `@SzkResposta_bot` | **Bot do autopost**: botões de Aprovar/Cancelar do carrossel, encaminhar oferta/colar link no privado e vídeos. Em uso (sem webhook). | Servidor, serviço `suzuki-autopost.service`, token em `~/.suzuki.env` | Conferido no servidor (`getMe`) em 06/12 |
| `@Suzukimonitor_bot` | **Publica no canal Suzuki Ofertas** o que o monitor dos 4 canais e o conversor do autopost geram. Só posta no canal (admin com permissão de postar); botões e conversa com o dono continuam no `@SzkResposta_bot`. Entra pela variável `TELEGRAM_BOT_TOKEN_CANAL` em `~/.suzuki.env`. | Servidor, dentro do `suzuki-autopost.service` | Dono criou e pôs como admin em 06/12; token ainda a gravar |

## Contêineres no servidor
- `hideki-bridge-amfhaoie-bridge-1`: ponte Telegram–WhatsApp (reinício automático ligado).
- `suzuki-mobile-worker`: worker de postagem automática, imagem `suzuki-mobile-worker:privado-20261206`; canal vem de `SUZUKILAB_CHAT_ID` no `compose.yaml` do servidor.
- O autopost (Instagram, `main` do repositório) roda por agendamento no servidor, fora desses contêineres.

## Canais
- **Suzuki Lab** (privado): testes. É onde o worker posta hoje.
- **Suzuki Ofertas** (`t.me/SuzukiOfertas`, aberto): produção. `@SuzukiAuto_bot` já é admin.

## Código do worker
`C:\Projetos\SuzukiOfertas-AgenteAutomatico` (só no PC do dono, fora do GitHub). Variáveis novas: `SUZUKILAB_CHAT_ID` (canal por ID, privado ou aberto) e `SUZUKI_BOT_USERNAME` (nome do bot, sem @).

## Migração Lab → Suzuki Ofertas (monitor dos 4 canais)
1. Dono grava o token do `@Suzukimonitor_bot` no servidor como `TELEGRAM_BOT_TOKEN_CANAL` (sem passar pelo chat).
2. Troca `TELEGRAM_CANAL` para `@SuzukiOfertas` no `~/.suzuki.env` e reinicia o `suzuki-autopost` (só quando o dono mandar).
3. Troca o canal lido pela ponte do WhatsApp (`TELEGRAM_CHANNEL_ID` no `.env` dela) e reinicia.
- O worker de encaminhar (`@SuzukiLab_Bot`, contêiner `suzuki-mobile-worker`) **não** entra nessa migração: continua só para testes no Suzuki Lab. Uma 2ª cópia dele (`suzuki-mobile-worker-prod`) foi criada por engano e está **parada**; pode ser apagada.
