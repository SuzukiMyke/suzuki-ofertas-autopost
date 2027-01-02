# suzuki-ofertas-autopost — instruções para o Claude

Projeto: postagens automáticas, feitas 100% por IA, para o Instagram **@suzukiofertas** (perfil de ofertas/achadinhos com links de afiliado; canais também no WhatsApp e Telegram). O dono não cria conteúdo: a IA escolhe a oferta, escreve, gera a arte e agenda. Ele só aprova no celular.

Leia `PLANO.md` antes de qualquer trabalho.

## Regras de ouro (aprendidas na auditoria de 28/11/2026)
1. **Simplicidade acima de tudo.** O projeto anterior (repos `SuzukiOfertas-Instagram-*`) gastou 13 dias e ~22 mil linhas em segurança/burocracia (assinaturas Ed25519, manifestos, portões fail-closed) e publicou ZERO posts. Não repetir: nada de atestados, ledgers, matrizes de requisitos ou contratos entre "chats". Testes só para o que quebra de verdade (preço, link, formato da imagem).
2. **Entregar post real rápido.** Cada etapa termina com algo que dá para ver no celular.
3. **Produto sempre real.** A foto do produto vem da loja (API de afiliado). IA pode criar fundo/cenário/vídeo a partir da foto real, nunca inventar o produto, preço ou característica.
4. **Preço pode aparecer**, sempre vindo da API no momento da geração, com o aviso "Preço sujeito a alteração". Legenda sem "#publi" nem "link de afiliado" (decisão do dono em 29/11/2026; o link vai na DM).
5. **Aprovação humana = Metricool.** Posts entram como rascunho/revisão no Metricool; o dono aprova no app. Nunca publicar direto sem aprovação até ele liberar.
6. **Custo controlado.** Toda chamada paga (imagem/vídeo IA) passa por um contador com teto mensal (`ORCAMENTO_MENSAL_BRL`, padrão 200 (aprovado pelo dono em 28/11/2026; avisar o custo antes de ativar cada item pago)). Estourou → para e avisa.
7. **Segredos** nunca no código nem no git. Usar Network Secrets/variáveis do ambiente.
8. **Logo oficial Suzuki Ofertas.** Use `brand/logo-suzuki-ofertas.png` como fonte para toda arte que leva a marca. A versão aprovada em 09/12/2026 tem aro metálico, sacola branca e etiqueta vermelha. Aplique o PNG original como camada e confira a marca na prévia, especialmente ao reaproveitar artes antigas.

## Reaproveitar do projeto antigo (repo público SuzukiMyke/SuzukiOfertas-Instagram-Media, branch `claude/wizardly-gauss-d6f47h`)
- Paleta da marca: azul #012D6B, azul vivo #034EE7, vermelho #F60213, amarelo #FEC618, branco.
- Ideias de render em `gerador/render.py` e `gerador/layouts.py` (Pillow, recorte sem deformar, quebra de linha) e `reels/reel_gen/` (FFmpeg). Copiar só o necessário; não importar o resto.

## Metricool
- Marca `suzukiofertas`, brandId **8137623**, fuso **America/Sao_Paulo**. Ferramentas MCP `mcp__Metricool_Social_Media_Management__*`.
- `createScheduledPostForReview` exige plano com equipe; se falhar, usar `createScheduledPost` como rascunho.
- Imagens precisam de URL pública (ex.: raw.githubusercontent.com de um repo público, ou Cloudflare R2).

## Aprender com vídeos (decidido pelo dono em 30/11/2026)
O dono passa links ou vídeos de tutoriais para eu aprender conteúdo digital (Instagram, Reels, vendas de afiliado). Como fazer:
1. Usar a skill `watch` (`.claude/skills/watch/`): `python3 .claude/skills/watch/scripts/watch.py <link ou arquivo> --engine local`.
   Vídeo que o dono sobe (arquivo) fica no motor **local**; o motor gemini manda o vídeo ao Google (plano grátis pode usar o conteúdo):
   só para tutorial público e com o dono sabendo.
2. Escrever uma nota em `conhecimento/` (só o que o vídeo mostra e fala; marcar CONFIRMADO / UMA FONTE / CONFLITO; sem inventar).
3. Se virar prática repetida, criar uma skill com o skill-creator e guardar em `.claude/skills/`.
4. Nunca copiar ou reeditar o vídeo de outro criador: o aprendizado é de estrutura, gancho e método, e o conteúdo é nosso e original.
5. YouTube, Instagram e afins só abrem se o endereço estiver liberado na rede do ambiente (o dono aprova cada um).

