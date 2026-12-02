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

## Reaproveitar do projeto antigo (repo público SuzukiMyke/SuzukiOfertas-Instagram-Media, branch `claude/wizardly-gauss-d6f47h`)
- `brand/logo-suzuki-ofertas.png` e paleta (`brand/identidade-visual.md`): azul #012D6B, azul vivo #034EE7, vermelho #F60213, amarelo #FEC618, branco.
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

## Onde cada tarefa roda e quem decide (decidido pelo dono em 02/12/2026)
- **Servidor 24h do dono = produção** (`servidor.py`): gera às 21h07, pede aprovação no Telegram e publica pela API da Meta. Mudança de código só vale lá depois de ir para a `main` e de o servidor atualizar (ver `README.md`, "Como operar").
- **Sessão na nuvem = padrão** para tudo que é repositório: código, testes, artes em HTML/CSS (Chromium e Playwright já vêm instalados), pesquisa, documentação.
- **Sessão local = só quando a tarefa precisa do computador do dono**: navegador com login dele, app do Gemini, programa que exige Claude instalado no PC. A sessão de planejamento abre a sessão certa (o dono apenas toca em "Iniciar" no cartão, quando a plataforma pedir). Não mover para o local o que roda bem na nuvem ou no servidor.
- **O dono decide só duas coisas:** (1) aprovar ou não o conteúdo, pelo Telegram; (2) gastos novos e acessos/senhas (sempre pelo formulário seguro ou variável de ambiente, nunca no chat). **Todo o resto é decisão do Claude** (estrutura, ferramentas, formato, ordem do trabalho): decidir, registrar aqui e seguir, sem perguntar.
- Não criar conta nova nem serviço novo se o GitHub e o servidor atuais resolvem (ex.: nada de Google Drive: imagens e estado já ficam na branch `claude/autopost-dados`).

## Música em Reels (decidido pelo dono em 02/12/2026)
- Nenhum Reel usa música sem o dono saber qual é. Antes de usar qualquer faixa (licenciada pela Audio API do Instagram ou trilha livre de direitos), consultar o dono **no Telegram**: nome, artista, origem/licença, trecho ou link para ouvir, com botões Aprovar / Trocar. Só usar depois do toque em Aprovar.
- Ordem de tentativa: (1) áudio licenciado anexado na criação do Reel pela Audio API (não dá para trocar o áudio depois de publicado); (2) trilha livre de direitos, com licença que permita uso comercial e a fonte registrada; (3) sem música. Nunca música com direitos autorais.
- Reel só com fotos e texto animado é aceito, desde que o design seja muito bom.
