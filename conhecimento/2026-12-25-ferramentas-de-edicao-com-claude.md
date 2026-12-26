# Ferramentas de edição de vídeo com Claude (Reel de 66 s, estudado em 25/12/2026)

Uma fonte só: um Reel que lista "10 plugins" e troca o guia por um comentário. Nada foi instalado nem testado.
Os recursos descritos são o que o vídeo afirma.

## O que ele lista
Video Use (corta erros e pausas), yt-dlp (baixa vídeo de referência), Reverse Engineer (copia cortes e ritmo para uma skill),
Add Zooms (zoom na palavra enfatizada), B-roll Finder (imagem de apoio na hora da fala), Remotion (animação por código),
GL Transitions ("mais de 125 transições"), Color Grade AI (mesma cor em todos os clipes), Suggest Sound Effects (efeito sonoro
no momento certo), Audacity MCP (tira ruído). O texto do autor agrupa vários e fala em "10 ferramentas", não só plugins.

## O que serve para os nossos Reels (ideias, não decisões)
- **Som em cada virada de cena.** Próprio, sem música de terceiros. O rascunho `reels/convite.py` já faz um "pop".
- **Zoom ou destaque no preço na hora em que a voz o fala.**
- **Transições variadas** entre produtos: o FFmpeg que já usamos tem mais de 50 no filtro `xfade` (hoje usamos só `fade`), sem instalar nada.
- **Formato da própria lista:** número e nome no alto, um objeto animado por item, legenda embaixo com a palavra destacada.

## O que não serve agora
- Cortar erros de gravação, tirar ruído e igualar cor: não gravamos ninguém; usamos foto da loja e voz sintética.
- "Copiar o estilo de qualquer pessoa": fora da nossa regra. Só estrutura e ritmo, nunca copiar ou reeditar vídeo alheio.

## Conferido por fora
- Video Use existe ([browser-use/video-use](https://github.com/browser-use/video-use), MIT segundo a busca), mas depende de chave da
  ElevenLabs para transcrever (pode ter custo). Os outros nomes não foram conferidos.
- Antes de instalar qualquer plugin de terceiros: ler o código e a licença.
- Remotion já apareceu em outras notas; a decisão do dono continua "ainda não".
