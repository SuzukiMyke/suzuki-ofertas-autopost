# suzuki-ofertas-autopost

Posts automáticos para o Instagram **@suzukiofertas** (ofertas com links de afiliado). A IA escolhe a oferta,
gera a arte e a legenda e pede aprovação no Telegram; o dono só toca em **✅ Aprovar** no celular.
Leia também: `CLAUDE.md` (regras do projeto), `PLANO.md` (plano e decisões), `ROTINA.md` (roteiro das sessões automáticas).

> Este repositório é **público**. Nunca coloque aqui token, chave, `chat_id` do dono ou qualquer dado pessoal.

## Como funciona (o dia a dia)

```
21h07  GitHub Actions (gerar.yml)     → escolhe a oferta, gera a arte (foto original + preço) e a legenda
                                        → manda a PRÉVIA ao dono no Telegram (✅ Aprovar / ❌ Cancelar)
11h30  GitHub Actions (conferir.yml)  → confere o preço (tolerância 5%) e manda a "cola" ao dono
12h    GitHub Actions (publicar.yml)  → registra o toque do dono; se APROVADO e a hora chegou,
                                        publica no Instagram pela API da Meta e avisa no Telegram
```

Os três são disparados pelo **cron-job.org** (POST na API do GitHub); o relógio do próprio GitHub é lento e serve só de reserva.

- **Nada vai ao Instagram sem o toque em Aprovar.** Depois de publicado, nada mexe no post.
- Preço sempre vem da API da Shopee, com "Preço sujeito a alteração". A legenda não leva link nem `#publi`
  (decisão do dono, 29/11/2026): o link do produto vai na DM ("Comente QUERO") e no canal.
- A foto é a **original da loja** (com o cenário dela), só com a etiqueta de preço. Fotos de fundo liso esperam o cenário por IA.

## Peças do sistema

| O quê | Onde roda | Para quê |
|---|---|---|
| `postar_dia.py` | GitHub Actions (`gerar.yml`) | escolhe a oferta, gera arte/legenda, guarda e pede aprovação |
| `verificar_preco.py` | GitHub Actions (`conferir.yml`) | confere o preço 30 min antes; refaz ou cancela se mudou mais de 5% |
| `aprovar_e_publicar.py` | GitHub Actions | lê os toques (Aprovar/Cancelar) e publica o que está aprovado e na hora |
| `.github/workflows/publicar.yml` | GitHub Actions | roda o worker; disparado pelo cron-job.org (e, de reserva, pelo relógio do GitHub) |
| `instagram.py` | worker | publica foto (e carrossel) pela API da Meta (login unificado, token de usuário do sistema) |
| `telegram_bot.py` | todos | prévia com botões, cola com botão "copiar DM", avisos, post no canal |
| `pipeline.py` | todos | regras (tolerância de preço, horário, repetição), estado na branch de dados |
| `ofertas/` | sessão | cliente da Shopee Affiliate API e ranking (desconto, comissão, vendas, avaliação; sem repetir) |
| `artes/original.py` | sessão | arte do feed 4:5 (e story 9:16): foto original da loja + etiqueta de preço |
| `artes/render.py`, `artes/estilos.py`, `artes/legenda.py` | sessão | recorte do produto, modelos antigos, nome curto, legendas |

**Estado e imagens** ficam na branch pública `claude/autopost-dados` (`agenda/<id>.json`, `posts/…`, `historico.json`,
`titulos_recentes.json`): cada sessão agendada começa do zero e a Meta precisa de URL pública da imagem.
Status de um post: `aguardando` → `aprovado` → `publicado` (ou `rejeitado`, `cancelado`, `falhou`).

## Segredos e variáveis (nenhum está no código)

