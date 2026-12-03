# Diário do projeto

Cada sessão (local, nuvem ou servidor) lê este arquivo ao começar e, antes de terminar, escreve uma entrada **no topo** (a mais nova primeiro).
Regras e formato em `CLAUDE.md` ("Diário"). Repositório público: nada de token, chat_id, IP ou dado pessoal aqui.

Formato de cada entrada (poucas linhas, sem enfeite):

```
## AAAA-MM-DD · quem (local/nuvem/servidor + assunto)
- **02/12 (nuvem) — Amazon Creators API (`amazon-creators`).** Pedido da sessão "cena de uso", feito porque é só código e custo zero. `ofertas/amazon.py` pela doc oficial (token LwA `api.amazon.com`, versão 3.1 inclui BR; `POST creatorsapi.amazon/catalog/v1/searchItems`; marketplace `www.amazon.com.br`; 1 req/s). Entra em `_outras_fontes` junto de canal/Awin. **Desligada** sem `AMAZON_CREATORS_CREDENTIAL_ID/SECRET`, `AMAZON_CREATORS_VERSION` (padrão 3.1) e `AMAZON_PARTNER_TAG` (lista vazia, nada muda). Liberei `affiliate-program.amazon.com` na rede da nuvem (dono aprovou no app). **Pendente:** dono gravar as chaves só no servidor; depois, prévia real com produtos da Amazon. Campo do título (`itemInfo.title.displayValue`) é o padrão da PA-API; conferir na primeira resposta real.
- Feito: ...
- Decidido (e por quem): ...
- Pendente / quem precisa agir: ...
```

---

## 2026-12-03 · local (automação do servidor funcionando de ponta a ponta)
- Feito: o servidor carregou o código novo (pull + restart pelo SSH do PC do dono, que a IA pode usar: `ssh suzuki@<IP da rede de casa>` com chave; `sudo -n systemctl restart` funciona sem senha, `journalctl` não: usar `systemctl status suzuki-autopost -n 25`). A fila funcionou sozinha: o pedido da decoração (16 produtos) foi executado em ~3,5 min, a prévia foi ao Telegram e o dono aprovou. **Hoje: 10h = decoração de Natal (aprovada); 18h = carrossel de presentes até R$ 100 (aprovado antes; horário movido).**
- Decidido (dono, 03/12): quando a IA precisar de algo no servidor, usa a fila ou o SSH; o dono não roda comando.
- Pendente: nada do dono. A IA confere o resultado da fila lendo `fila_servidor.json` na branch de dados.

## 2026-12-03 · local (automação do servidor: fila de pedidos e atualização sozinha)
- Feito: pedido do dono "automatizar até o impossível". `automacao.py` + `servidor.py`: (1) **fila de pedidos**: sessões local/nuvem escrevem em `fila_servidor.json` (branch de dados) e o servidor executa 1 pedido por minuto; só gera prévia de carrossel (`postar_carrossel.py`) com argumentos de lista fechada (`--turno`, `--hora`, `--tema`, `--produtos`; **sem `--forcar`**, sem comando livre); resultado volta no mesmo arquivo; erro avisa o dono no Telegram; nada é publicado sem Aprovar. (2) **atualização sozinha**: a cada 5 min o servidor faz `git fetch`/`pull --ff-only` da `main` e, se algum .py mudou e o código novo importa, reinicia o próprio processo (se não importar, avisa e segue com o antigo). 3 testes novos. Sem porta aberta (só conexões de saída).
- Decidido (dono, 03/12): automatizar o máximo; quando precisar de comando no servidor, a IA usa a fila (ou o terminal SSH que ele deixa aberto), não o dono.
- Pendente: o servidor precisa carregar este código UMA vez (git pull + restart do serviço); depois disso, tudo que entrar na `main` chega sozinho e os pedidos da fila rodam sozinhos. Primeiro pedido: decoração de Natal às 10h (`--turno decoracao --hora 10 --tema natal_decor`); o carrossel aprovado já foi movido para as 18h.

## 2026-12-03 · local (cores da frase da capa: creme e dourado)
- Feito: o dono pediu outro arranjo de cor para a frase, combinando com o cenário e sem dificultar a leitura. Testei 3 (creme+dourado, branco com etiqueta vermelha, dourado+branco) e ele escolheu a **A**: texto em **creme** com **"não podem faltar"** e **"Natal"** em **dourado** (contraste 10 a 15 contra a madeira). No código, `*palavra*` marca o destaque dourado (`slide_capa_foto`, `CAPA_CREME`, `CAPA_OURO`).
- Decidido (dono, 03/12): arranjo A.
- Pendente: dono roda a regeneração das 10h (`--tema natal_decor`) e aprova a prévia.

## 2026-12-03 · local (frase final da capa de decoração)
- Feito: a capa da decoração de Natal agora diz **"Coisas que não podem faltar na decoração de Natal"** (ideia do dono; ajustei "deve" para "podem"). Mesma arte: foto do Gemini, madeira encurtada, fonte Anton. É também o título da legenda.
- Decidido (dono, 03/12): essa frase "impacta melhor".
- Pendente: dono roda a regeneração das 10h (`--tema natal_decor`) e aprova a prévia.

