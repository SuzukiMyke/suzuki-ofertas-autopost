# Prompts para gerar a capa do carrossel (Codex ou outro gerador de imagem)

Criado em 07/12/2026, a pedido do dono, que não gostou da capa atual (carrinho sobre fundo azul + "Ofertas que valem o clique"): "monte alguma coisa nova, me mande um prompt, vou pedir para o codex gerar algo".
Base: `contexto-redes` (paleta, vocabulário, honestidade) e o estilo de arte que o dono aprovou em 04/12/2026 (fundo azul-marinho com listras de luz, logo no topo, pessoa sorrindo olhando o celular, título em letras 3D brilhantes, faixa amarela "pincelada").
Use a **logo oficial de 09/12/2026** em `brand/logo-suzuki-ofertas.png` (aro metálico, sacola branca e etiqueta vermelha). Ao gerar ou reaproveitar um fundo, reserve espaço para a marca e aplique o PNG original na montagem final. Confira a logo na prévia. Regra do projeto: **a capa não leva número de produtos** (dono, 06 e 07/12/2026).

## Como usar o resultado
1. Escolher a melhor variação e salvar em `brand/capas/` (ex.: `capa-nova-1.jpg`, 1080x1350).
2. Pedir à IA do projeto para ligar no carrossel (`fundos`/`capa_pronta` em `postar_carrossel.py`) e gerar a prévia no Telegram. Capa pronta = arte inteira (prompt A); só fundo = o código escreve a frase com a fonte Anton (prompt B).
3. Se um prompt gerar erro de texto na imagem (letra trocada), usar o prompt B: o texto é do código, sempre certo.
4. Acrescentar aqui, em 1 linha, o que o dono aprovou ou reprovou.

## Prompt A: capa inteira (recomendado)

```text
Crie a CAPA de um carrossel de Instagram, formato vertical 4:5 (1080x1350 px), para o perfil @suzukiofertas, que divulga ofertas e achadinhos de lojas online para brasileiros.

ESTILO: promoção com acabamento de designer, energia alta e limpa. Fundo azul-marinho (#012D6B) com listras diagonais de luz em azul vivo (#034EE7) e vermelho (#F60213), com brilho e profundidade. Paleta fechada: azul-marinho #012D6B, azul vivo #034EE7, vermelho #F60213, amarelo #FEC618 e branco. Nada fora dessa paleta.

COMPOSIÇÃO (de cima para baixo):
1. No topo, reserve espaço centralizado para inserir o PNG oficial depois da geração. Entregue essa área livre de símbolos e texto.
2. No centro, o TÍTULO em letras grossas, em caixa alta, estilo 3D brilhante com contorno e sombra, branco com detalhes em amarelo, em até 3 linhas: "OFERTAS QUE" / "VALEM O" / "CLIQUE". Legível mesmo no celular com brilho baixo.
3. Atrás ou ao lado do título, uma pessoa sorrindo olhando para o celular (foto realista, pessoa comum, brasileira, roupas casuais), cortada na cintura, em um dos cantos, sem tapar o título. Mão segurando o celular com a tela mostrando um carrinho de compras e etiquetas de desconto em forma de ícones (sem texto legível na tela).
4. Elementos de oferta flutuando ao redor, em 3D: etiquetas de preço vermelhas, um carrinho de compras, sacolas, estrelinhas e confete dourado. Sem números nem textos nas etiquetas.
5. Na parte de baixo, uma faixa amarela "pincelada" com o texto "ARRASTE PARA VER" e três setas ( > > > ) em azul-marinho.

REGRAS:
- Texto EXATO, sem erro de ortografia: "OFERTAS QUE VALEM O CLIQUE" e "ARRASTE PARA VER". Nenhum outro texto, número, preço, @, selo "melhor" ou marca d'água.
- Não escrever nenhuma marca de loja (Shopee, Amazon, Mercado Livre) nem logos de terceiros.
- Não invente produtos: use só ícones genéricos (carrinho, sacola, etiqueta).
- Deixe uma margem de segurança de 60 px nas bordas, sem texto encostando.
- Gere 3 variações diferentes de composição (pessoa à esquerda, à direita e sem pessoa, só objetos 3D).
```

## Prompt B: só o fundo, sem texto

```text
Crie um FUNDO para capa de carrossel de Instagram, vertical 4:5 (1080x1350 px), com estilo de promoção premium. Fundo azul-marinho (#012D6B) com listras diagonais de luz em azul vivo (#034EE7) e vermelho (#F60213), brilho suave e profundidade, e objetos 3D flutuando só nas laterais e na parte de baixo (carrinho de compras, sacolas, etiquetas de preço vermelhas sem texto, estrelinhas, confete dourado #FEC618).

OBRIGATÓRIO: sem nenhum texto, letra, número, selo, logotipo ou marca d'água em lugar nenhum. Deixe o TERÇO SUPERIOR e o centro LIMPOS e escuros (azul-marinho liso com brilho leve), porque ali entrará um título depois. Gere 3 variações com composições diferentes. Paleta só: azul-marinho, azul vivo, vermelho, amarelo e branco.
```

## Variar a frase da capa
O título do carrossel alterna por dia (`TITULOS` em `postar_carrossel.py`): "Ofertas que valem o clique", "Achadinhos com preço bom hoje", "Qual desses achados você levaria?" etc. Para uma capa pronta com uma frase fixa, trocar o texto exato do prompt A. Palavras proibidas na arte: "melhor/melhores", "grátis", "só hoje", números de produtos, preços.
