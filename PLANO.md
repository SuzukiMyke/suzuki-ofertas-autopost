# Plano — Suzuki Ofertas no automático

Aprovado pelo dono em 28/11/2026. Ordem de execução abaixo; cada etapa só começa quando a anterior gerou resultado visível.

## Decisões já tomadas
- Fontes: **Shopee** (API de afiliado aprovada) e **Amazon** (tem acesso; atenção: a PA-API 5 foi substituída pela **Creators API** em 2026, com OAuth e credenciais novas — confirmar qual ele tem). Mercado Livre não tem API: fica de fora ou entra manual depois. Ele tem outras contas de afiliado.
- Preço aparece na arte, com "Preço sujeito a alteração" (sem horário).
- Simplificação aprovada: burocracia antiga congelada; aprovação via Metricool.
- Tudo feito pela IA. O dono só aprova. Frequência: a IA gerencia, começando devagar e ajustando pelas métricas.
- Orçamento: até **R$ 200/mês** aprovado, **sempre avisado antes** de ativar cada item pago.
- Amazon: o dono já usa a **Creators API** (confirmado).

## Pendência a avaliar
- O "agente de ofertas" que já alimenta os grupos de WhatsApp/Telegram: descobrir onde roda e se exporta dados (o dono não sabe). Se exportar, vira fonte extra. Não bloqueia nada: Shopee + Amazon bastam.

## Etapa 1 — Ofertas reais (custo zero)
- Cliente Shopee Affiliate Open API (GraphQL `https://open-api.affiliate.shopee.com.br/graphql`, assinatura SHA256 com AppId+Secret): `productOfferV2` (título, foto, preço, desconto, comissão, link) e `generateShortLink`.
- Cliente Amazon Creators API (depois da Shopee).
- Ranking simples: desconto %, comissão, preço atrativo, avaliação/vendas; sem repetir produto em 14 dias (arquivo `historico.json`).
- Saída: `ofertas/AAAA-MM-DD.json`.
- Atenção: a assinatura da Shopee precisa do Secret dentro do container (não é token de cabeçalho). Combinar com o dono a forma mais segura disponível no ambiente.

## Etapa 2 — Artes que vendem (custo zero no início)
Templates Pillow 1080×1350 (feed) e 1080×1920 (story), com a foto REAL do produto:
- **Oferta única:** produto grande recortado (rembg), "DE R$ X" riscado, "POR R$ Y" enorme em amarelo, selo "-NN%", logo da loja, logo Suzuki, "Preço sujeito a alteração".
- **Carrossel "Top 5 achadinhos até R$ NN":** capa com gancho forte, 1 produto por slide, último slide = "Comente QUERO" / "Link na bio" / grupos WhatsApp e Telegram.
- **Story diário** com a melhor oferta.
- Legenda escrita pelo Claude: 1ª linha gancho, preço, CTA único, "#publi | link de afiliado", 3–5 hashtags.
- Mostrar amostras ao dono antes de seguir.

## Canais e bio (decidido em 29/11/2026)
- A bio do Instagram já aponta para os canais de ofertas (WhatsApp e Telegram). **Não haverá página de ofertas**: foi removida (`gerar_pagina.py`, `docs/`).
- Os posts levam o seguidor para os canais ("link na bio" = canais). O link de afiliado do produto fica no canal e, mais tarde, na DM (Etapa 4).

## Etapa 3 — Agendamento automático
- Imagens publicadas em URL pública → Metricool (rascunho/revisão) → dono aprova no celular.
- Tarefa agendada diária na nuvem: ofertas → ranking → artes → legenda → Metricool.
- Ritmo inicial sugerido: 1 post de feed/dia + 1 story/dia; Reels entram na etapa 4.
- Relatório semanal pelas métricas do Metricool (alcance, salvamentos, envios, seguidores) e ajuste automático do mix.

## Etapa 4 — IA paga, Reels e crescimento (só com aprovação de custo)
- Nano Banana Pro (edição): coloca o produto real num cenário bonito. ~US$ 0,15/imagem.
- Kling (imagem→vídeo) para Reels de 5–10 s a partir da foto real. ~US$ 0,07/s (2.5 Turbo) → ~US$ 0,35–0,70 por Reel.
- Música em alta pelo próprio Metricool ao agendar Reel.
- Comentário→DM com link (ManyChat Pro ~US$ 15/mês, ou similar nacional como Youze). Decisão do dono (28/11/2026): o link do produto vai na DM, não na imagem nem na legenda (link na imagem não é clicável). A arte e a legenda dizem "Comente QUERO". A mensagem automática da DM deve pedir explicitamente para seguir o perfil e o canal do Telegram, para o Instagram não bloquear/enviar a DM para solicitações.
- Otimizar bio, destaques e fixados.

## Estimativa de custo mensal (fase de teste)
| Item | Custo |
|---|---|
| APIs Shopee / Amazon | grátis |
| Claude (texto e código) | dentro da assinatura atual |
| Metricool | plano atual; Starter ~US$ 20/mês só se faltar recurso |
| Imagens IA (~60/mês) | ~US$ 9 |
| Reels IA (~30/mês, 5 s) | ~US$ 10 |
| ManyChat (opcional, etapa 4) | ~US$ 15 |
| **Total teste** | **~US$ 20–35/mês (+ US$ 20 se Metricool Starter)** |
Valores de referência de nov/2026 (fal.ai, Metricool); confirmar antes de ativar cada item. Teto no código: R$ 200/mês (aprovado pelo dono), avisando o custo antes de ativar cada item.

## Estado e mudanças desde 29/11/2026
- **Publicação:** saiu do Metricool (limite de 20 agendamentos/mês) e foi para a **API oficial da Meta**, com aprovação por botão no
  Telegram e relógio externo (cron-job.org). Veja `README.md` e `ROTINA.md`.
- **Legenda:** sem `#publi` e sem "link de afiliado"; o link vai na DM e no canal.
- **Conferência de preço:** vale para post de produto único (30 min antes, tolerância 5%). Para o carrossel, o dono dispensou:
  o foco passou a ser levar o seguidor aos **canais** (Telegram e WhatsApp), não ao link do produto.
- **Próximos passos:** carrossel de ofertas (QUERO → DM com os canais), fila de agendamento com vários posts por dia, Reels com voz
  (versão grátis primeiro) e, se aprovado o custo, cenário por IA nas imagens.