| Nome | Onde fica | Usado por |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | ambiente do Claude **e** Secrets do GitHub | bot `@SzkResposta_bot` |
| `TELEGRAM_DONO_CHAT_ID` | ambiente do Claude **e** Secrets do GitHub | conversa privada do dono (dado pessoal) |
| `INSTAGRAM_TOKEN` | Secrets do GitHub | publicação (token de usuário do sistema; não expira) |
| `INSTAGRAM_USER_ID` | Secrets do GitHub | id da conta do Instagram |
| `SHOPEE_APP_ID`, `SHOPEE_SECRET` | Secrets do GitHub | API de afiliado da Shopee |
| `TELEGRAM_CANAL` (opcional) | ambiente | canal de destino; padrão `@SuzukiLab` (**canal de teste**) |
| token `cron-publicar` (GitHub) | só dentro do cron-job.org | permite só **disparar** o workflow deste repositório |

## Serviços externos

- **Meta (app "Suzuki Ofertas Posts")**: caso de uso Instagram com login unificado; portfólio "Suzuki Ofertas";
  `@suzukiofertas` é conta profissional e testadora do app. Modo de desenvolvimento (sem revisão da Meta).
- **GitHub Actions**: `publicar.yml`. **cron-job.org**: job "Publicar Suzuki Ofertas" (POST `…/workflows/publicar.yml/dispatches`,
  corpo `{"ref":"main"}`, a cada 5 min). O relógio do próprio GitHub é lento e fica só como reserva.
- **Telegram**: bot `@SzkResposta_bot` (admin do canal de teste `@SuzukiLab`). Canal real: `t.me/SuzukiOfertas`.
  WhatsApp: canal do Suzuki Ofertas (link na DM dos canais, em `telegram_bot.py`).
- **Metricool**: **não publica mais** (o plano tem limite de 20 agendamentos/mês). Serve só para métricas.
- Nenhum servidor nosso fica ligado: as sessões do Claude e as máquinas do GitHub nascem e morrem a cada execução.

## Regras que valem

- Aprovação humana por botão no Telegram. Tolerância de preço de 5% (acima: refaz com nova aprovação ou cancela).
- Arte = foto original da loja (com o cenário dela) + etiqueta de preço; fundo liso pede cenário por IA (a validar). Olhar a arte antes de mandar ao dono (`--prever`):
  foto pequena, texto da loja em cima ou foto confusa → próxima oferta (`--indice N`).
- Canal do Telegram: por enquanto só o de teste (`@SuzukiLab`) até o dono liberar o `@SuzukiOfertas`.
- Custo: nada de IA paga sem o dono aprovar o custo antes (teto de R$ 200/mês).

## Como operar

```bash
python3 -m pytest tests                              # testes (sem rede)
python3 postar_dia.py --prever                     # só gera a arte local para olhar
python3 postar_dia.py                              # gera, guarda e manda a prévia ao dono
python3 postar_dia.py --agora                      # TESTE: publica assim que o dono aprovar
python3 verificar_preco.py [AAAA-MM-DD]              # confere o preço do post do dia
python3 aprovar_e_publicar.py                        # o que o workflow roda (cuidado: pode publicar)
python3 telegram_bot.py teste                        # cola de teste ao dono + post no canal de teste
```

- **Pausar tudo:** desligue o job no cron-job.org (e, se quiser, desative o workflow em Actions).
- **Token do Instagram:** se parar de funcionar, gere outro em developers.facebook.com → app → Casos de uso →
  "Gerar tokens de acesso" e troque o segredo `INSTAGRAM_TOKEN`.
- **Sessões agendadas do Claude não funcionam para isso:** não conseguem gravar na branch de dados (403). Por isso tudo roda no GitHub Actions.
- **Ver erros:** aba Actions do GitHub (execuções do "Aprovar e publicar"); o worker também avisa o dono no Telegram.

## Estado atual (29/11/2026)

Pronto e testado de ponta a ponta: oferta → arte → aprovação no Telegram → publicação real no Instagram.
Em andamento: fila com vários posts por dia, **carrossel de ofertas** (último slide chama para os canais) e
Reels com voz. Ideias avaliadas: cenário por IA nas imagens (custo a aprovar), vídeos da loja (a API da Shopee
não traz vídeo).
