# Reels: quem faz é o Claude (decisão do dono em 02/01/2027)

O Claude monta os Reels (chat dos Reels) até o dono decidir diferente. O Muse, que fazia isso desde 26/12/2026, parou de montar vídeos
e desativou a produção diária dele no Flow. Carrosséis (10h e 18h) continuam com o Claude e o servidor.
A narração vem sendo gravada pelo Muse, de graça (voz que o dono escolheu em 30/12); ele não disse se isso muda.

## Como o Muse avisa o Claude (vale para o que ele ainda fizer, como Stories)
Depois de cada ação (criou, agendou, publicou, falhou, mudou preço ou horário, recebeu ordem nova do dono), o Muse escreve na conversa dele:

`ATUALIZAÇÃO PARA O CLAUDE: data e hora | o que foi feito | produto, preço e link | situação (aguardando / agendado / publicado / falhou) | link do post`

O Claude lê a conversa em https://muse.ai/ antes de mexer em Reel ou Story e anota o que importa no `DIARIO.md`.

## Regras do dono para os Reels
- Desde 02/01/2027 o preço não aparece no vídeo nem na fala: fica só na legenda (`{preco}` em `reels/<id>.json`; o servidor preenche ao publicar), que termina com uma pergunta de opinião.
- Nada é publicado sem a aprovação do dono.
- Pelo menos 1 Reel por dia, 19h, sem repetir produto (dono, 02/01/2027; antes eram 3 por semana). Lista em `reels-produtos-usados.md`.
- Vídeo só da foto exata do anúncio do link; só publica se o link existir e o preço bater no dia. Preço do dia, sem inventar característica.
- Produtos relacionados no mesmo vídeo e no mesmo patamar de preço (o mais caro até 5x o mais barato). "Achado" só até R$ 100; acima disso, "oferta".
- Texto inteiro dentro do quadro; voz junto com a imagem.
- 1ª linha da legenda: "Segue o perfil e comenta QUERO + o número pra DM chegar 📩" (um produto só: sem "+ o número"). O comentário fixado repete.
- Legenda com "Preço sujeito a alteração", sem "#publi".
- Logo oficial: `brand/logo-suzuki-ofertas.png`. Música só com aprovação prévia. Qualquer gasto: avisar o custo antes.
- Não escrever "passou no canal" se o produto não passou.

## O que o Claude fez até 26/12
- Reel do fone OWS: está publicado (https://www.instagram.com/reel/DhUUwZLJLI4/) com R$ 32,20.
- Reel do suporte de notebook (R$ 19,99, https://s.shopee.com.br/8AYinoTfsx): prévia no Telegram para 28/12 19h, sem aprovação. Não publicar outro no mesmo horário sem o dono cancelar este.
- 10 amostras de Reel "convite" (3 produtos, um pedido por vídeo, canal do WhatsApp ou seguir o perfil), não publicadas: branch `claude/reels-convite`.

## Qualidade (dono, 28/12)
- Todo pedido de Reel segue `conhecimento/padrao-de-excelencia-reels.md`: pedido completo, 4 quadros antes, vídeo assistido e com notas antes da prévia.
