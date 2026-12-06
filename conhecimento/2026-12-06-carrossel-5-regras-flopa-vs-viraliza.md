# Carrossel "que flopa vs que viraliza" (gravação de tela do dono, 06/12/2026)

Fonte: gravação de tela de 18 s de um carrossel de 7 slides de um criador de marketing, feita pelo dono (sem áudio; lido pelos quadros). **UMA FONTE.**
Os números de curtidas na tela (620 curtidas, 691 compartilhamentos) são do post e não foram verificados por nós. O último slide fala em montar o carrossel com o Claude e pede para seguir o criador.

## As 5 regras do carrossel (cada slide: "Errado" x "Certo")
1. **Ordem de leitura:** seguir a ordem natural, da esquerda para a direita e de cima para baixo. Título primeiro, depois o apoio. (Errado: título embaixo ou fora do lugar.)
2. **Formato vertical 4:5 (1080x1350):** ocupa mais tela no celular, "mais tela, mais atenção". (Errado: quadrado 1080x1080 ou deitado.)
3. **Contraste:** cores fortes e fáceis de ler; o slide mostra uma taxa de contraste de 18,9:1 como exemplo de "ótimo". (Errado: texto cinza em fundo escuro, some em tela pequena ou com brilho baixo.)
4. **Estrutura com função por slide:** cada slide tem um papel. Slide 1 para o scroll (gancho), 2 e 3 despertam interesse com exemplo, 4 e 5 seguram a atenção com diagrama, 6 a 9 informação prática, 10 chamada simples (CTA). (Errado: gancho fraco, informação solta, vender antes de ajudar.)
5. **Imagem integrada:** a imagem do produto com o mesmo fundo, luz e sombra, para parecer profissional. (Errado: imagem "chapada" e colada, com fundo diferente e sem sombra.)

A legenda do post resume: "se a pessoa não para no primeiro slide, ninguém vê; quase sempre o problema é de design, não de assunto".

## Estrutura do próprio carrossel (como ele prende)
- Capa com contraste forte de ideias ("flopa" em cinza, "viraliza" em preto) e "as 5 regras".
- Cada slide repete o mesmo molde (Errado em cima, Certo embaixo) com um exemplo visual. O leitor compara e entende em 2 segundos.
- Último slide: convite para seguir.

## Comparação com o nosso carrossel
- **Formato:** já usamos 1080x1350 (4:5). ✔️ (`artes/carrossel.py`)
- **Imagem integrada:** nosso carrossel já coloca a foto real do produto sobre fundo próprio; vale conferir luz e sombra nas prévias (regra 5). *Para testar.*
- **Contraste:** conferir texto e preço nas prévias no celular, com brilho baixo.
- **Função por slide:** hoje temos capa + produtos + fecho; falta explicitar um "slide de apoio" entre a capa e os produtos? *Ideia a testar, sem mudar nada agora.*

## O que PODERIA mudar no projeto (proposta, nada aplicado)
- Usar as 5 regras como **checklist de conferência** da prévia do carrossel no Telegram (formato, contraste, ordem de leitura, função por slide, imagem integrada).
- Para o conteúdo: o molde "Errado x Certo" é um formato de carrossel educativo que daria um post "como escolher X" com produtos reais, sem prometer resultado.
