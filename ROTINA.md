# Rotina diária (no servidor 24h do dono; ele só aprova no Telegram)

Fuso: America/Sao_Paulo. Post do Instagram às **12h**, publicado pela API da Meta (@suzukiofertas) depois do OK do dono.
Estado e imagens ficam na branch pública `claude/autopost-dados` (nunca dado pessoal ali).

## Quem faz o quê
O **servidor 24h do dono** (`servidor.py`, serviço `suzuki-autopost`) faz tudo: ouve os botões do Telegram na hora, publica no minuto
marcado o que estiver **aprovado**, e todo dia às 21h07 gera o carrossel (`postar_carrossel.py`) e manda a prévia ao dono.
Sessões agendadas do Claude **não** servem para isso (não gravam na branch de dados: erro 403). GitHub Actions e cron-job.org ficam
desligados, de reserva (só um lugar pode ouvir o Telegram).

## Regras da arte (modelo 'original', artes/original.py)
- **Foto com cenário** (a da loja já traz ambiente): usa a foto ORIGINAL inteira, sem recorte e sem trocar o fundo, só com a
  etiqueta de preço (e desconto) e o logo pequeno. Feed em 4:5 (1080x1350); story/reels em 9:16 (1080x1920).
- **Foto de fundo liso** (estúdio): precisa de cenário por IA (a validar; custo a aprovar). Enquanto isso, essas ofertas ficam de fora.
- O modelo 'destaque' (produto recortado, estilo panfleto) está **aposentado**: o dono achou que piorava a imagem.
- Sem "Comente QUERO" na imagem do carrossel, só no último slide. Sem `#publi`. Preço da API com "Preço sujeito a alteração" na legenda.
- Qualidade: foto com no mínimo 700 px, com cenário; o **dono confere a prévia** antes de aprovar.

## Regras
- Tolerância de preço: 5%. Acima disso refaz (ou cancela se deixou de ser oferta ou saiu do ar). Depois de publicado, ninguém mexe.
- Custo zero: nada de IA paga aqui sem o dono aprovar o custo antes.
- Canal do Telegram: por enquanto só o de teste `@SuzukiLab`.

## Edição de uma oferta avulsa para o Instagram

Para escolher um produto do canal, preparar a capa no Canva e montar o Reel com voz e legendas no CapCut, consulte o [fluxo com o exemplo da omeleteira Mondial](conhecimento/2026-12-09-do-telegram-ao-reel.md).

## Testes manuais
- `gerar.yml` com a opção `agora` marcada: publica assim que o dono aprovar (cuidado: publica de verdade).
- Rodar localmente: `python3 postar_dia.py --prever` (só gera a arte para olhar) e `python3 -m pytest tests`.
