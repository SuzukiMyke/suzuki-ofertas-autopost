# Desenho do Reel base (decidido com o dono em 06/12/2026)

## Decisões do dono nesta sessão
- **Frequência: 1 Reel por dia, no mesmo horário**, e subir para 2 só quando a retenção mostrar que vale (as fontes de blog indicam 1 a 2 por dia; conta nova com 3 por dia é apontada como risco; não é dado oficial).
- **Reel não é panfleto.** Ninguém gosta de ver panfleto de ofertas: o Reel mostra o produto em movimento e uso (ver `2026-12-06-reels-virais-achadinhos-e-ofertas-br.md`, partes 1 e 2).
- Clipe de IA: o Canva (plano atual) acabou o limite mensal com 2 clipes; o vidIQ rende ~3 clipes por mês. Para IA em volume, a pesquisa apontou Kling 3.0, Seedance 2.0 Fast e Wan 3.0 (US$ 0,25 a 0,45 por clipe de 5 s) e Veo 3.1 (~US$ 2). **Falta o dono criar conta de API** para um teste comparativo (mesma foto, mesmo pedido); a chave vai só no servidor e no contador de orçamento. Nada decidido ainda.
- A API de afiliado da Shopee **não entrega vídeo do produto** (conferido por introspecção em 06/12: o tipo de produto só tem foto).
- Regra do dono para clipes: o produto **nunca se mexe sozinho**; toda abertura é feita por uma mão visível (registrada em `.claude/skills/reel-listao/SKILL.md`).

## Reel base (sem IA de vídeo, custo zero), 1 por dia
Aproveita `reels/listao.py` (`montar_listao`, que já aceita `clipes` por produto). O que muda em relação ao Reel de teste de 28/11:
1. **Gancho com problema e teto de preço** nos primeiros 3 s ("Cozinha bagunçada? Achados até R$ 20"), texto grande no topo sobre a primeira imagem em movimento, não numa tela azul parada.
2. **Cada produto 4 a 6 s, em 2 cortes** (plano aberto com zoom lento e depois plano fechado em outro recorte da mesma foto), cortes a cada 1,5 a 3 s e fundo desfocado da própria foto, para nunca ficar parado.
3. **Sem tarja de preço grande por produto.** O preço aparece como teto no gancho e, no máximo, num selo pequeno por produto; "Preço sujeito a alteração" só no fecho.
4. **Fala rápida e com humor** (Piper), uma frase por produto dizendo o problema que ele resolve, só com o que o título da loja diz.
5. **Legenda palavra por palavra** e marca discreta (logo pequeno), música baixa se houver trilha livre.
6. **Fecho com um pedido só** ("Comente QUERO"), sem link.
7. **Destaque da semana:** 1 ou 2 Reels por semana trocam o produto principal por um clipe de IA (mão abre ou usa), quando houver conta de API ou plano que permita. Clipe só entra com custo avisado antes.

## Pendências
- Dono: decidir conta de API de vídeo (ou plano Pro do Canva) para os Reels de destaque.
- Implementar o item 1 a 5 em `reels/listao.py` e conferir a prévia no celular antes de ligar no servidor (muda o que o Reel mostra, então PR com prévia).
