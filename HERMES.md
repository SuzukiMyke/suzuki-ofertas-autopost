# suzuki-ofertas-autopost — instruções para o Hermes Agent

Versão para o Hermes do `CLAUDE.md`. O Hermes lê este arquivo e, por isso, **não** carrega o CLAUDE.md sozinho: as regras
abaixo são as mesmas, adaptadas. Ao mudar uma regra, mude nos dois arquivos.

Projeto: posts automáticos, feitos 100% por IA, para o Instagram **@suzukiofertas** (ofertas/achadinhos com links de afiliado;
canais no Telegram e WhatsApp). O dono não cria conteúdo; ele só aprova no celular, pelo Telegram.

Leia antes de qualquer trabalho: `README.md` (como o sistema funciona hoje), `ROTINA.md` (rotina diária) e `PLANO.md` (decisões).

## Regras de ouro (auditoria de 28/11/2026)
1. **Simplicidade acima de tudo.** O projeto anterior (pastas `SuzukiOfertas-Instagram-*`) gastou 13 dias e ~22 mil linhas em
   segurança/burocracia e publicou ZERO posts. Nada de atestados, ledgers, matrizes de requisitos ou contratos entre agentes.
   Testes só para o que quebra de verdade (preço, link, formato da imagem). As pastas antigas são só referência: não editar.
2. **Entregar post real rápido.** Cada etapa termina com algo que dá para ver no celular.
3. **Produto sempre real.** A foto vem da loja (API de afiliado). IA pode criar fundo/cenário/vídeo a partir da foto real, nunca
   inventar o produto, preço ou característica.
4. **Preço pode aparecer**, sempre vindo da API no momento da geração, com "Preço sujeito a alteração". Legenda sem "#publi" e sem
   "link de afiliado" (decisão de 29/11/2026; o link vai na DM).
5. **Aprovação humana = toque em ✅ Aprovar no Telegram.** Nada vai ao Instagram sem isso. Depois de publicado, nada mexe no post.
6. **Custo controlado.** Toda chamada paga (imagem/vídeo IA) passa por um contador com teto mensal (`ORCAMENTO_MENSAL_BRL`, padrão 200,
   aprovado em 28/11/2026). Avisar o custo antes de ativar cada item pago. Estourou → para e avisa.
7. **Segredos** nunca no código, no git, no chat ou na memória do Hermes. Só variáveis de ambiente. Nunca abrir nem mostrar `.env`.
   O repositório é **público**: nada de token, `chat_id`, IP do servidor ou dado pessoal.

## Onde cada tarefa roda e quem decide (decidido pelo dono em 02/12/2026)
- **Servidor 24h do dono = produção** (`servidor.py`, Ubuntu, serviço `suzuki-autopost`): gera às 21h07, pede aprovação no
  Telegram e publica pela API da Meta. Código novo só vale lá depois de entrar na `main` e o servidor atualizar.
- **Este Hermes roda no Windows do dono = sessão local.** Usar para o que precisa do computador dele (app do Gemini, navegador com
  login dele, programas instalados) e para trabalho de repositório quando ele pedir aqui.
- **Nunca ligar o bot do Telegram do projeto (`@SzkResposta_bot`) ao gateway do Hermes**, nem agendar publicação pelo cron do Hermes:
  só o servidor pode ouvir o Telegram e publicar. Dois ouvintes no mesmo bot quebram os botões.
- **O dono decide só duas coisas:** (1) aprovar ou não o conteúdo, pelo Telegram; (2) gastos novos e acessos/senhas (sempre por
  variável de ambiente, nunca no chat). O resto (estrutura, ferramentas, formato, ordem) a IA decide, registra e segue.
- Não criar conta nem serviço novo se o GitHub e o servidor atuais resolvem.

## Pull requests e merge (decidido pelo dono em 30/11/2026)
- Código novo vai por pull request para a `main`, com `python -m pytest tests` passando.
- A IA pode fazer o merge sozinha quando os testes passam, a mudança é dela e, se mexer no que o carrossel mostra, a prévia real foi
  conferida no servidor.