## 2026-12-03 · local (capa final da decoração: Anton, frase nova, madeira encurtada)
- Feito: o dono pediu a frase **"Pra você arrasar na decoração de Natal esse ano"** na capa. Comparei 3 fontes (Poppins, Anton, Playfair) e ele escolheu a **Anton** (condensada; Google Fonts, SIL OFL; `brand/fontes/Anton-Regular.ttf` + licença; a Poppins saiu do repositório). A faixa de madeira do fundo do Gemini foi encurtada para terminar logo abaixo da frase (`slide_capa_foto(madeira_ate=445, altura_madeira=330)`): a cena sobe, fica maior e sobra menos madeira. Texto pequeno (2 linhas, branca e dourada), sem tarja nem degradê. O Canva ficou só como amostra (efeito grande atrás da frase e fonte: reprovado).
- Decidido (dono, 03/12): fonte B (Anton); encurtar a madeira até a frase.
- Pendente: dono roda no servidor a regeneração das 10h de 03/12 (`--tema natal_decor`) e aprova a prévia; depois, se gostar, a Anton pode ir para as outras capas.

## 2026-12-03 · local (fonte Poppins nas capas)
- Feito: o dono pediu para trocar a fonte das capas. Baixei a **Poppins ExtraBold** (Google Fonts, SIL OFL, 155 KB) para `brand/fontes/` com a licença (`Poppins-OFL.txt`); `artes/carrossel.py` → `fonte_marca()` usa essa fonte (igual no PC e no servidor) na capa com foto; se o arquivo faltar, cai na Inter/Arial. Só a capa com foto usa a Poppins por enquanto (os slides de produto e o último continuam com a Inter).
- Decidido (dono, 02/12): trocar a fonte (aprovou baixar o arquivo).
- Pendente: se a Poppins agradar, aplicar também nas outras capas (Natal, escolar) e no último slide.

## 2026-12-03 · local (decoração: variedade por categoria e capa sem efeito sobre a foto)
- Feito: (1) **Variedade na decoração** (dono: "itens diferentes"): cada produto recebe uma categoria pelo título (luzes, flores, guirlanda, vestir, porta, mesa, miniatura, árvore, bonecos) e o carrossel aceita no máximo 2 da mesma (sobe até 4 só se faltar produto); mais buscas (tapete, presépio, vela, boneco de neve, caixa de música...) e janela maior do ranking (150). Prévia real: 16 produtos com no máximo 2 por categoria. (2) **Capa nova** com a frase do dono "Itens que vão te surpreender na sua decoração de Natal": foto do Gemini inteira, sem degradê por cima (o dono reclamou de "efeito cobrindo metade da foto"), texto na parte escura da parede. (3) Testei capas pelo Canva (duas versões); o dono não gostou (efeito escuro sobre a foto e fonte); o Canva serve como amostra, o servidor não o chama.
- Decidido (dono, 02/12): frase da capa; itens diferentes; fonte menor.
- Pendente: a fonte. No servidor vale a Inter Black; no PC do dono é a Arial Black (plano B). Se a fonte ainda não agradar, o dono escolhe um estilo e adicionamos o arquivo da fonte livre ao repositório (precisa do OK dele para baixar). Dono roda a regeneração das 10h de 03/12 (`--tema natal_decor`) e aprova.