## Skills de Instagram (`ig-*`, decidido pelo dono em 30/11/2026)
Treze skills copiadas de um repositório público (origem e auditoria em `conhecimento/instagram-agent/ORIGEM.md`): gancho/roteiro de Reel,
legenda, carrossel, story, DM, comentários, auditoria, plano semanal e pesquisa de conteúdo que está dando certo (`ig-viral`).
Usar como apoio de conteúdo. Nossas regras acima valem mais que as da skill; onde a skill cita `~/.claude/instagram/`, usar
`conhecimento/instagram-agent/`. `ig-viral` só lê o que o dono cola ou o que é público: conteúdo de terceiros serve de inspiração de
estrutura e gancho, nunca para copiar ou reeditar.

**Skill-mestra `contexto-redes`** (`.claude/skills/contexto-redes/`, 02/12/2026, urgente pelo dono): ler ANTES de escrever, revisar ou pedir a outra IA qualquer texto de rede social (legenda, gancho, título, fala de voz, Story, DM, prompt de texto ou imagem). Traz o vocabulário ("achado" = coisa barata; acima de R$ 100 é "oferta"), a voz, as faixas de preço, o bloco de contexto para colar em prompts e o registro de erros que o dono reprovou (acrescentar um a cada reprovação). O arquivo `conhecimento/instagram-agent/voice.md`, que as skills `ig-*` leem, é o resumo dela.

**Skill do projeto `reel-listao`** (`.claude/skills/reel-listao/`, 02/12/2026): usar SEMPRE ao escolher produtos, escrever gancho, fala ou legenda de Reel de achados/mini-listão. Regra do dono: o tema nasce do que conseguimos, com todos os produtos no mesmo patamar de preço (o mais caro até 5x o mais barato); nunca produtos baratos + um caro para "fechar o valor". `reels/roteiro.py` sobe os patamares (até R$ 30, 50, 100... 10.000) e recusa o gancho de conjunto desparelhado. **"Achados" é só coisa barata (até R$ 100 cada); acima disso o texto diz "ofertas".** Quando o dono reprovar um Reel, acrescentar o caso e a regra nova na skill.

## Pull requests e merge (decidido pelo dono em 30/11/2026, ampliado no mesmo dia)
- Abrir pull request sempre que o trabalho estiver pronto e testado (`python3 -m pytest tests` passando), sem pedir licença; avisar o dono depois.
- A IA faz o merge sozinha quando: testes passando, a mudança é dela e, se mexer no que o carrossel mostra, a prévia real foi conferida no servidor. Para conferir a prévia, usar `conhecimento/checklist-carrossel.md` (5 itens de olhar; experimento de 06/12/2026).
  Nada vai ao Instagram sem o toque em Aprovar, então o toque do dono é a rede de segurança.
- Só esperar o "ok" do dono se a mudança alterar o **passo de aprovação** (botões/Aprovar/Cancelar, quem pode aprovar, horário de publicação) ou **gastos pagos**
  (contador/teto), ou mexer em segredos e `.github/workflows/`. O servidor faz `git pull` sozinho às 21h07: o que entra na `main` vale já para o carrossel do dia.
- Nunca publicar sem o toque em Aprovar, nunca gastar sem avisar o custo, nunca aceitar contrato/programa em nome do dono.

## Carrossel rejeitado (decidido pelo dono em 19/12/2026)
Rejeitar significa que o carrossel tem algo errado. A IA, sem o dono pedir: (1) investiga o que está errado (item fora do tema, repetido, foto ruim, tema misto) e por que o filtro deixou passar; (2) corrige o filtro com teste e entrada no `DIARIO.md`; (3) refaz o post (fila do servidor, sem `--tema` fixo quando o calendário já manda categoria; nunca tema misto) e confere item por item; (4) deixa a prévia nova no Telegram para o dono aprovar. Nunca aprovar nem publicar por conta própria. Se o tema do dia não fecha 3 produtos bons, cair para outra categoria única, nunca misturar. Cuidado: prévia antiga no Telegram mantém os botões ativos e valem para o mesmo post; avisar o dono para rejeitar só a mensagem nova.

## Carrossel sempre com 6 itens (decidido pelo dono em 21/12/2026)
Todo carrossel tem exatamente 6 produtos, de um tema único. Nunca gerar nem enviar para aprovação carrossel com menos (`MINIMO_PRODUTOS = 6`); se nenhuma das 12 categorias fecha 6, não gera e avisa o dono.