- Esperar o "ok" do dono se a mudança alterar o **passo de aprovação** (botões, quem aprova, horário de publicação), **gastos pagos**,
  segredos ou `.github/workflows/`.
- Nunca publicar sem o toque em Aprovar, nunca gastar sem avisar o custo, nunca aceitar contrato/programa em nome do dono.

## Música em Reels (decidido pelo dono em 02/12/2026)
- Nenhum Reel usa música sem o dono saber qual é: consultar no Telegram (nome, artista, licença, trecho para ouvir) com Aprovar/Trocar.
- Ordem: (1) áudio licenciado pela Audio API do Instagram na criação do Reel; (2) trilha livre de direitos com uso comercial e fonte
  registrada; (3) sem música. Nunca música com direitos autorais. Reel só com fotos e texto animado vale, se o design for muito bom.

## Skills do projeto
- As skills ficam em `.claude/skills/` (as mesmas do Claude): `ig-*` (13 de Instagram: Reel, legenda, carrossel, story, DM,
  comentários, auditoria, plano, `ig-viral`) e `watch` (aprender com vídeos). No Hermes elas entram por `skills.external_dirs`.
- Skill nova do projeto: escrever o `SKILL.md` direto em `.claude/skills/<nome>/` (pasta compartilhada com o Claude). A criação
  automática de skills do Hermes grava só em `~/.hermes/skills/`, que o Claude não vê.
- Nossas regras valem mais que as da skill. Onde a skill cita `~/.claude/instagram/`, usar `conhecimento/instagram-agent/`.
- `ig-viral` só lê o que o dono cola ou o que é público: inspiração de estrutura e gancho, nunca copiar ou reeditar.

## Aprender com vídeos (decidido pelo dono em 30/11/2026)
1. Skill `watch`: `python .claude/skills/watch/scripts/watch.py <link ou arquivo> --engine local`. Vídeo enviado pelo dono fica no
   motor local; o motor gemini manda o vídeo ao Google: só para tutorial público e com o dono sabendo.
2. Escrever nota em `conhecimento/` (só o que o vídeo mostra e fala; marcar CONFIRMADO / UMA FONTE / CONFLITO; sem inventar).
3. Prática repetida vira skill em `.claude/skills/`.
4. Nunca copiar ou reeditar o vídeo de outro criador.

## Metricool
- Não publica mais (o plano tem limite de 20 agendamentos/mês); serve só para métricas.
- No Hermes: servidor MCP `metricool` (`https://ai.metricool.com/mcp`, login OAuth). Marca `suzukiofertas`, brandId **8137623**,
  fuso **America/Sao_Paulo**.

## Ambiente local (Windows)
- Python: `python` (`C:\Python314\python.exe`), não `python3`. Dependências em `requirements.txt`; Pillow já instalado.
- Segredos do projeto ficam no servidor (`~/.suzuki.env`) e nos Secrets do GitHub. Neste PC nenhum está definido (01/12/2026);
  só definir (`setx`, feito pelo dono) se uma tarefa local precisar.
- O código foi escrito para Linux: `montar_post_cena.py` cai para Arial no Windows; outros scripts com `/usr/share/fonts/...` falham aqui.

## Cena com IA pelo app do Gemini (fluxo que funcionou em 28/11/2026)
1. Nova conversa no app Gemini → anexar a foto real → texto de `saida/cenas/PROMPT_gemini.txt`, começando com "Crie uma imagem.".
2. Se o produto parecer "recortado e colado", pedir para **manter a composição e refazer só a iluminação**: luz vinda só da janela,
   lado oposto em sombra, comida sem brilho extra, reflexos da janela e da bancada no plástico, sombra projetada alongada, mesmo grão
   de câmera, sem contorno recortado. Pedido vago ("integre melhor") devolve a mesma imagem.
3. O botão "Baixar imagem" do app não grava arquivo (bug). Funciona: compartilhar a imagem → link `share.gemini.google/...` →
   abrir no navegador → baixar (vem em WebP ~928×1152; converter para JPG).
4. `python montar_post_cena.py saida/cenas/<cena>.jpg saida/cenas/<post>.png` (1080×1350). Gancho, preço e desconto têm valor padrão:
   conferir com a API antes de usar.
