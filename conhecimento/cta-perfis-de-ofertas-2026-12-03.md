# CTA dos perfis de ofertas e achadinhos no Instagram (visto em 03/12/2026)

Fonte: 10 posts abertos no Instagram do dono (hashtags #achadinhos e #canaldeofertas), só leitura. Marcação: **CONFIRMADO** = 2 ou mais perfis; **UMA FONTE** = um só.
Contagens públicas vistas no dia; não verificadas por outro meio. Nada foi copiado: só a estrutura do pedido.

## CONFIRMADO
1. **"Comente/Digite PALAVRA para receber o link" + "SEGUE ANTES DE COMENTAR".** Dois perfis grandes de achadinhos (ofertinhadela, promochique_), com **cerca de 13 a 15 mil comentários e 13 a 14 mil curtidas** em um carrossel cada. A legenda pede "segue antes de comentar para receber corretamente / pra mensagem chegar sem erros".
   O comentário fixado de um deles explica: quem não segue pode não receber o link porque o Instagram barra as mensagens. Isto é o que eles afirmam; não testamos com a nossa conta.
2. **Canais de ofertas (WhatsApp/Telegram):** "Quer achadinhos todo dia? Entre no meu canal (é grátis)", "RECEBER OFERTAS ... COMENTE EU QUERO", "Fique por dentro das promoções! Não perca!", "entre no canal pelo link da bio... e não perca nenhuma oportunidade de **economizar**". A palavra "economizar" e "grátis" são comuns.
3. Palavra do comentário **curta e ligada ao tema** ("MÁQUINAS", "QUERO"); letras trocadas no pedido ("Com3nte", "l!nk") em alguns perfis, provavelmente para fugir de filtros. **Não usamos.**

## UMA FONTE
- Passo a passo na legenda do canal: "1. toca no link da bio 2. toca em Seguir 3. ative o sininho".
- Comentário fixado com "⚠️ Atenção" avisando sobre o seguir antes de comentar.

## O que isso muda para nós
- O pedido do dono ("Atenção, já segue o perfil para economizar") combina com o padrão dos perfis grandes. Variante testável: "segue o perfil ANTES de comentar pro link chegar certinho" (`VARIANTES_CTA` em `artes/carrossel.py`).
- A nossa resposta é manual (o dono responde a DM): quem não segue cai em "solicitações de mensagem". Vale conferir isso no celular dele antes de afirmar na imagem que "o link só chega para quem segue".
- Testar as duas variantes e comparar comentários e seguidores novos no Metricool (sem prometer que uma é melhor antes de medir).