## 2026-12-03 · local (decoração de Natal: 16 mais vendidos num post só; limite da API é 20)
- Feito: **correção minha:** eu disse que a API do Instagram aceita 10 imagens por carrossel (busca com página antiga). A documentação oficial da Meta (conferida em 02/12/2026) diz **até 20** ("Carousels are limited to 20 images, videos, or a mix"). O dono estava certo (perfis postam mais de 10). Revertida a parte 2 (PR #69). `instagram.publicar_carrossel` agora aceita 2 a 20 (antes travava em 10: um carrossel de 18 falharia ao publicar). Tema `natal_decor`: 16 produtos (capa + 16 + último slide = 18), ordenados pelas **vendas** informadas pela loja; regra de "mesmo tipo" afrouxada nesse tema (palavras como LED/Natal não contam). Prévia real no PC: 16 produtos.
- Decidido (dono, 02/12): dobro de itens na decoração; mais vendidos.
- Pendente: o limite de 20 vem da documentação; não foi testado com a conta real (se a Meta recusar, o post fica "falhou" e o dono é avisado). Ao publicar, cada produto vai ao canal do Telegram (16 mensagens): se incomodar, avisar. Dono roda no servidor o comando de regeneração das 10h de 03/12 (`--tema natal_decor`) e aprova a prévia.

## 2026-12-02 · local (capa com foto do Gemini e frase curta)
- Feito: teste com o app do Gemini no PC do dono (sem custo): cena de Natal. A primeira versão tinha a frase dentro da imagem; o dono achou muito texto e muito grande. Nova ideia dele: "Decoração de Natal? Olha isso." Gerei o fundo SEM texto (conversa nova; ao editar a imagem anterior o Gemini mantém o texto) e escrevo a frase por cima no código (`slide_capa_foto`, `brand/capas/natal-sala-sem-texto.jpg`): frase no terço de cima, selo amarelo pequeno, "ARRASTE". Tema `natal_decor` usa essa capa; se o arquivo faltar, cai na capa desenhada.
- Como pegar imagem do Gemini quando "Baixar" não salva: "compartilhar" → link público → abrir no navegador do app → canvas + download; o arquivo fica em `AppData/Local/Claude-Data/*/downloads-under-way/` (abre como PNG) e deixa uma janela "Salvar como" aberta (cancelar).
- Decidido (dono, 02/12): capa simples, frase curta, sem "TOP N" na decoração. Pesquisa de skills de design: nenhuma serve (canvas-design é arte de galeria; o ganho real é foto de fundo do Gemini).
- Pendente: dono roda no servidor a regeneração das 10h de 03/12 (`--tema natal_decor`) e aprova a prévia; fundos sem texto para presentes e escolar (opcional).

## 2026-12-02 · local (capa da decoração: "Ainda não está satisfeito...")
- Feito: capa e título da decoração de Natal agora dizem "Ainda não está satisfeito com a sua decoração de Natal? Então olha isso aqui" (3 linhas + selo + árvore). `slide_capa_tema` aceita 3 linhas e ajusta a fonte para caber.
- Decidido (dono, 02/12): essa é a frase da capa de decoração.
- Pendente: dono roda a regeneração do carrossel das 10h de 03/12 (`--tema natal_decor`) e aprova a prévia nova.

## 2026-12-02 · local (capa em frase de conversa)
- Feito: o dono pediu tirar o "TOP 8" da decoração de Natal. A capa agora tem frase no selo: decoração = "AINDA NÃO MONTOU A DECORAÇÃO? / OLHA ISSO AQUI" (ou "FALTA DECORAR PRO NATAL? / OLHA ESSAS IDEIAS"), com árvore; presentes ganharam "AINDA NÃO COMPROU O PRESENTE? / OLHA ESSAS IDEIAS" além de "TOP N" e "ATÉ R$ X" (roda por data). A legenda usa a mesma frase como título.
- Decidido (dono, 02/12): capa de decoração em tom de conversa, sem número.
- Pendente: dono rodar no servidor a regeneração do carrossel das 10h de 03/12 com `--tema natal_decor` e aprovar a prévia nova.

## 2026-12-02 · local (presente de verdade, decoração de Natal, escolar adiado)
- Feito: o dono reprovou o carrossel de Natal das 18h de 03/12 (saquinho, roupa de boneca, meias de Papai Noel). Corrigido: tema de presentes agora **exige** título de algo que se dá de presente (perfume, body splash, garrafa, caneca, carteira, bolsa, kit de skincare, necessaire...), **recusa** embalagem, boneca, decoração, pet, ferramenta, e só aceita produto com nota 4,6+ e 100+ vendas. Novo tema **decoração de Natal** (guirlanda, pisca-pisca, enfeites, meias e botas de Papai Noel; nota 4,5+): palavras do próprio tema não contam como "mesmo tipo" na regra de variedade. Calendário: sexta 10h = decoração de Natal; sexta 18h = presentes (semanas alternadas: até R$ 100 e até R$ 50). **Material escolar adiado:** pronto e testado, mas só entra de 20/12 a fevereiro (dono: cedo demais).
- Decidido (dono, 02/12): presente tem de ser um presente legal para dar a uma pessoa; decoração de Natal vira carrossel próprio; escolar só perto do fim do ano.
- Pendente: carrosséis de 03/12 já gerados pelo servidor com a versão antiga: o das 18h foi rejeitado e o das 10h (presentes até R$ 100) deve ser regenerado no servidor com `--forcar` (conteúdo antigo tinha boneca reborn, bota, ventilador). Quinta 03/12 sai sem tema (carrossel normal de achados).

## 2026-12-02 · local (calendário de temas, material escolar, capas "TOP N", find-skills)
- Feito: calendário de temas do carrossel principal: **terça e quinta = material escolar** (Shopee e Amazon, filtro por palavras do título para tirar ruído tipo "lápis de olho"), **quarta = até R$ 30**, **sexta = Natal (1 vez por semana, dia de maior público no Metricool: sexta, pico às 10h) até 24/12**; o das 10h da sexta = presentes de R$ 40 a R$ 100; depois de 24/12 a sexta volta ao combo de R$ 200. Capa sem valor fixo: o selo roda entre "TOP 8" e "ATÉ R$ X" (Natal) e "TOP 8" (escolar). Capas de tema desenhadas em código (`slide_capa_tema`: natal e escolar). Legenda e hashtags do tema; palavra do "Comente": PRESENTE / ESCOLAR. Prévia real conferida no PC (escolar, 8 produtos).
- Skill `find-skills` copiada de vercel-labs/skills (MIT), auditada, em `.claude/skills/find-skills/` com `ORIGEM.md`: sem `-y`/`-g`, nenhuma skill de terceiros entra sem leitura e OK do dono.
- Decidido (dono, 02/12): capa sem valor fixo ("top 5/8/10"); Natal uma vez por semana, já nesta semana; material escolar como novo tema.
- Pendente: primeiro Natal sai sexta 04/12 (gerado quinta 03/12 às 21h07); primeiro escolar sai quinta 03/12 às 18h (gerado hoje). A Amazon entra no tema escolar só no servidor (chaves). Pesquisar skills úteis no skills.sh (só leitura).

## 2026-12-02 · local (tema de Natal e capa festiva)
- Feito: a capa genérica foi reprovada pelo dono ("péssimo"). Novo tema de **presentes de Natal** até 24/12: carrossel principal `natal50` ("N presentes de Natal até R$ 50") e o das 10h `natal100` (R$ 40 a R$ 100); quarta (até R$ 30) e sexta (combo R$ 200) mantêm o tema do dia. Busca por palavras de presente na Shopee (não usa canal/Awin/Amazon nesse tema); palavra do "Comente" = PRESENTE; legenda "Ideias de presente de Natal" e hashtags `#presentedenatal #natal #ofertas` (sem "achado"). Capa festiva desenhada em código (`slide_capa_natal`): fundo vermelho com bolas e neve, "PRESENTES DE NATAL / ATÉ R$ 50", caixa de presente, sem produto na capa. Prévia real conferida no PC (8 produtos R$ 4,99 a R$ 33,99).
- Decidido (dono, 02/12): capa com imagem que chame atenção e mensagem de impacto; Natal como tema (até R$ 50 ou R$ 100); produto caro nunca é "achado".
- Pendente: se o dono quiser uma imagem de capa mais rica (feita pelo app do Gemini), pedir à sessão local; sem custo avisado nada pago foi usado. Depois de 24/12 volta o normal.

## 2026-12-02 · local (capa chamativa do carrossel, sem oferta)
- Feito: a capa do carrossel não é mais o produto nº 1 com preço. Agora é sempre uma capa chamativa (`artes/carrossel.py` → `slide_capa_simples`): selo amarelo com o número de achados/ofertas, título grande, faixas discretas e botão "ARRASTE PARA O LADO". Os produtos começam na lâmina 2, como "1 / N". Conferi a imagem renderizada com 2 títulos reais.
- Decidido (dono, 02/12): o carrossel não começa já com uma oferta; começa com uma capa chamativa.
- Pendente: o dono vê a capa nas prévias das 21h07; se quiser outro visual (mais cor, outra fonte, pergunta no título), a nuvem ajusta.

## 2026-12-02 · local (carrossel de achados nunca mistura produto caro)
- Feito: `postar_carrossel.escolher` (sem tema) agora mantém o carrossel inteiro na mesma faixa: tudo até R$ 100 ("achados") ou, se faltar, o mesmo patamar (até 5x). Completa a lista com a busca por categoria (só até R$ 100) e a Amazon entra pela mesma regra. `previa_listao.py` usa `patamar=False` (o Reel escolhe o patamar por conta própria). 2 testes novos. Conferi a seleção real da Shopee/canal no PC: 8 produtos de R$ 9,90 a R$ 97,21.
- Decidido (dono, 02/12): achados/achadinhos são coisas bem baratas e não se mistura coisa cara; erro registrado na skill `contexto-redes`.
- Pendente: carrosséis de 21h07 de hoje já usam a regra; o dono confere nas prévias (a Amazon não entrou no meu teste local: chaves só no servidor).

## 2026-12-02 · local (2 carrosséis por dia automáticos; Amazon)
- Feito: `servidor.py` agora gera, às 21h07, o carrossel das 18h e em seguida o das 10h do dia seguinte (`--turno 10h --hora 10`), um depois do outro (o segundo não repete produto: lê o histórico do primeiro). Antes só o das 18h era automático; o de 10h de 01/12 foi gerado à mão. Teste novo; custo zero.
- Decidido (dono, 02/12): "pode fazer"; o horário 10h e 18h já era decisão de 30/11 a 01/12.
- Pendente: **dono** tem API da Amazon aprovada e quer usá-la para buscar produtos (hoje: Shopee, Awin e canal). Falta definir qual (PA-API de Associados?), e as chaves entram só no servidor, nunca no git. Próxima tarefa para a nuvem: `ofertas/amazon.py` no mesmo formato de `ofertas/shopee.py`.

## 2026-12-02 · nuvem (voz do Reel rápida e animada; conferência do PR #54)
- Feito: `reels/voz.py` acelera a voz Piper com FFmpeg (`atempo`, mantém o tom): padrão 1,15x, configurável por `VOZ_VELOCIDADE` (limitado a 1,0 a 1,35 para não perder clareza); valores por extenso seguem. Testes passando.
- Decidido (dono, via sessão local): voz da marca divertida com humor leve, gíria leve (bora, top, olha só), voz do Reel rápida e animada; tom neutro até haver métricas do público. O humor nunca afirma algo falso.
- **Sobre o PR #54 (título e legenda do carrossel): a prévia real NÃO foi conferida no servidor antes do merge** (a nuvem só rodou os testes). A regra do projeto pedia a prévia; o dono vê o resultado na prévia do Telegram do carrossel das 21h07 antes de aprovar. Da próxima vez, prévia antes do merge.
- Pendente / quem precisa agir: **dono** ouve a voz na prévia do mini-listão (sessão do servidor "refazer prévia do mini-listão" espera aprovação no app) e diz se o ritmo está bom (ajustar `VOZ_VELOCIDADE` no `~/.suzuki.env`). **Dono** escolhe entre 2 variações de texto com humor leve para Reel e carrossel (propostas só em texto, nada trocado).

## 2026-12-02 · nuvem (vocabulário da marca no código: "achado" só até R$ 100)
- Feito: li `contexto-redes`. Carrossel: cada título tem forma "achado" e forma "oferta" (concordância certa) e usa "oferta" quando o mais caro passa de R$ 100; legenda "Ofertas de hoje" (sem "Achadinhos") e sem `#achadinhos` nesse caso; a palavra "ACHADO" do "Comente ..." não é usada em conjunto caro (cai para QUERO). Post de foto única e `previa_reel.py` seguem a mesma regra. `contexto.py` lê o bloco de contexto direto da skill (fonte única) e `ofertas/usos.py` o coloca no começo do prompt; a saída é validada por código (rejeita "achado", "barato", "oferta", "desconto", "promo", "link"...). Testes passando (111).
- Não mexi: `gerar_artes.py` (script antigo manual, texto fixo "até R$ 100", sem uso na rotina) e os prompts de resumo de vídeo em `videos.py` (texto interno para o dono, não vai para rede social).
- Pendente / quem precisa agir: nada do dono. Próximo carrossel gerado às 21h07 já usa a regra; o dono vê na prévia do Telegram antes de aprovar.

## 2026-12-02 · nuvem (mini-listão: regra de patamar e valores por extenso na voz)
- Feito: conferi a regra nova de patamar (PR #49 e #50) e a skill `reel-listao`; `reels/roteiro.py` ganhou `por_extenso` e `para_voz`: a voz recebe "três mil e cem reais" no lugar de "R$ 3.100" (a legenda na tela continua com R$). Testes passando (105). Assumi o erro do gancho "menos de R$ 4.200": verdade na letra, enganoso no sentido.
- Decidido (dono, via sessão local): tema nasce do que existe, todos no mesmo patamar (mais caro até 5x o mais barato); sem produto caro para "fechar o valor".
- Pendente / quem precisa agir: **servidor** refaz a prévia do mini-listão no Telegram com a regra nova (sessão espera o dono aprovar no app). A nuvem **não consegue ouvir áudio**: o **dono** ouve a voz com valores acima de R$ 1.000 na prévia e diz se está natural.

## 2026-12-02 · local (estudo de vídeos)
- Feito: lidos os relatórios novos do repositório privado; só 1 vídeo novo desde a última nota (Reel de segurança de servidor): `conhecimento/2026-12-02-reel-seguranca-de-servidor.md`. Os 4 reels de ~15 s de 01/12 já estavam na nota do listão.
- Pendente: proposta de conferir segurança do servidor (SSH por chave, `.env`, portas, Docker) fica para a sessão do servidor, se o dono quiser.

## 2026-12-02 · nuvem (teste de ida e volta)
- pytest = 93 testes passando; tarefa recebida da sessão local e concluída.

## 2026-12-02 · nuvem (esteira grátis do mini-listão: voz, legenda e clipe)
- Feito: `reels/listao.py`, `reels/roteiro.py`, `reels/voz.py`, `reels/legenda.py`, `previa_listao.py`. Mini-listão de 3 produtos: gancho com número verdadeiro ("3 achados por menos de R$ X"), fala por produto (nome + "para que serve" filtrada), voz Piper local e grátis (opcional), legenda palavra por palavra, convite com a palavra do dia. Aceita um **clipe de vídeo por produto** (`clipes={id: arquivo}`): hoje usa a foto com zoom; quando houver clipe (IA paga, gravação própria ou vídeo oficial liberado), basta passar. Testes passando (93).
- Decidido (dono, via sessão local): NÃO ativar o teste pago de IA de vídeo nem a cobrança da chave Veo por enquanto; o dono testa antes no Hermes. Esteira sem custo segue.
- Pendente / quem precisa agir: **servidor** instala a voz Piper (pt_BR) e roda `previa_listao.py` (prévia no Telegram, nada publicado) — o dono aprova a sessão no app. Conferir a **licença da voz** antes de publicar com ela (uso comercial). **Dono** decide depois se quer clipes de IA (custo avisado antes) ou outra fonte de clipes; perguntar ao suporte do Shopee Afiliados se vídeo oficial pode ser usado.

## 2026-12-02 · nuvem (00 planejamento): auditoria, conectores, organização das sessões e regras novas
- Feito: auditoria do projeto antigo (28/11); plano e repositório novo; conectores testados: **Canva** não serve para a rotina diária (sem modelo de marca no plano grátis, arte pior que a nossa) e **vidIQ** serve só para pesquisa de gancho (grátis: 150 créditos, uns 25 a 30 consultas por mês; as ferramentas que geram vídeo ou publicam ficam travadas). Pesquisa de skills grátis feita. Sessões organizadas: 42 viraram 4 ativas, 38 arquivadas (etiquetas `suzuki-concluido` e `suzuki-projeto-antigo`). Lista de comandos liberados em `.claude/settings.json` ampliada.
- Decidido (pelo dono): tudo grátis sempre que der; teto de R$ 200/mês com custo avisado antes; o dono só decide aprovar conteúdo (Telegram) e gastos/acessos, o resto é do Claude; sem Google Drive; Reel só com fotos e texto animado é aceito se o design for muito bom; **música sempre consultada no Telegram antes de usar** (regra no `CLAUDE.md`); vídeo por IA: ele testa antes no Hermes, então **não ativar a cobrança da chave Veo nem o teste de R$ 40** por enquanto.
- Pendente / quem age: sessão 01 está parada esperando o dono responder o teste de R$ 40 (ele não vai responder agora; a sessão não recebeu aviso por falta de dispositivo confiável). Sessão 02 recebeu as respostas do Reel (fotos: sim; música: regra acima); falta ela verificar se o nosso app tem acesso à Audio API do Instagram (áudio licenciado na criação do Reel; não dá para trocar depois de publicar). Opcional do dono: liberar "Sempre permitir" nas 4 ferramentas de leitura do vidIQ.

## 2026-12-02 · nuvem (sessão principal: Telegram, rotina diária, fontes, vídeos e Reels)
- Feito: bot do Telegram com prévia e botões Aprovar/Cancelar; servidor 24h gera o carrossel às 21h07 e publica pela API da Meta às 10h e 18h só após o toque. Fontes: Shopee, canal do dono (últimas 24 h, sem cupom, "no Pix" escrito na arte) e catálogos da Awin (Kabum, LG, Polishop, Mizuno, adidas). Artes: foto original com preço e cartão "estúdio" para fundo branco. Testes ligados: título em pergunta x afirmação, tema por dia (quarta até R$ 30, sexta combo R$ 200), palavra do "Comente ..." em rodízio, frase "para que serve" filtrada. Estudo de vídeos por link no bot (repositório privado, notas em `conhecimento/`). Reel vertical grátis de 14 s (PR #32, `previa_reel.py`, só prévia no Telegram). Acesso da nuvem ao servidor por `claude remote-control`; `sudo` liberado só para reiniciar o serviço.
- Decidido (dono, 30/11 a 01/12): aprovar só pelo Telegram (Metricool não publica: limite de 20 por mês); legenda sem #publi e sem link, com "Preço sujeito a alteração"; 2 carrosséis por dia (10h e 18h); preço do canal vale se a postagem tem até 24 h; DM respondida na mão; IA abre PR e faz merge de tudo, menos aprovação e gastos; IA paga só com custo avisado antes e teto de R$ 200 por mês; Nike fora até confirmar as regras do programa. Recusados: truque de "toque para pausar" (curtida sem querer) e copiar vídeo de outros perfis.
- Reel (01/12): o dono não gostou do Reel de fotos paradas; quer o estilo "listão de achados por tema" (produto em uso, voz, nome em balão, gancho de curiosidade, palavra-chave do tema). Nota em `conhecimento/reel-listao-de-achados-por-tema.md`.
- Pendente / quem precisa agir: **dono** decide o teste de R$ 40 com IA de vídeo (mini-listão de 3 produtos, ~R$ 10 a 15 cada) e cria a chave de API de vídeo (provável Google/Veo), colocada só no servidor; **dono** pergunta ao suporte do Shopee Afiliados se pode usar vídeo oficial do produto; **dono** aprova no app do Claude as sessões do servidor. **Nuvem** monta a esteira de voz, balão, legenda e gancho sem custo. Story: a API não põe adesivo de link (link manual no app); `postar_story.py` só gera imagens. Comparar 10h x 18h, tema, palavra e estilo de título após alguns dias de dados. Fora por ora: Reserva e Decathlon (sem catálogo), Fut Fanatics (catálogo parado desde maio).

## 2026-12-02 · local (Windows): voz da marca confirmada pelo dono
- Decidido (pelo dono): tom **divertido, humor leve**; **gíria leve** (bora, top, olha só); voz do Reel **rápida e animada**; público ainda desconhecido (tom neutro até haver métricas). Gravado em `conhecimento/instagram-agent/voice.md` e na skill `contexto-redes`.
- Pendente / quem age: nuvem ajusta a velocidade da voz Piper (`reels/voz.py`) para o ritmo rápido e confere na prévia; humor nunca pode afirmar algo falso (preço e produto exatos).

## 2026-12-02 · local (Windows): skill-mestra `contexto-redes` (prompt e contexto para rede social)
- Pedido do dono (urgente): erros de linguagem ("achados" para produto caro) vêm de quem escreve não ter o contexto da conta. Criada `.claude/skills/contexto-redes/`: quem somos, voz, vocabulário (o que cada palavra promete), faixas de preço, honestidade, formatos, **bloco de contexto para colar em qualquer prompt**, checklist e **registro de erros reprovados** (acrescentar um a cada reprovação).
- Feito: `conhecimento/instagram-agent/voice.md` (antes era o modelo vazio do pacote `ig-*`) preenchido só com fatos do projeto; o que não se sabe do dono está marcado "a confirmar". `CLAUDE.md` manda ler a skill antes de qualquer texto de rede social.
- Pendente / quem age: o dono confirma público (idade/cidade), ritmo da voz e posições; sessões da nuvem/servidor usam o bloco de contexto ao montar prompts (ex.: `ofertas/usos.py`) e acrescentam erros no registro.

## 2026-12-02 · local (Windows): "achados" só para coisa barata
- Decidido (pelo dono): **"achado" é coisa barata**; não existe achado de valor alto. Até R$ 100 por produto o texto diz "achados"; acima disso, "ofertas" (ex.: "3 ofertas que cabem em R$ 3.100"). O dono falou em "melhores de até R$ 1.000": mantido "ofertas" (neutro); "melhores" só se ele pedir, porque é uma afirmação que não provamos.
- Feito: `reels/roteiro.py` (`substantivo`, gancho com a palavra certa), testes, skill `reel-listao` e CLAUDE.md. Falta aplicar a mesma palavra a título/legenda de outros formatos se um dia houver tema acima de R$ 100 (carrossel hoje só tem temas baratos).

## 2026-12-02 · local (Windows): listão por patamar de preço (ajuste do dono)
- Decidido (pelo dono): o limite fixo de R$ 100 saiu. **O tema nasce do que conseguimos, com todos os produtos no mesmo patamar de preço**; nunca baratos + um caro para fechar o valor. Se há produtos mais caros, o gancho fala do total (ex.: soma R$ 3.000 -> "3 achados que cabem em R$ 3.100").
- Feito: `reels/roteiro.py` com patamares (R$ 30, 50, 100, 200... 10.000), `escolher_listao` cria o tema no patamar mais barato que tem o trio, `gancho` usa 'por menos de' (até R$ 100 cada) ou 'cabem em' (soma); skill `reel-listao` e CLAUDE.md atualizados; testes em `tests/test_listao_faixa.py`.
- Pendente / quem age: ouvir a voz Piper com valores acima de R$ 1.000 ("3.100"); sessão 01 refaz a prévia do mini-listão no Telegram com a regra nova.

## 2026-12-02 · local (Windows): Reel mini-listão com preço desparelhado e skill `reel-listao`
- Problema (dono viu a prévia no Telegram): a voz e a legenda ficaram boas, mas o gancho dizia "coisas que você pode comprar até R$ 4.200": 2 produtos baratos + 1 celular de mais de R$ 4.000. Causa: `previa_listao.py` pegava os 3 melhores do ranking de qualquer preço e `roteiro.gancho` só garantia que o número era maior que o maior preço (verdade na letra, enganoso).
- Feito: `reels/roteiro.py` agora tem `problemas_listao` e `escolher_listao` (cada produto até R$ 100; o mais caro até 5x o mais barato) e o gancho **recusa** conjunto desparelhado; `previa_listao.py` escolhe o trio por essa regra e não gera se não houver trio; testes novos em `tests/test_listao_faixa.py`; skill nova `.claude/skills/reel-listao/` (escolha de produtos, gancho honesto, fala, legenda, checklist) e menção no `CLAUDE.md`.
- Decidido (pelo dono): precisava de uma skill para melhorar esses textos, com urgência. Os limites (R$ 100 e 5x) são o padrão; o dono pode pedir outros.
- Pendente / quem age: servidor atualiza no `git pull` (21h07) e a prévia do mini-listão deve ser refeita para o dono ver. Sessão do servidor/nuvem: usar `reel-listao` sempre que mexer em Reel de achados.

## 2026-12-02 · local (Windows): servidor Ubuntu endurecido (SSH sem senha, firewall, atualização agendada)
- Feito (dono + sessão local, passo a passo, com sessão de reserva aberta): **SSH só por chave** (senha, teclado interativo e login de root desligados em `/etc/ssh/sshd_config.d/00-endurecer.conf`; chave testada e senha recusada); **firewall `ufw` ativo** (entrada negada, saída liberada, porta 22 só da rede interna; IPv6 fechado); conferido depois: contêineres `Up`, `suzuki-autopost` ativo, saída para a internet ok. Atualização de segurança (`openssl`, `libssl3`, `libsqlite3`) agendada para 03/12 às 04h20 (timer `upgrade-seguranca`).
- Decidido (pelo dono): atualizações de madrugada; Docker só depois de conferir a política de reinício dos contêineres.
- Pendente / quem age: conferir no servidor que a atualização rodou (`sudo journalctl -u upgrade-seguranca --no-pager | tail -5`); atualizar o Docker com a sessão do dono presente (antes: `docker inspect` da política de reinício; o `hideki-bridge` é produção). Lembrete: o usuário `suzuki` está no grupo `docker` (acesso equivalente a admin): manter SSH só por chave.

## 2026-12-02 · local (Windows): avaliação de segurança do servidor Ubuntu
- Feito: leitura do código, do serviço e dos comandos de leitura que o dono rodou no servidor. Conclusão: **seguro hoje**; só a porta 22 escuta, contêineres sem porta publicada, segredos em 600, zero tentativas de login de fora em 11 dias. Pontos fracos: SSH ainda aceita senha, `ufw` inativo, atualizações de segurança pendentes (`openssl`, `libssl3`, `libsqlite3`; `docker-ce` depois).
- Decidido (pelo dono): o servidor **não será acessado de fora**; endurecer sem quebrar nada; atualizações de madrugada (~4h). Regra de acesso seguro no `CLAUDE.md` ("Servidor Ubuntu do dono: segurança").
- Pendente / quem age: dono + sessão local fazem juntos o SSH sem senha e o firewall (um passo por vez, com a sessão aberta); atualização de `openssl`/`libssl3`/`libsqlite3` agendada ~4h20; Docker só depois de conferir a política de reinício dos contêineres. Contêiner `media-b3-a2` (projeto antigo, parado) pode ser desligado se não for usado.

## 2026-12-02 · local (Windows): `main` protegida e permissões
- Feito: **a `main` agora só aceita mudança por PR** (sem push direto, sem force push, sem apagar; vale também para o dono/admin; 0 aprovações exigidas, então o merge automático por `gh pr merge` continua). Conferido: desde 28/11 tudo já entrava por PR e o servidor/workflows só gravam na branch `claude/autopost-dados`. PR #44 (`.gitignore` de `.claude/settings.local.json`) mergeado como teste. `/fewer-permission-prompts` rodado (PR #43: screenshot, zoom e wait do controle de tela).
- Decidido (pelo dono): permissões só deste PC ficam em `.claude/settings.local.json` (git, `gh pr create/merge`); fora do repositório.
- Atenção para todas as sessões: **nunca tente `git push origin main`**; sempre branch + PR. Se um PR for recusado por proteção, não desligue a proteção: avise o dono.

## 2026-12-02 · local (Windows): divisão local x nuvem
- Feito: regra "Sessão local e nuvem trabalham juntas" no `CLAUDE.md` e `FILA_LOCAL.md` criado. Pedi às sessões 00 e 01 as entradas do diário (as duas já escreveram, PRs #37 e #38).
- Decidido (pelo dono): ele trabalha na sessão local (skills, app do Gemini, conectores e controle de programas só existem aqui); a **sessão local cria sozinha as tarefas que são melhores na nuvem** (sem pedir licença); a nuvem pede o que precisa do PC pela `FILA_LOCAL.md`; o dono só decide aprovar conteúdo, gastos e acessos.
- Testado (02/12): a local mandou uma tarefa à sessão 00 da nuvem e monitorou o PR por um vigia em segundo plano; ida e volta em 1 min 42 s (PR #41). Regra "monitorar até concluir" no `CLAUDE.md`. A tarefa agendada local (conferência a cada 3 h) foi bloqueada pelo modo automático e fica para depois: o caminho rápido é o direto.
- Pendente / quem age: nuvem e local não se avisam sozinhas quando terminam (falta dispositivo confiável): conferir PR e diário. Nada na fila ainda. Vídeo por IA: o dono testa antes no Hermes, não ativar o teste de R$ 40 nem a chave Veo.

## 2026-12-02 · local (Windows): Hermes, GitHub CLI e leitura do estado do projeto
- Feito: Hermes Agent instalado no PC do dono e configurado só como **ponte para outros modelos** (fallback para `claude-sonnet-5`); `HERMES.md` foi criado e removido (PRs #34 e #35), a única fonte de regras é o `CLAUDE.md`. GitHub CLI instalado e logado no PC: sessão local agora abre e mergeia PR sozinha. Este `DIARIO.md` criado.
- Feito (omeleteira): cena do Gemini com luz integrada (v4, base da v5 feita na nuvem em 29/11, que o dono já postou). Preço conferido na Shopee em 02/12: R$ 105,90 (de R$ 149,15, -29%), "manter".
- Decidido (pelo dono): Claude Code é o agente principal; Hermes só para acessar outros modelos. Estado do projeto passa a ser registrado neste diário, porque a sessão local não consegue ler as conversas da nuvem (API recusa: "requer dispositivo confiável").
- Estado lido dos commits e da branch `claude/autopost-dados` (a nuvem completa): produção no servidor Ubuntu 24h; carrossel às 21h07, aprovação por botão no Telegram, publicação às 18h pela API da Meta; publicados 28/11, 30/11, 01/12 (10h e 18h); o de 02/12 às 18h aguardava aprovação. Em andamento: Reel vertical grátis, Story de oferta, temas por dia (quarta até R$ 30, sexta combo R$ 200), notas de 21 vídeos de achadinhos.
- Pendente: a sessão "02 · Servidor: temas, Story e Reel" estava **aguardando resposta do dono**. Cenário por IA para fotos de fundo liso e IA de vídeo para Reels: decisão de custo do dono. As sessões 00 e 01 da nuvem devem acrescentar aqui o que sabem.