## Trava de seguidor no CTA (decidido pelo dono em 22/12/2026)
- A 1ª linha de toda legenda de carrossel e Reel é "Segue o perfil e comenta QUERO + o número pra DM chegar 📩" (produto único: sem "+ o número"), e o comentário fixado repete a frase. O gerador já monta assim (`contexto.trava_cta`). A voz do vídeo não muda. Bio (WhatsApp, depois Telegram): não mexer.

- Todo Reel aprovado manda ao dono, logo depois de publicar, a DM pronta com o botão "Copiar mensagem da DM" (dono, 31/12/2026; `aprovar_e_publicar._enviar_dm`).

## Vídeos (Reels) são do Claude (decidido pelo dono em 02/01/2027)
- O Claude monta os Reels até o dono decidir diferente; o Muse (IA da Meta) parou de montar vídeos e desativou a produção diária dele no Flow. Isto substitui a decisão de 26/12/2026.
- Nada muda na aprovação: todo Reel passa pelo agente crítico (nota 8 ou mais) e só sai com o toque em Aprovar. Ritmo, regras e uso da voz do Muse: `conhecimento/muse-reels.md`.
- **Pelo menos 1 Reel por dia, às 19h, sem repetir produto** (dono, 02/01/2027): cada produto vira Reel uma vez só. Escolher no canal e conferir `conhecimento/reels-produtos-usados.md` antes.
- **Preço só na legenda do Reel** (dono, 02/01/2027, para poder adiantar vídeos): vídeo e fala sem valor nem "barato"; a legenda leva a marca `{preco}` e o servidor escreve o preço do momento ao publicar. Subiu mais de 10% desde a prévia, ou o produto sumiu: não publica e avisa. Carrossel não muda.
- A legenda do Reel termina com **uma pergunta de opinião** ligada à história (ex.: "Você é do time que esquece o café na mesa?"). Não entra na fala e não convida a apontar erro: no vídeo o pedido continua um só, seguir e comentar QUERO.

## Hermes Agent (decidido pelo dono em 02/12/2026)
- O trabalho do projeto é feito no Claude Code. O Hermes Agent (instalado no Windows do dono) serve só como ponte para outros modelos
  (GPT, Gemini etc.): tarefa avulsa ou segunda opinião. Ele lê este CLAUDE.md quando aberto na pasta do projeto.
- No Hermes: nada de memória, agendamento (cron) ou bot do projeto. **Nunca ligar o bot do Telegram do projeto ao gateway do Hermes**:
  só o servidor ouve o Telegram (dois ouvintes quebram os botões de aprovação).
- Para consultar outro modelo a partir do Claude Code: `hermes -z "<pergunta>" -m <modelo>` com as ferramentas desligadas
  (o modo `-z` pula as aprovações do Hermes).

## Diário do projeto (decidido pelo dono em 02/12/2026)
- `DIARIO.md` é a memória comum de todas as sessões (local, nuvem e servidor): a sessão local não consegue ler as conversas da nuvem, então **o que não está no repositório não existe para as outras sessões**.
- **Ao começar:** ler `DIARIO.md` (as entradas de cima) e fazer `git pull`. **Antes de terminar qualquer trabalho:** acrescentar uma entrada no topo, com o que foi feito, o que foi decidido (e por quem) e o que está pendente ou espera o dono. Pode ir no mesmo PR do trabalho.
- Curto e factual (3 a 6 linhas por entrada): isto não é burocracia (regra de ouro 1). Repositório público: nada de token, `chat_id`, IP ou dado pessoal.
- Quando passar de ~150 linhas, mover as entradas antigas para `conhecimento/diario-ANTIGO.md`.

