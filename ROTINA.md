# Rotina diária (100% no GitHub Actions; o dono só aprova no Telegram)

Fuso: America/Sao_Paulo. Post do Instagram às **12h**, publicado pela API da Meta (@suzukiofertas) depois do OK do dono.
Estado e imagens ficam na branch pública `claude/autopost-dados` (nunca dado pessoal ali).
Nada roda em sessão do Claude: sessões agendadas não conseguem gravar na branch de dados (erro 403 do proxy git).

## Os três workflows (`.github/workflows/`), todos disparados pelo cron-job.org
| Workflow | Quando | O que faz |
|---|---|---|
| `gerar.yml` | todo dia ~21h07 | `postar_dia.py`: escolhe a oferta, gera a arte (foto original + preço) e a legenda, guarda e manda a **prévia** ao dono (✅ Aprovar / ❌ Cancelar) |
| `conferir.yml` | todo dia 11h30 | `verificar_preco.py`: confere o preço (tolerância 5%), manda a "cola" ao dono e posta no canal; refaz (nova aprovação) ou cancela se mudou demais |
| `publicar.yml` | a cada 5 min | `aprovar_e_publicar.py`: registra os toques e publica o que está **aprovado** e na hora |

Disparo: `POST https://api.github.com/repos/SuzukiMyke/suzuki-ofertas-autopost/actions/workflows/<arquivo>/dispatches`
com corpo `{"ref":"main"}`. Segredos (Settings > Secrets > Actions): TELEGRAM_BOT_TOKEN, TELEGRAM_DONO_CHAT_ID,
INSTAGRAM_TOKEN, INSTAGRAM_USER_ID, SHOPEE_APP_ID, SHOPEE_SECRET.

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

## Testes manuais
- `gerar.yml` com a opção `agora` marcada: publica assim que o dono aprovar (cuidado: publica de verdade).
- Rodar localmente: `python3 postar_dia.py --prever` (só gera a arte para olhar) e `python3 -m pytest tests`.