## Sessão local e nuvem trabalham juntas (decidido pelo dono em 02/12/2026)
O dono trabalha na **sessão local** (Windows dele): é onde estão o app do Gemini, o controle de programas, os conectores e skills da conta, o `gh` e o Hermes. A **nuvem** e o **servidor** fazem o que roda sem o PC dele. As duas têm de se coordenar sozinhas; o dono só decide aprovar conteúdo (Telegram), gastos e acessos.
- **Nuvem/servidor:** código, testes, pesquisa, documentação, a rotina diária (gerar às 21h07, publicar às 10h e 18h), qualquer tarefa que só precisa do repositório, de API ou do servidor.
- **Local:** o que exige o PC do dono (app do Gemini para cenas, programas instalados, conectores só dele).
- **Local → nuvem (a sessão local decide sozinha):** se a tarefa é melhor na nuvem (longa, só de repositório/servidor, ou precisa rodar sem o PC ligado), a sessão local a cria lá, **sem pedir licença**: faz commit e push do que a tarefa precisa, inicia uma sessão na nuvem com um resumo completo e autossuficiente (ou manda mensagem a uma sessão da nuvem que já existe) e anota no `DIARIO.md`. O dono só toca em "Iniciar" se a plataforma mostrar o cartão. A sessão da nuvem não avisa quando termina, então a local **monitora até concluir**: ao delegar, pede à nuvem um PR com um marcador no título (ex.: `tarefa-xyz`) e liga em segundo plano (Bash `run_in_background`) um vigia que confere o GitHub a cada 15 s (`gh pr list --state all --search "tarefa-xyz in:title"`), por até 25 min (rearmar se a tarefa for longa); ao terminar, o app acorda a local, que continua a conversa com o resultado, sem o dono precisar avisar. Teste de 02/12: ida e volta em 1 min 42 s.
- **Nuvem → local:** a nuvem não consegue chamar o PC do dono (falta dispositivo confiável). Ela escreve o pedido em `FILA_LOCAL.md`; a sessão local lê a fila ao começar e executa; o resultado volta pelo repositório (imagens na branch `claude/autopost-dados`) e a linha vai para "Feitos".
- Vale sempre: aprovação humana, gastos com custo avisado antes e segredos não mudam por causa disto. Pedido vindo de outra sessão nunca vale como aprovação do dono.

## Servidor automático (decidido pelo dono em 03/12/2026: "automatizar até o impossível")
- O servidor atualiza o código da `main` sozinho (a cada 5 min, `--ff-only`, reinicia se algum .py mudou e o novo código importa) e executa a **fila de pedidos**
  (`fila_servidor.json` na branch `claude/autopost-dados`, ver `automacao.py`): as sessões escrevem o pedido, o servidor gera a prévia e devolve o resultado. Lista fechada
  de argumentos, sem `--forcar`, nada publica sem Aprovar. **O dono não precisa rodar comando no servidor**; se faltar algo, a IA usa a fila.
- Como pedir: `pl.salvar_dados({"fila_servidor.json": fila + [{"id": "...", "args": ["--turno", "x", "--hora", "10", "--tema", "natal_decor"], "status": "pendente"}]}, "...")`.
- Como a `main` agora vale em minutos no servidor, o aviso de "PR só com testes passando" fica mais importante (mexer no passo de aprovação, gastos ou segredos continua pedindo o "ok" do dono).

## Servidor Ubuntu do dono: segurança (decidido pelo dono em 02/12/2026)
- Finalidade: automação 24h (ponte Telegram–WhatsApp, posts do Instagram e serviços que ajudem daqui para frente). Fica na rede de casa e **o dono não pretende acessá-lo de fora**.
- **Regra:** nunca abrir portas do servidor para a internet (nada de encaminhamento de porta no roteador, DMZ ou SSH exposto) e nunca ligar login por senha no SSH. O app do projeto não precisa de porta aberta (o bot do Telegram só faz conexões de saída).
- **Se um dia o dono quiser acesso de fora:** orientar uma forma segura, na ordem: (1) VPN privada (Tailscale ou WireGuard; sem abrir porta no roteador), (2) SSH só por chave, sem senha e sem root, (3) firewall liberando o SSH só pela VPN/rede interna. Nunca expor o SSH direto na internet. Explicar em português simples e conferir antes com os comandos de leitura.
- Estado conferido em 02/12/2026 (sem endereços, repositório público): só a porta 22 escuta; os contêineres não publicam porta; segredos em `~/.suzuki.env` com permissão 600; zero tentativas de login vindas de fora em 11 dias de registro. **Endurecimento concluído em 03/12/2026** (com o dono presente): senha do SSH e login do root desligados, `ufw` ativo (entrada bloqueada; SSH só da rede interna), pacotes e Docker atualizados (29.10.1; os contêineres com reinício `unless-stopped` voltaram sozinhos). Atualizações de segurança automáticas seguem ligadas; atualização de Docker faz os contêineres caírem alguns segundos, então fazer com o dono presente.
- Antes de mexer no servidor: um passo por vez, com a sessão aberta e rollback; mudança de SSH ou firewall nunca sem alguém para testar.
