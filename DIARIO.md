# Diário do projeto

Cada sessão (local, nuvem ou servidor) lê este arquivo ao começar e, antes de terminar, escreve uma entrada **no topo** (a mais nova primeiro).
Regras e formato em `CLAUDE.md` ("Diário"). Repositório público: nada de token, chat_id, IP ou dado pessoal aqui.

## 2027-01-02 (tarde) - Um Reel por dia, sem repetir produto (dono; chat dos Reels)
- O dono quer pelo menos 1 Reel por dia e reprovou repetir produto. Lista do que já foi usado: `conhecimento/reels-produtos-usados.md`.
- Dono aprovou o copo de segunda (04/01, 19h) no Telegram.
- Candidatos tirados do canal, com link e preço conferidos hoje: pipoqueira, luminária de emergência, mini compressor, lixeira automática, espremedor de laranja e pato comedouro. Cozedor de ovos fora: subiu de R$ 35,00 para R$ 51,40.

## 2027-01-02 - Arco de roteiro testado contra 5 virais (pedido do dono; chat de estudo)
- `conhecimento/2027-01-02-arco-de-picos-testado.md`: abrir forte vale (4 de 5); picos com respiro é um desenho, não regra (3 de 5); os números do vídeo não se confirmam.
- Gasto: 60 créditos do plano gratuito do vidIQ (restam 110), sem custo em dinheiro. Enviado ao chat dos Reels.

## 2027-01-02 (14h) - Reel de segunda trocado pela versão sem preço (dono; chat dos Reels)
- `2027-01-04-reel` voltou a `aguardando`: copo na cozinha, 20 s, sem valor no vídeo; no lugar do preço, "QUANTO? / TÁ NA LEGENDA!". Fala nova do Muse, sem custo. Crítico: 8 ou mais em tudo, depois de uma correção. Primeiro Reel com `{preco}` na legenda.
- O preço do copo oscila: R$ 48,99 ao meio-dia, R$ 63,99 às 13h15 e R$ 48,99 às 14h. A trava dos 10% conta a partir de R$ 48,99: se estiver a R$ 63,99 na segunda às 19h, não sai e o servidor avisa.
- Espera o dono: Aprovar a prévia nova no Telegram (a aprovação antiga foi retirada).
- O Muse tem 5 vídeos prontos sem publicar (prateleira, multivitamínico, kit de óleo, desk pad, formas de airfryer), todos com preço no vídeo; o dono ainda não decidiu o que fazer com eles.

## 2027-01-02 - Vídeo das skills do Muse estudado (chat de estudo)
- Nada instalado: o Muse já não monta vídeos; nota `conhecimento/2027-01-02-skills-muse-e-modelo-visual.md`.
- Aproveitável nos Reels: o modelo visual do vídeo (objeto 3D por item, título curto, cartão, abre e fecha no mesmo objeto). Avisado ao chat dos Reels.

## 2027-01-02 (tarde) - Reels com preço só na legenda e pergunta no final (dono; chat dos Reels)
- Motivo: o preço muda e o vídeo pronto se perde (copo e parafusadeira subiram hoje). Agora `{preco}` na legenda vira o valor do momento ao publicar; alta acima de 10% desde a prévia, queda a menos da metade ou produto sem preço: não publica e avisa.
- Reel sem a marca segue a regra antiga (preço igual ao do vídeo), como o `2027-01-04-reel`. Aprovação não muda.
- A legenda termina com uma pergunta de opinião; testar em 3 Reels e comparar os comentários.

## 2027-01-02 (tarde) - Vídeos passam do Muse para o Claude (decisão do dono; chat dos Reels)
- O Muse para de montar vídeos e desativou a produção diária no Flow. Os Reels ficam com o Claude até o dono decidir diferente. `CLAUDE.md` e `conhecimento/muse-reels.md` atualizados.
- Ritmo segue seg/qua/sex às 19h, com Aprovar. Quarta (06/01) e sexta (08/01) ainda sem Reel definido aqui.
- A confirmar com o dono: se os Stories continuam com o Muse (o recado só fala de vídeos).

## 2027-01-02 (13h) - Agente crítico nos Reels; copo da segunda com preço mudado (dono; chat dos Reels)
- Regra do dono: antes de toda prévia de Reel, um agente que não montou o vídeo dá notas de 0 a 10 pelo padrão e pelo guia de táticas; abaixo de 8, refazer.
- Passaram pelo crítico os 4 Reels prontos e nenhum foi aprovado de primeira. O copo na cozinha foi corrigido (palavras na tela por mais tempo, marca livre, textos na área segura, recorte liso) e ficou com 8 ou mais em tudo. Os outros três seguem com defeitos, sem conserto pedido.
- Preços mudaram hoje: copo de R$ 48,99 para R$ 63,99; parafusadeira de R$ 50,99 para R$ 60,00. Os vídeos mostram os preços antigos: não publicar sem trocar.
- O `2027-01-04-reel` (aprovado, versão antiga, R$ 48,99) só sai segunda às 19h se o preço voltar; se não, o servidor barra e avisa. O dono decidiu esperar o preço voltar. A versão corrigida está só no PC dele (`reel-copo-cozinha-v2-celular.mp4`) e precisa de Aprovar para entrar no lugar.

## 2027-01-02 - Guia de táticas de Reels (pedido do dono; chat de estudo)
- `conhecimento/guia-taticas-reels.md`: gancho, ritmo, texto junto da fala, área segura e fechamento, com números de criadores. Nada enviado aos Reels ainda.

## 2027-01-02 - 1 vídeo novo estudado (chat de estudo)
- Anúncio de curso; nota `conhecimento/2027-01-02-anuncio-curso-ritmo-e-cartoes.md`: pergunta-gancho, troca de imagem, o citado aparece na tela, tela final limpa. Nada enviado aos Reels.

## 2026-12-31 (23h40) - Ponte Telegram-WhatsApp caiu às 22h16 e foi religada (chat geral)
- O WhatsApp saiu da conta (`WHATSAPP_MOTIVO_SAIDA`: postLogout=1, motivo vazio). Antes: queda de conexão (21h48), Telegram 429 e reinício (22h14), timeouts. Causa não provada.
- Sem a sessão, o contêiner reiniciava a cada 5 min. O dono leu o QR novo; ponte ativa e canal validado. Nenhuma oferta chegou ao canal no período (fonte e fila no mesmo post).
- Aberto o QR por `session-check.cjs --qr`, parar antes o contêiner com `docker stop` (as aspas do `sh -c` se perdem no PowerShell 5.1).

## 2026-12-31 (19h) - Primeiro teste da skill `roteiro-reel` em vídeo (dono; chat dos Reels)
- O dono pediu para passar a usar a skill nos roteiros, sempre em animação, e testar com os mesmos produtos já aprovados.
- Feitos 2 Reels de teste em 3D, sem gasto: copo "O café com frio" (22 s, R$ 48,99) e parafusadeira "Pronto-socorro dos móveis" (21,6 s, R$ 50,99). Preços conferidos na loja às 17h57; voz do Muse. Arquivos só no PC do dono, em `saida/reels/2026-12-31-novos/`.
- Nada agendado com eles. A segunda, 04/01, 19h continua com o copo na cozinha, à espera do toque em Aprovar. Espera o dono: dizer o que achou dos dois testes.

## 2026-12-31 (tarde) - Dono reprovou misturar pessoa real com animação (chat dos Reels)
- A versão com o Flow (pessoa, animação, pessoa, animação) ficou estranha. Decisão do dono: manter tudo em animação. Regra na skill `roteiro-reel`: um estilo só por Reel.
- Segunda, 04/01, 19h segue com a versão toda em animação (`2027-01-04-reel`), que ele já tinha aprovado em vídeo. Falta o toque em Aprovar no Telegram.

## 2026-12-31 (15h) - Teste do Google Flow junto com o 3D no Reel do copo (dono; chat dos Reels)
- O dono pediu para testar o Flow. Feitas 6 cenas de 4 s (12 créditos cada, sem gasto em dinheiro): 4 na conta grátis (50 por dia) e 2 na conta Plus dele, poupada porque os créditos duram até 15/01.
- Versão nova, 23,6 s: uma pessoa com a caneca vazia, a câmera mergulha e a caneca real vira a nossa em 3D; a mesma pessoa bebe no copo antes do preço. A cena com o produto usou a foto real como referência e saiu fiel. Letras, preço e voz seguem na nossa montagem.
- Dá certo usar um quadro do nosso 3D como quadro final no Flow: a cena real emenda sem corte.
- O Reel de segunda (`2027-01-04-reel`) continua o antigo, ainda esperando o toque em Aprovar. Espera o dono: escolher qual versão vai.

## 31/12/2026 - local: skill nova de roteiro de Reel (o dono deixou a escolha com a IA)
- Criada `.claude/skills/roteiro-reel/`: ideia com humor, cenas em que algo muda, 3 ganchos com travas, versão muda e loop. Adaptada de 3 skills MIT, nada instalado.
- Vale para Claude, Muse e Codex antes de escrever o pedido do Reel. Ainda não foi medida em vídeo publicado.

## 31/12/2026 - local: busca de skills para roteiro de Reel (pedido do dono)
- Busquei no skills.sh, no catálogo da conta, no GitHub e na web (pt/en/es/zh). Nada instalado; só li o começo dos principais.
- Melhores (licença MIT): `jtydhr88/screenwriting-skills` (comédia e cena), `mbfinotti/advertising-skills` (ad-hook-analyzer), `social-media-skills/skills` (short-form-video-script).
- Recomendação: uma skill própria de roteiro que aproveite os três, com crédito. Espera o dono.

## 2026-12-31 (13h) - Reel do copo aprovado pelo dono; preço do Mercado Livre conferido pelo robô (chat dos Reels)
- O dono aprovou o vídeo do copo térmico na cozinha (R$ 48,99). Prévia no Telegram para segunda, 04/01, 19h (`2027-01-04-reel`); só publica com o toque em Aprovar e se o preço bater na hora.
- `postar_reel.py` só conferia preço na Shopee. Agora link `meli.la` é conferido na página do próprio link, na prévia e na hora de publicar, e a DM leva o nome do produto (PR 318).
- O Reel do suporte de notebook saiu hoje às 11h. O Muse foi avisado e confirmou a segunda às 19h reservada; a sexta continua com ele.
- Espera o dono: tocar em Aprovar; dizer se a parafusadeira também vai (pronta, sem data).

## 2026-12-31 (tarde) - 2 Reels de teste com mundos próprios (dono; chat dos Reels)
- Parafusadeira numa oficina, com parafusos de rosto (19,6 s): pronta e enviada; o dono disse que a ideia "parece que ficou bom".
- Copo térmico: deserto e cidade em miniatura reprovados. De três ideias novas (cozinha, café, neve) o dono escolheu a cozinha: canecas com rosto, preço no jogo dos copinhos e QUERO saindo pelo canudo (21,4 s).
- Voz do Muse reaproveitada, sem custo. Arquivos em `saida/reels/2026-12-31-novos/` (só no PC), com o pedido cena a cena ao lado.
- Nada publicado nem agendado. Pendente antes de postar: `postar_reel.py` só confere preço na Shopee, e estes dois links são do Mercado Livre. Espera o dono: assistir e dizer se aprova.

## 2026-12-31 (manhã) - Reels não podem repetir o layout (dono; chat dos Reels)
- Dono reprovou "a moça sentada de novo" nos testes da parafusadeira e do copo. Regra nova em `conhecimento/padrao-de-excelencia-reels.md`: cada Reel com personagem, cenário, câmera, revelação do preço e final próprios.
- Ideias novas em imagens de teste: parafusadeira numa oficina com parafusos que têm rosto; copo num deserto com cactos com sede. Os dois vídeos com a boneca ficam parados.
- Nada publicado nem agendado. Espera o dono: aprovar as imagens antes de animar.

## 2026-12-31 (9h) - Pedido detalhado virou regra; 2 Reels de teste novos (dono; chat dos Reels)
- Dono gostou do vídeo do teste no esforço máximo e tornou regra o pedido detalhado cena a cena antes de todo Reel (`conhecimento/padrao-de-excelencia-reels.md`).
- Feitos com a mesma boneca 3D e a voz do Muse, produtos do canal conferidos hoje na loja: parafusadeira Gemtork 12V (R$ 50,99, post 11621) e copo térmico 1,2 L (R$ 48,99, post 11640). Imagem 3D gerada em 12 a 13 minutos cada, em vez de 3h30. Arquivos em `saida/reels/2026-12-31-novos/` (só no PC).
- O link do mini compressor (post 11593) não abre mais o produto; ficou fora.
- Nada publicado nem agendado. Espera o dono: assistir e dizer se quer publicar.

## 31/12/2026 (madrugada) - local: teste do Reel no esforço máximo
- Claude no esforço máximo fez o mesmo Reel do suporte (pasta `saida/reels/2026-12-31-teste-claude-max/`): visual melhor, mas cerca de 3h30 (quase tudo render 3D) e muito uso. Pescoço sem defeito nos quadros conferidos; áudio não foi ouvido.
- Só teste: nada publicado. A pedido do dono, o PC foi desligado ao terminar; o servidor segue sozinho.
- Espera o dono: ver o vídeo e testar o comentário "QUERO" por outra conta.

## 2026-12-31 (1h40) - Dono avaliou o Reel do Codex em Extra alto (chat geral)
- Gostou; defeito: o pescoço do boneco às vezes sai do corpo. Decidido: não usar Extra alto para vídeo; esforço menor com pedido muito detalhado (em `conhecimento/padrao-de-excelencia-reels.md`).

## 2026-12-31 (1h10) - Codex gerou o Reel no 3º teste (dono; chat geral)
- Causa da falha: a sessão do Codex roda comandos numa caixa isolada (o navegador não abre lá) e recusa sozinha o pedido de rodar fora; além disso o pedido anterior mandava parar.
- Teste 3 (6.3 Astra, pedido detalhado com `editing-videos`) saiu em `saida/reels/2026-12-31-teste-codex-3/reel-codex.mp4`; o Codex deixa `renderizar.cmd` para gerar fora da caixa. Nada publicado.
- Para os próximos: pedir história, movimento e efeitos explicitamente, e gerar o vídeo fora da caixa (comando na pasta ou o Claude).

## 2026-12-31 (0h55) - 2º teste do Codex usou o HyperFrames, mas não gerou o vídeo (chat geral)
- No Codex, o Chrome fechava na captura e o Edge estourava o tempo. A mesma composição renderizou aqui em 21 s (`saida/reels/2026-12-31-teste-codex-2/reel-codex.mp4`), então o problema é o ambiente do Codex (causa exata não confirmada).
- Saída por ora: o Codex monta a composição e o Claude renderiza. Nada publicado.

## 2026-12-31 (1h40) - Skill de edição com sons CC0 instalada no Claude e no Codex (dono; chat geral)
- `editing-videos` (kmilo93sd/agent-video-editor, MIT, commit 8e32c0a): 128 sons/músicas CC0 (segundo o autor) e regras de corte e áudio. Só no PC, em `~/.claude/skills` e `~/.codex/skills`.
- Programas lidos antes: sem envio de dados nas buscas; removidos `gen-voice.mjs` e `gen-illustrations.mjs` (APIs pagas). Música em Reel continua dependendo da aprovação do dono.

## 2026-12-31 (1h15) - Skills HyperFrames instaladas no Codex e 2º Reel de teste (dono; chat geral)
- Copiadas `hyperframes`, `hyperframes-cli`, `hyperframes-registry` e `media-use` para `~/.codex/skills`. O 1º teste não as usou (fez renderizador próprio).
- Chat "Executar pedido com Hyperframes" (6.3 Astra, Leve) em andamento; pedido em `saida/reels/2026-12-31-teste-codex-2/PEDIDO.md`. Só teste.

## 2026-12-31 (1h) - Chave nova do Instagram no servidor; leitura de comentários ainda vem vazia (dono; chat geral)
- O dono gravou a chave com as 6 permissões; serviço ativo. O portfólio Suzuki Ofertas não tem Página do Facebook (o programa não exige mais).
- Teste só de leitura: sem erro, mas o post de 18/12 conta 2 comentários e a API devolve 0. Provável limite do app não publicado (Acesso Padrão), sem prova.
- Resposta automática continua desligada. Próximo: dono comenta "QUERO 1" com outra conta e a sessão lê de novo.
- Não carregar o `~/.suzuki.env` com `source`: há um cookie sem aspas e o shell mostra pedaços dele.

## 2026-12-31 (0h50) - Permissões de comentários liberadas na Meta; falta a chave nova (dono pediu "faça você"; chat geral)
- App "Suzuki Ofertas Posts": adicionadas `pages_read_engagement` e `pages_show_list` (comentários já estava); a configuração de login passou de 3 para 6 permissões.
- Chave não foi gerada por mim. Dono: botão "Gerar token" (caso de uso do Instagram, passo 2) e depois `python3 trocar_chave_instagram.py` no servidor. A chave atual segue valendo.

## 2026-12-31 (0h40) - Resposta automática a "QUERO" pronta e DESLIGADA (dono pediu "preparar"; chat geral)
- `responder_comentarios.py` (rodada a cada 3 min no servidor, só com `RESPOSTA_AUTOMATICA=1`; `--simular` não envia nada). Testes passando; nunca rodou contra o Instagram real.
- A chave precisa ganhar `instagram_manage_comments`, `pages_read_engagement` e `pages_show_list` (hoje tem basic, content_publish, manage_messages).
- Falta: dono gerar a chave nova, aprovar os textos e um teste com conta de fora (a documentação da Meta não garante DM ao público sem revisão do app). Só então ligar.

## 2026-12-31 (0h20) - Todo Reel publicado manda o botão "Copiar DM" (pedido do dono; chat geral)
- Depois de publicar, o bot manda ao dono a DM pronta com botão de copiar. Passo de aprovação sem mudança. Testes passando.
- Dono perguntou sobre responder comentários e mandar a DM automaticamente: a estudar (API da Meta), nada ativado.

## 2026-12-31 (0h10) - Reel de teste também no Codex (pedido do dono; chat geral)
- Chat novo no Codex (app ChatGPT, projeto SuzukiOfertas-Autopost, "Leia e execute quadros parados"), GPT-6.3 Astra em "Leve", em andamento. Ele mostra 4 quadros antes de animar.
- Pedido em `saida/reels/2026-12-31-teste-codex/PEDIDO.md` (fora do git): mesmo produto e mesma voz do Muse, skills HyperFrames de `~/.claude/skills`; só teste, sem publicar, agendar nem mexer no git.

## 2026-12-31 (0h05) - Reel do suporte marcado para hoje, 31/12, às 11h (dono; chat dos Reels)
- O dono mandou publicar de manhã. Marcado às 11h porque o carrossel das 10h já está aprovado. Prévia pedida pela fila (`2026-12-31-reel`, R$ 19,98); só sai com o Aprovar no Telegram.
- Voz do Muse: o dono confirmou na conversa dele que achou e que é gratuita. O Muse cancelou o suporte dele de sexta; falta combinar o que entra no lugar.
- Atenção: a prévia antiga de 28/12 (mesmo produto, R$ 19,99) segue "aguardando" no Telegram. O dono deve cancelar essa.

## 2026-12-31 (0h) - Reel de teste do suporte com a voz do Muse (dono; chat dos Reels)
- O dono reprovou as vozes grátis locais (Kokoro e Piper) e escolheu a do Muse. Ele autorizou baixar sempre os áudios que o Muse gravar. O Muse grava a narração de graça e o Claude sincroniza as cenas.
- Prévia enviada: 23 s, R$ 19,98, em `saida/reels/2026-12-30-teste-hyperframes/reel-voz-muse.mp4` (fora do git). Nada agendado nem publicado.
- O Muse diz não saber se a voz pode ser usada em conteúdo comercial e não tem termos para mostrar.
- Pendente (dono): aprovar o vídeo; dizer se sexta sai este ou o do Muse.

## 2026-12-30 (23h55) - Dono gostou do Reel de teste do Claude; falta a voz (chat dos Reels)
- Aprovou o estilo (HyperFrames, suporte de notebook) e pediu só para trocar a voz (a reprovada: Kokoro `pm_alex`). Enviadas 3 opções grátis: `pf_dora`, Piper `cadu` e `pm_santa`.
- Muse avisado. A voz dele que o dono aprovou em 28/12 é interna (`avocado_v2:vdc_11859_pt_br`), grátis lá; ele já gravou a narração deste Reel no chat. Uso comercial não respondido.
- O suporte também está na fila do Muse para sexta: ele não publica sem o dono escolher qual vale.
- Pendente (dono): escolher a voz, ou autorizar baixar o áudio do Muse. Nada agendado nem publicado.

## 2026-12-30 (23h50) - HyperFrames instalado e Reel de teste feito no Claude (dono; chat dos Reels)
- O dono pediu para investigar skills de vídeo, instalar e testar aqui com o Opus 5.6. Os Reels seguem com o Muse; isto é teste.
- Instaladas só no PC, em `~/.claude/skills`: `hyperframes`, `hyperframes-cli`, `hyperframes-registry` e `media-use` (heygen-com/hyperframes, Apache 2.0, commit 4dd2af4, CLI 0.10.84). Rodar com `HYPERFRAMES_NO_TELEMETRY=1` e `DO_NOT_TRACK=1`: a ferramenta envia estatística de uso por padrão.
- Teste: suporte de notebook (R$ 19,98 na API), 22,5 s, foto real recortada (rembg/BiRefNet), voz Kokoro `pm_alex` local, efeitos da skill (licença Pixabay), sem música. Custo zero, render em ~25 s. Fonte em `saida/reels/2026-12-30-teste-hyperframes/` (fora do git).
- Pendente (dono): dizer se gostou. Nada agendado nem publicado.

## 2026-12-30 (23h28) - Reel de teste pelo método completo repassado ao Muse (chat dos Reels)
- Pedido do dono vindo do chat de estudo: um produto; ele aprova o produto e 4 imagens antes; notas abaixo de 8 refazem; pago só com preço e o sim dele.
- O Muse anotou: primeiro o monitor, depois sugere o produto. HyperFrames não foi passado nem instalado.
- Visto no Muse: monitor publicado após aprovação às 22h54, mas o dono apontou preço com a seta invertida e placa na frente do monitor; Muse vai refazer. Créditos do Muse quase zerados até ~03/01 (dito por ele).

## 31/12/2026: skill de vídeo pesquisada (dono não está satisfeito com os Reels; chat de estudo)
- Candidata: `heygen-com/hyperframes` (Apache 2.0, roda no PC, vídeo a partir de HTML; do roteiro ao render). Outra: `remotion-dev/skills`. Nada instalado.
- Último Reel (kit body splash): 8 s, quase uma cena só, preço repetido, sem logo, 0 visualizações. Espera o dono: testar ou não (teste fora deste chat; Reels seguem com o Muse até ele decidir).

## 30/12/2026: 2 vídeos novos estudados (chat de estudo)
- Nota `conhecimento/2026-12-30-direcao-de-animacao-e-antes-depois.md`: luz no produto, movimento suave, som em cada entrada, contador no listão. Nada enviado ao Muse ainda.

## 2026-12-30 (noite, chat dos carrosséis): prévias de 31/12
- A rotina das 21h07 não tinha gerado nada às 22h33 (causa não apurada); pedidas pela fila. 10h saiu (beleza); 18h não fechou 6 produtos (Amazon com HTTPError nas buscas).
- Na das 10h o kit de frascos de viagem repete o de 14/12: "kit viagem" agora fica 30 dias sem repetir. Pendente: dono rejeitar a das 10h e renovar o login do Claude no servidor.

## 30/12/2026: refeita das 22h (casa) conferida por foto (dono; chat dos carrosséis)
- Cânfora fora do tema e gancho já postado. Filtro corrigido. Dono passou a renovar o login do Claude no servidor (passo a passo enviado; sem confirmação ainda). Ver as fotos antes de ele aprovar.

## 30/12/2026: prévia das 16h (escritório) saiu com itens de fora (chat dos carrosséis)
- Kit de unha, porta-maquiagem, bobina e lápis com várias quantidades. Filtro corrigido com teste; sem o login do Claude no servidor o filtro de palavras segue falhando em temas novos.

## 30/12/2026: item repetido e já postado no carrossel refeito (dono; chat dos carrosséis)
- Limpeza das 18h: dois de mop, limpa vidros e roupeiro já postados, cueca e bucha de banho. Mop, limpa vidros e roupeiro agora bloqueiam por 30 dias e não se repetem no mesmo carrossel.
- Pendente: login do Claude no servidor (sem ele só o filtro de palavras age).

## 30/12/2026: ponte passa a gravar o motivo da saída (autorizado pelo dono; chat geral)
- Produção alterada: só `whatsapp.cjs` (registro `WHATSAPP_MOTIVO_SAIDA` e `WHATSAPP_CONSOLE_SAIDA`); 94 testes passando; ponte reiniciada e publicando. Cópia anterior: `whatsapp.cjs.bak-motivo-20261230`. Codex: comparar com a produção antes de sobrescrever.
- Na próxima queda: `docker logs hideki-bridge-amfhaoie-bridge-1 2>&1 | grep SAIDA`, e o dono olha Aparelhos conectados antes de ler o QR. O registro só foi testado com página simulada, não numa queda real.

## 30/12/2026: carrosséis de 29 e 30/12 rejeitados de madrugada e não refeitos (dono; chat dos carrosséis)
- Celular levou vassoura e adaptador de tomada; pet levou pegador de gelo e bermudas (só o filtro de palavras agindo). Filtro dos dois apertado, com teste.
- Refeitos pela fila do servidor. Rejeição não avisa o chat: quem rejeitar precisa contar, ou a sessão olha a agenda.

## 30/12/2026: busca do motivo do LOGOUT da ponte (só leitura; chat geral)
- Descartado: armazenamento negado ao navegador (causa conhecida de LOGOUT falso, PRs 201936/201937 do whatsapp-web.js): no servidor `navigator.storage.persisted()` dá `true`.
- Volume no dia 29/12: cerca de 290 posts no canal. Volume alto em cliente não oficial é hipótese, sem prova.
- O motivo exato não está registrado. Proposta esperando ok do dono: a ponte gravar o `logout_reason` do endereço `post_logout=1` na próxima queda (mexe na produção e reinicia a ponte).

## 30/12/2026: causa da queda da ponte (investigação só de leitura; chat geral)
- 06:28:56 BRT: `WHATSAPP_DESCONECTADO` com motivo LOGOUT, 31 s depois de o canal validar; QR 2 s depois. Sem falta de memória, reinício do contêiner ou erro de rede no momento: quem encerrou a sessão foi o WhatsApp. O motivo dele não aparece no servidor (hipótese: cliente não oficial).
- Histórico de quedas com QR: 06/12, 07/12, 21/12, 28/12, 30/12. O servidor reiniciou de repente às 01:32 (provável queda de energia), sem relação: a ponte seguiu por 5 h.
- Proposto ao dono (aguarda ok): vincular por código de 8 caracteres enviado no Telegram, sem QR nem PC.

## 30/12/2026: ponte vinculada de novo por QR (dono; chat geral)
- A ponte Telegram → WhatsApp estava parada pedindo QR (conferido 07h11), dois dias depois da queda de 28/12. O dono escaneou; estado PONTE_ATIVA.
- Pendente: a ponte registrou 2 posts para conferência (não reenviar sem olhar o canal); causa das quedas ainda desconhecida.

## 2026-12-29 - Refeito (beleza) saiu errado: conferência por IA do servidor não está filtrando (chat dos carrosséis)
- Entraram placa de parede, sabão em pó e garrafa térmica. Beleza agora barra os três (teste com os títulos reais).
- Pendente: conferir no servidor o login do Claude (provável causa). Dono precisa Rejeitar a prévia das 21h antes de refazer.

## 2026-12-29 - 18h (cozinha) rejeitado: adesivo de peito no meio (dono; chat dos carrosséis)
- "Em Forma De Manga" casava com "forma". Agora "em forma de" não conta, e peça íntima fica barrada em todas as categorias (teste novo).
- Provável que a conferência do Claude tenha falhado na geração (a IA não aprovaria isso): não confirmado no servidor. O login do Claude CLI deste PC expirou.
- Refeito pela fila (ver `fila_servidor.json`); aguarda o dono aprovar.

## 29/12/2026: foto pequena da loja
- Post das 17h41 borrado: foto do canal de origem tinha logo, a Amazon não tinha a foto grande pelo ASIN e a prévia veio em 300x251. Creators API recusa (conta não elegível) e a página dá 503 ao servidor (não contornar).
- Agora, se a prévia vier com menos de 500 px, o monitor tenta os outros endereços do mesmo produto, fica com a maior e registra "só achei foto pequena" no journal. Falta medir se ajuda; ampliação por IA depende do ok do dono para baixar o modelo.

## 2026-12-29 - Regra do dono: canal nunca recebe post só com texto
- Sem foto (ou foto recusada no envio), não publica nem marca como postado. 3 faltas em 1 hora: aviso ao dono no Telegram (no máximo 1 a cada 6 h).
- Aviso de cupom esgotado de outra loja sem imagem aproveitável também não sai; o dono recebe mensagem e o cupom segue bloqueado.

## 2026-12-29 - Post sem foto e sem nome do produto (dono; chat do conversor)
- Link curto `link.amazon` não traz o código: a foto grande não era buscada e a prévia veio vazia. Agora a busca fica no conversor, onde o código já é conhecido (`imagem_post.foto_amazon`).
- Nome do produto: linha que começa em minúsculas (resto de chamada) não vale mais como nome.
- Pendente: o post antigo do ar-condicionado segue errado no canal (só o dono decide se corrige).

## 2026-12-29 - Foto borrada nos posts da Amazon (dono; chat do conversor)
- Causa: quando a foto do canal de origem tem selo, o post usava a prévia de 600x315 da Amazon, ampliada para 2560 px.
- Correção: `monitor.foto_amazon` busca a imagem oficial grande pelo código do produto (até 1200 px); sem ela, segue a prévia. Teste em 40 produtos recentes: 32 com foto grande.
- O dono aprovou a prévia no Telegram ("ficou boa, aplique"); merge feito (PR #281).

## 2026-12-28 - Modelo de chamada "DE / POR" aprovado, sem publicar (dono; chat dos carrosséis)
- Imagem com produto real do canal em cenário do Gemini. Dono gostou do modelo, mas não publicar a fechadura sozinha (pouco impacto).
- Modelo em `brand/chamadas/`, receita e critério em `conhecimento/chamada-de-por.md`. Pendente: juntar a algo no futuro.

## 2026-12-28 - Padrão de excelência entregue ao Muse (chat dos Reels)
- Enviado às 22h48; o Muse anotou: 4 quadros antes e notas antes da prévia, começando pelo teste.
- Muse: Splash publicado ~20h27 (R$ 31,90). O dono aprovou a voz nova e reclamou do gancho "chuta" repetido (anotado na skill `contexto-redes`).

## 2026-12-28 - Padrão de excelência dos Reels: falta enviar ao Muse (chat dos Reels)
- Pedido do dono vindo do chat de estudo (`conhecimento/padrao-de-excelencia-reels.md`), para valer já no Reel de teste.
- NÃO enviado: a extensão Claude in Chrome estava desconectada (duas tentativas). Reenviar quando o Chrome conectar.

## 2026-12-28 - Padrão de excelência para Reels e balanço dos vídeos (dono; chat de estudo)
- O dono pediu mais detalhe e excelência nos vídeos. Criado `conhecimento/padrao-de-excelencia-reels.md` (citado em `muse-reels.md`).
- Balanço de tudo que foi enviado: `conhecimento/2026-12-28-balanco-geral-dos-videos.md`.

## 2026-12-28 - Estudo: 7 vídeos e análise do perfil sem seguidores (chat de estudo)
- Perfil: 56 posts, 13 seguidores, segue 0; 2 Reels com 6 e 0 views. Nota em `conhecimento/2026-12-28-analise-videos-e-por-que-sem-seguidores.md`.
- Proposto ao dono: 1 Reel por dia por 14 dias, interação real diária e Destaques. Nenhum vídeo novo resolve sozinho.

## 2026-12-28 - Estilo Vox repassado ao Muse (chat dos Reels)
- Pedido do dono vindo do chat de estudo, só para o Reel de teste em mini-história. O Muse anotou (19h43): 4 quadros para aprovar antes de animar.
- Lido no Muse: Splash (R$ 31,90) não tinha saído às 19h37, esperando o cartão de publicação; fila aprovada: monitor quarta (preço a corrigir), suporte sexta se a voz resolver.
- Na conversa do Muse o dono pediu capas novas de carrossel (sem foto de produto nem imagem antiga). O Muse diz que repassou ao chat de carrosséis, mas ele não tem canal direto com o Claude: conferir lá.

## 2026-12-26 - Estudo: estilo Vox, variações em Reels de teste, assistente de voz (chat de estudo)
- Nota em `conhecimento/2026-12-26-estilo-vox-reels-de-teste-e-assistente.md`.
- Proposta (depende do dono): experimentar o estilo Vox com foto real do produto, aprovando 4 quadros antes. Reels de teste só com 200 seguidores.

## 2026-12-26 - Teste de Reel em mini-história repassado ao Muse (chat dos Reels)
- Pedido do dono vindo do chat de estudo. O Muse anotou como próxima tarefa (14h54); não gera pago nem publica sem o dono aprovar. Produto a definir.
- O dono aprovou o plano no Muse (13h35): Reel de ferramentas hoje 19h (agendado, segundo o Muse), Destaques 27/12 14h, suporte de notebook (28/12) só se o dono aprovar a prévia. O Muse já manda a linha "ATUALIZAÇÃO PARA O CLAUDE".

## 2026-12-26 - Estudo: Reel em mini-história animada (chat de estudo)
- Nota em `conhecimento/2026-12-26-reel-em-mini-historia-animada.md`: história com personagem 3D vende o produto; uma fonte, propaganda, áudio não ouvido.
- Proposta para os Reels (Muse): testar 1 história curta com a foto real do produto. Depende do dono.

## 2026-12-26 - Casa: sem pasta de documentos nem "6, 9 ou 12 potes" (chat dos carrosséis)
- A refeita do 18h caiu em casa e trouxe porta-temperos com várias opções e pasta de documentos. Barrados e refeito pela fila.

## 2026-12-26 - Primeiro relato do Muse (chat dos Reels)
- Muse publicou o Reel do fone em 24/12 (~01h17) com R$ 32,20: era a origem do desencontro. Stories de 23 e 25/12 publicados, sem arquivar (Destaques não criados). Reel de ferramentas aprovado e não publicado (cartão de aprovação).
- O Muse leu `conhecimento/muse-reels.md`, mas só salva a regra de avisar o Claude quando o dono confirmar na conversa dele.
- Pendente (dono): confirmar a regra no Muse; dizer quando sai o de ferramentas; cancelar ou aprovar o do notebook (28/12 19h).

## 2026-12-26 - Reels passam para o Muse (decisão do dono; chat dos Reels)
- O Muse faz os Reels e avisa o Claude a cada ação; regras e formato em `conhecimento/muse-reels.md`. Não gerar Reel aqui sem o dono pedir; carrosséis não mudam.
- Pendente (dono): Aprovar ou Cancelar a prévia do suporte de notebook (28/12 19h) para não coincidir com o Reel do Muse.

## 2026-12-26 - Prévia do Reel de segunda 28/12, 19h: suporte de notebook (chat dos Reels)
- Um produto (R$ 19,99, Shopee), foto real do anúncio, voz Piper faber e sem música; prévia no Telegram, preço e vídeo conferidos pelo servidor. Aguarda o Aprovar. Custo zero.
- Registro do Reel do fone acertado para "publicado" (está no perfil com data de 24/12). O Reel de 25/12 não saiu.
- A sessão local tem Piper e as vozes prontos (projeto antigo de vídeos): dá para gerar Reel com voz no PC, sem baixar nada.

## 2026-12-26 - Motivo do 18h rejeitado: tomada com USB (dono; chat dos carrosséis)
- O dono disse o motivo: tomada com USB não é do tema ferramentas. Ferramentas agora barra tomada e interruptor, também na instrução ao Claude que escolhe os itens.

## 2026-12-26 - Ferramentas 18h rejeitado: tipo repetido e anúncio com várias opções (chat dos carrosséis)
- O dono rejeitou o 18h; o motivo não foi dito. Achados: fita isolante, soquete e brocas já tinham saído em 22/12; "Kit 6/12" e "1/2/3" saem com o menor preço e a foto do maior.
- Correção: fita isolante, soquete, broca e trena não voltam em 14 dias; título com várias opções (kit 6/12, 1/2/3) fica fora de todos os temas. Refeito pela fila.

## 2026-12-26 - Estudo: roteiro em loop para Reels (chat de estudo)
- Feito: nota `conhecimento/2026-12-26-storytelling-em-loop-para-reels.md` (UMA FONTE; nada testado): pergunta, virada e próximo gancho; avisar cedo o que vem no fim. Nenhum código mudou.

## 2026-12-25 - Estudo: 10 ferramentas de edição de vídeo com Claude (chat de estudo)
- Feito: nota `conhecimento/2026-12-25-ferramentas-de-edicao-com-claude.md` (UMA FONTE; nada instalado nem testado). Úteis aos Reels: som em cada virada, destaque no preço falado, transições variadas do FFmpeg. Nenhum código mudou.

## 2026-12-24 - Amostras de Reel "convite" (anúncio de grupo de ofertas, sem anúncio pago; chat dos Reels)
- Pedido do dono (repassado pelo chat de estudo): 10 dinâmicas, um convite por vídeo, alternando canal do WhatsApp e seguir o perfil. Rodadas com 3 ofertas reais de cozinha e enviadas ao dono; código na branch `claude/reels-convite` (`reels/convite.py`), sem merge.
- Ainda sem voz, fora do servidor e nada publicado. Gerar no dia da postagem (preço envelhece); não dizer "passou no canal" se não passou.
- Pendente (dono): quais dinâmicas ficam e ok para mudar a publicação (conferir os 3 preços) antes de usar na sexta, 25/12.

## 2026-12-24 - Estudo: Reel animado por código e anúncio de grupo de ofertas (chat de estudo)
- Feito: nota `conhecimento/2026-12-24-reel-animado-por-codigo-e-anuncio-de-grupo-de-ofertas.md` (2 Reels, UMA FONTE cada). Ideias: folha de estilo escrita para os Reels, legenda com a palavra falada destacada, e "passou no canal hoje" (posts reais, um tema) como Story. Pode servir ao chat dos Reels. Nenhum código mudou.
- Pendente (dono): se quer testar o "passou no canal hoje" como Story.

## 2026-12-23 - Arte própria no aviso de cupom esgotado do Mercado Livre (pedido do dono; chat geral e servidor)
- Sai com `brand/cupom-ml-esgotado.jpg`. A loja do cupom passa a ser anotada no registro; cupom antigo sem loja só conta como ML se o código tiver "MELI" ou o aviso citar o ML.

## 2026-12-23 - Imagem própria nos posts de cupons da Shopee (pedido do dono; chat geral e servidor)
- O post de cupons da Shopee sai sempre com `brand/cupom-shopee.jpg` (arte mandada pelo dono), não mais com a imagem do post de origem.

## 2026-12-23 - Lista dos produtos do carrossel para os Stories do Muse (pedido do dono; chat geral e servidor)
- A cada carrossel: `stories/stories-<dia>-<10h|18h>.json` na branch de dados (`stories_muse.py`; formato e regras em `conhecimento/stories-muse.md`), com cópia fixa das fotos.
- O Muse só monta/publica depois do Approve (ele confere `status` e `geracao` na agenda). O gerador não publica Story nenhum.

## 2026-12-23 - URGENTE (pedido do dono): Reel para sexta, 25/12 (chat geral e servidor; é do chat dos Reels)
- Fazer na quinta/próxima sessão: tem que haver Reel pronto e aprovado para sexta 25/12. Legenda já com a trava de seguidor (`postar_reel` põe sozinho). Nada foi gerado nem gasto ainda.

## 2026-12-23 (madrugada) - Carrosséis de hoje refeitos e conferidos (chat geral e servidor)
- O dono rejeitou os dois; refeitos pela fila: 10h jardim e 18h cozinha, 6 itens cada, conferidos na imagem, coerentes com o tema. Aguardam o Aprovar.
- Atenção futura: produto com variação (mangueira 5 a 40 m, kit 2 a 10 luminárias) sai com o menor preço e foto do maior; o filtro não trata isso.

## 2026-12-22 (noite) - Conferência dos refeitos: whisky e ketchup na cozinha (chat geral e servidor)
- O assunto "cozinha" dizia "comida e bebida" e o Claude aprovou whisky e ketchup; agora só objetos. Beleza sem higiene íntima; álcool, cigarro, remédio e suplemento nunca entram.
- O de 23/12 10h precisa ser rejeitado pelo dono e refeito; o das 18h (beleza) tem um protetor diário Carefree, decisão dele.

## 2026-12-22 (noite) - Geração do carrossel: limite de 15 min passou para 60 (chat geral e servidor)
- O pedido das 10h estourou os 900 s da fila (várias categorias, cada uma lida pelo Claude). `pipeline.LIMITE_GERACAO_S` vale para a fila e para a rotina das 21h07.

## 2026-12-22 (noite) - Categoria: o Claude escolhe pelo nome inteiro do produto (pedido do dono; chat geral e servidor)
- A palavra do tema deixou de ser obrigatória nas 12 categorias (só dá prioridade); o Claude lê até 240 candidatos em blocos de 80. `evita` continua. Se o Claude falhar, volta a exigir a palavra e a prévia avisa. Dono aceita a geração mais demorada.

## 2026-12-22 (noite) - Trava de seguidor no CTA (decisão do dono; chat geral e servidor)
- 1ª linha da legenda (carrossel e Reel): "Segue o perfil e comenta QUERO (+ o número) pra DM chegar 📩"; o aviso de publicado lembra de fixar o comentário. Pesquisa do dono em ~100 perfis de ofertas; meta é ganhar seguidor (13 hoje, 1º Reel 23/12 19h).

## 2026-12-22 (noite) - Carrosséis de 23/12 rejeitados por incoerência: o Claude agora confere o tema (chat geral e servidor)
- O filtro por palavras olha o título da loja, cheio de termos de busca: pistola de massagem e liquidificador entraram em celular por "USB"; canivete e pote de sabão em pó, em cozinha.
- `ofertas/tema_ia.py`: depois das palavras, o Claude do servidor (Sonnet) diz o que cada produto é e reprova o que não é do assunto (acertou os 12 itens rejeitados; o Haiku errou). Se falhar, a prévia sai com aviso. Depende do login do Claude no servidor.
- Os dois de 23/12 serão refeitos pela fila; aguardam o Aprovar do dono.

## 2026-12-22 (noite) - Link curto: tela simulada também falhou; Amazon do plano B com foto (chat geral e servidor)
- Chromium com tela simulada (xvfb) também perdeu o acesso em menos de 35 min: servidor voltou ao contêiner anterior e o código não foi juntado. Link curto da Amazon segue fora (sai o link completo); não repetir novos logins sem uma ideia nova.
- Primeiro post da Amazon depois do PR 250 saiu com foto e sem marca de outro canal (conferido no canal).

## 2026-12-22 - Amazon do plano B saía sem foto (chat geral e servidor)
- A imagem do outro canal é barrada quando tem logo ou preço (certo). Sem a API não havia foto da loja: agora a Amazon usa a prévia do link no Telegram, como Magalu e Netshoes.
- ATENÇÃO (dono): o login do Claude no servidor (filtro de imagem e textos) vence entre 25 e 28/12; renovar com `claude setup-token` antes.

## 2026-12-22 - Amazon sem consulta de preço: posta com o do outro canal (chat geral e servidor)
- Pedido do dono: enquanto a Creators API responder `AssociateNotEligible`, a oferta da Amazon sai com preço, nome e foto do post de origem, sem SIM, com o nosso link. Quando a consulta voltar, a conferência volta sozinha. Página pública da Amazon bloqueia o servidor (503), então não dá para conferir por ela.

## 2026-12-22 - Link curto da Amazon: renovação pelo painel NÃO resolveu; ponte piscou (chat geral e servidor)
- Login novo às ~19h18 caiu às ~19h36 (cerca de 18 min); o passo `renovar` (PR 247) rodou e também recebeu tela de login. Hipótese descartada. Três logins no dia, cada um durou minutos. Posts saem com o link completo. Próxima ideia, não testada: Chromium com tela virtual no contêiner.
- Ponte Telegram-WhatsApp reiniciou sozinha às 19h34 (saída 0, sem motivo no log) e voltou em ~14 s. Sem post novo no canal depois disso até 19h44. Há 1 post antigo marcado para conferência.

## 2026-12-22 - Link curto da Amazon caiu de novo ~19h (chat geral e servidor)
- A sessão restaurada às 18h38 morreu por volta das 18h54, no servidor e no perfil do PC (mesma sessão): a Amazon encerrou o login. Causa NÃO confirmada; o painel de associado no Chrome do dono segue logado e sem aviso visível. Posts saem com o link completo (mesma comissão).
- O 403 da Creators API é a regra de 10 vendas qualificadas em 30 dias (documentação oficial). Pendente do dono: novo login e decidir se ofertas da Amazon saem com o preço do post, com SIM.

## 2026-12-22 - Link curto da Amazon restaurado; consulta de preço recusada pela Amazon (chat geral e servidor)
- Login do contêiner do link curto caiu (~12h50). O dono entrou de novo no perfil dedicado no PC; login exportado, importado no servidor e arquivo apagado nos dois lados. Teste real: amzn.to com a nossa tag, vigia zerado. Usar o `pc/amazon_curto_pc.py` do repositório (a cópia em `~/.suzuki-amazon-pc/` não tem `exportar`).
- PENDENTE: a Creators API responde 403 `AssociateNotEligible` (desde pelo menos 11h14 de 22/12), então ofertas da Amazon encaminhadas falham ao consultar preço e foto. O login não resolve; o dono precisa ver a conta de associado. Alternativa possível (não feita): postar com o preço do post, com SIM do dono.

## 2026-12-22 - Repos antigos Dados, Fotos e Docs arquivados (chat geral e servidor)
- A pedido do dono: `SuzukiOfertas-Instagram-Dados`, `-Fotos` e `-Docs` arquivados no GitHub (só leitura, reversível; nada apagado). Sem referência a eles no código. `-Media` e `suzuki-ofertas-callback` mantidos.

## 2026-12-22 - PC do dono: dois programas antigos desligados (chat geral e servidor)
- "API HTTPS Local" desativada a pedido do dono. "Awin Local" desativada depois de a extensão importar o histórico antigo (o dono confirmou que funcionou). Nada apagado; as duas tarefas do Windows podem ser reativadas.
- A extensão em uso (projeto antigo, fora deste repositório) ganhou "Importar histórico antigo". O autopost não depende de nenhum dos dois.
- Testes agora passam também no Windows (300 de 300): fonte substituta no teste das artes, data do teste de limpeza deixou de ser fixa e `artes/estilos.py` lê `nomes.json` em UTF-8 (no servidor nada muda).

## 2026-12-22 - Marca d'água do Instagram nas fotos do canal (chat do conversor)
- Pedido e aprovação do dono (rascunhos no Telegram): todas as fotos postadas no canal (ofertas, cupons, carrossel no canal) saem com o selo `brand/marca-instagram.png` (@suzukiofertas redesenhado, sem transparência, 25% da largura, sempre embaixo à direita e só muda de canto para não tapar o produto, afastado 6% de cima/baixo porque a prévia do celular corta). `ofertas/marca.py`; se falhar, sai a foto original. Fotos ampliadas para 2560 px para não borrar no zoom. As imagens vão junto para o WhatsApp pela ponte: conferir se publica normalmente. Instagram (carrossel/Reel) não muda.

## 2026-12-21 - Prévia do Reel do fone no Telegram, aguardando Aprovar (chat dos Reels)
- PR 238 mesclado com o ok do dono; prévia enviada pelo servidor (preço R$ 22,99 e vídeo aceitos no teste). Agenda `2026-12-23-reel`, sai 23/12 às 19h só se o dono tocar em Aprovar. Conferir quarta se publicou.

## 2026-12-21 - Primeiro Reel aprovado: fone OWS, quarta 23/12 às 19h (chat dos Reels)
- Dono aprovou o vídeo pronto (`FONE_exato_final_v8`, 8 s, 1080x1920, mãos com o fone, voz feminina, "Chuta quanto custa esse fone Bluetooth" / "R$ 22,99!" / "Comenta QUERO"). Cópia e legenda só no PC: `saida/reels/2026-12-23-fone-ows/`. Ainda NÃO agendado nem publicado.
- Decidido (dono): 3 Reels por semana, seg/qua/sex 19h; vídeo só da foto exata do anúncio; só postar se o link existir e o preço bater no dia.
- Conferir antes de postar: o vídeo mostra o fone preto e o dono informou preto R$ 26,99 (R$ 22,99 é a variação aleatória). Link e preço no dia 23/12; marcar "Feito com IA"; fixar o comentário à mão.
- Pendente: os outros 2 Reels da semana (terça 22/12). O fluxo automático de Reel continua desligado.

## 2026-12-21 (noite) - Repo antigo Instagram-Decisoes arquivado (sessão do Reel)
- A pedido do dono: `SuzukiOfertas-Instagram-Decisoes` arquivado no GitHub (só leitura, reversível). Tinha apenas README e dados de exemplo; o código atual não o usa.

## 2026-12-21 (noite) - Casa sem necessaire (sessão do Reel)
- Refazendo o 18h de 22/12 (agora com 6 itens obrigatórios) apareceu uma "Necessaire Feminina ... Porta Maquiagem" na categoria casa (entrou por "porta "). `evita` de `cat_casa`: necessaire, maquiagem, feminina, masculina, bolsa.

## 2026-12-21 - Regra do dono: proibido carrossel sem 6 itens (sessão do Reel)
- Decisão do dono (21/12/2026): "proibido carrossel sem 6 itens daqui pra frente". `MINIMO_PRODUTOS` e `MINIMO_TEMA_MENOR` agora são 6: o gerador tenta o tema do calendário e, se faltar, as 12 categorias, e se nenhuma fecha 6 produtos NÃO gera carrossel menor: avisa o dono uma vez (mensagem "NÃO foi gerado"). Substitui a decisão de 10/12 (mínimo 3) e a de 08/12 (5 a 6).

## 2026-12-21 (noite) - Ferramentas: sem aplicador de botão e teto de R$ 60 (sessão do Reel)
- 22/12 10h (escritório, 6 produtos) foi aprovado; 22/12 18h (ferramentas, 5 produtos) foi rejeitado: alicate aplicador de botões de roupa e brocas de vidro no meio de itens de R$ 17-25, mais uma parafusadeira de R$ 99,99. Ferramentas agora tem teto de R$ 60 por item e `evita` botões, costura, roupas, diamantada. Hoje (21/12) nenhum carrossel foi publicado: o de 10h (fitness, 5) e o de 18h (celular, 5) foram rejeitados; os dois de 22/12 saíram já com as regras novas.

## 2026-12-21 - Cinco categorias novas de carrossel (sessão do Reel)
- Pedido do dono: mais temas para ter mais opções (fitness e limpeza são rasos). Novas: cama e banho, ferramentas e reparos, escritório e estudos, viagem, jardim e varanda (total 12; o rodízio usa todas). Cada uma com `exige`/`evita` ajustados olhando no servidor os produtos reais que a Shopee devolveu (candidatos por categoria: cama e banho 19, ferramentas 34, escritório 61, viagem 38, jardim ~90).
- Risco: as palavras ainda deixam passar algum item estranho (como aconteceu com as outras categorias); cada carrossel segue passando pela sua aprovação e, se reprovar, a regra "rejeitado = refazer" corrige o filtro. Automóveis ficou de fora (decisão anterior do dono: depois).

## 2026-12-21 - Carrosséis com menos de 6 produtos: causa era a regra de repetição (sessão do Reel)
- Medido no servidor (funil por categoria): com a regra "mesmo tipo = 2+ palavras em comum em 14 dias" (PR #225) os candidatos caíram de 63 para 6 em casa e de 39 para 0 em cozinha, mesmo havendo dezenas de produtos bons. Os carrosséis curtos de 15/12 (fitness, 5), 21/12 18h (celular, 5) e 21/12 10h (réveillon, 3) vêm daí e do catálogo raso.
- Ajuste: tipo exige 3+ palavras em comum (`PALAVRAS_MESMO_TIPO`), mantendo o mesmo produto bloqueado por 30 dias. Candidatos por categoria passam a 19-60 (casa 41, cozinha 24, beleza 60, celular 39, pet 57, fitness 23, limpeza 19).

## 2026-12-21 (09:00) - Aviso de QR repetia a cada minuto: corrigido (sessão do Reel)
- O aviso novo da ponte (PR #228) chegava repetido no Telegram do dono: `registrar` reescrevia o arquivo de estado todo minuto e apagava o marcador "já avisei". Agora o marcador fica em arquivo próprio (`.aviso.json`) e há teste cobrindo o minuto seguinte. Erro meu: o teste anterior não passava pelo `registrar`.

## 2026-12-21 (08:00) - Ponte do WhatsApp religada por QR (sessão do Reel)
- Dono escaneou o QR (2ª tentativa; a 1ª expirou). `PONTE_ATIVA` às 07:55 BRT, 0 reinícios, publicando de novo (mensagem 9034 em diante), 10 itens pendentes na fila.
- Detalhe novo: no celular do dono o aparelho da ponte seguia como "conectado" mesmo com o servidor reportando LOGOUT, ou seja, a sessão NÃO foi removida pelo celular; o desencontro ficou do lado do servidor (sessão local do navegador da ponte). Causa raiz ainda não provada. Pendente: apagar a entrada antiga em "Aparelhos conectados"; se cair de novo, o aviso do `vigia_ponte` chega no Telegram do dono.

## 2026-12-21 - Ponte do WhatsApp: LOGOUT às 07:19 e aviso novo ao dono (sessão do Reel)
- A ponte parou: o WhatsApp desconectou a sessão (`WHATSAPP_DESCONECTADO`, motivo LOGOUT, 07:19 BRT, logo após publicar a mensagem 9033) e a ponte passou a pedir QR; o Docker a religava a cada ~66 s (27 reinícios). Sem falta de disco/memória; `whatsapp-web.js` já está na última versão (1.34.8). Os `ECONNRESET` do Telegram são ruído antigo. Por que o WhatsApp desconectou NÃO está provado (hipóteses: aparelho removido em "Aparelhos conectados", invalidação do WhatsApp para cliente não oficial, celular offline); LOGOUTs anteriores: 06/12 23:40 e 07/12 13:14.
- Correção de detecção: `vigia_ponte.avisar_se_precisa_qr` manda UM aviso ao dono no Telegram quando a ponte pede QR (repete só após 6 h parada; zera ao reconectar). Antes ninguém era avisado e o dono descobriu sozinho. Reconexão continua exigindo o QR no celular dele.

## 2026-12-19 - Casa: "suporte" solto não vale mais (sessão do Reel)
- Segunda prévia do refazer casa 20/12 trouxe suporte de disco de corte (ferramenta) e suporte de ventosa para telefone: entraram pela palavra solta "suporte". `exige` de `cat_casa` agora só aceita "suporte" em frases (de parede, de shampoo, porta, de esponja, de papel) e `evita` ganhou telefone, disco, furadeira, adaptador, lixa, infantil.

## 2026-12-19 - Casa sem sutiã (sessão do Reel)
- Ao refazer o carrossel de casa de 20/12 (sem repetidos), a prévia trouxe um "Sutiã Top Sem Alça ... Suporte alto": entrou por "suporte". `evita` de `cat_casa` ganhou sutiã, lingerie, calcinha, sem alça, fecho frontal, sem fio. Barrado antes do dono aprovar.

## 2026-12-19 - Intervalo maior entre produtos repetidos (sessão do Reel)
- Dono: "não pode ficar repetindo produto em curto prazo, as publicações ficam iguais". O carrossel de casa de 20/12 repetia porta-ovos (16/12, 08/12, 02/12), suporte de shampoo, potes de marmita, ganchos... A memória `titulos_recentes.json` guardava só 60 títulos.
- Agora: mesmo produto não repete em **30 dias** (`DIAS_SEM_PARECIDO`), mesmo TIPO de item (2+ palavras de tipo) em **14 dias** (`DIAS_SEM_MESMO_TIPO`); a lista guarda até 800 títulos e foi reconstruída a partir das agendas já publicadas/aprovadas dos últimos 30 dias. Efeito esperado: lotes menores em categorias com pouco catálogo (cai para outra categoria única).

## 2026-12-19 - Fitness sem pillow top de cama (sessão do Reel)
- Refazendo o fitness de 19/12 18h (regra do dono: rejeitado = refazer), a prévia trouxe um "Pillow Top ... Anti-escaras Solteiro Casal" (topo de colchão, entrou por "top "/"colchonete"). Barrado antes de o dono ver: `evita` de `cat_fitness` ganhou pillow, escara, casal, solteiro, queen, massageador.

## 2026-12-19 - Memória de produtos recentes cobre os 7 dias inteiros (sessão do Reel)
- O carrossel de limpeza de 19/12 (rejeitado) trouxe de novo um suporte de vassouras já usado em 12/12: `titulos_recentes.json` guardava só os últimos 60 títulos (cerca de 4 dias), então a regra de 7 dias sem repetir não via 12/12. Agora guarda 200. Regra nova do dono no CLAUDE.md ("Carrossel rejeitado"): investigar, corrigir, refazer e reenviar sem pedir.

## 2026-12-19 - Fitness sem garrafa de azeite nem mordedor de bebê (sessão do Reel)
- Dono reprovou os dois carrosséis de 19/12 (limpeza 10h, fitness 18h). O de fitness trazia garrafa de azeite (entrou por "garrafa") e mordedor de bebê (por "halter"). `evita` de `cat_fitness`: azeite, vidro, mordedor, bebê, baby, chocalho. (Nota: o 10h de 18/12 foi publicado como "natal100", tema misto de presentes, depois que a sessão o marcou rejeitado e o dono tocou em Aprovar na prévia.)

## 2026-12-18 - Pet sem petisqueira de festa (sessão do Reel)
- Dono reprovou "Kit Petisqueira Barquinha" (travessa de petiscos para churrasco/festa) no carrossel de pet: entrou por "petisco". `evita` de `cat_pet`: petisqueira, churrasco, festa, frios, servir.

## 2026-12-18 - Pet sem almofada de Natal: "ração" não casa dentro de "decoração" (sessão do Reel)
- Dono reprovou o carrossel de pet das 10h de 18/12: tinha "Almofadas ... Natal Decoração" porque `ração` (tema pet) casava dentro de "deco-RAÇÃO". `serve_ao_tema` agora exige começo de palavra para termos com mais de 4 letras (plural/derivados ainda casam: "organizador" → "organizadores") e `cat_pet` ganhou `evita` (natal, almofada, decoração, sofá, enfeite).

## 2026-12-17 - Beleza sem tinta de portão nem aroma de ambiente (sessão do Reel)
- Dono apontou produto equivocado no carrossel de 10h de 17/12 (beleza): "Tinta Direto na Ferrugem Esmalte Sintético Para Portão" entrou por "esmalte"; havia também essências/umidificador de ambiente. `evita` de `cat_beleza` ampliado (tinta, ferrugem, portão, parede, ambiente, difusor...). Carrossel refeito.

## 2026-12-15 · local (monitor: só das 07:00 às 23:30 e repetido bloqueado por 5 dias)
- Levantamento dos 4 canais (05 a 15/12, 6.392 posts): cada canal traz 70 a 80% de produtos que os outros não têm; o mesmo produto no mesmo preço volta em outro dia em 3% (Nerd) a 12% (Jersu) dos posts. Nenhum canal desligado.
- Decidido (dono): o monitor só posta posts que saíram das 07:00 às 23:30 (`horario` no `monitor_canais.json`) e o mesmo produto fica bloqueado por 5 dias (`repetir_depois_horas` 120), salvo se o preço cair. Aviso de cupom esgotado de madrugada não posta, só registra (a regra de 11/12 continua valendo de manhã).
- Estimativa: de ~416 para ~360 posts/dia (madrugada ~29, repetidos ~30). A hora das 00h concentra quase toda a madrugada (cupons/ofertas da meia-noite).

## 2026-12-16 - Dois carrosséis do mesmo dia não repetem tema; casa sem suporte de galão/celular (sessão do Reel)
- Dono aprovou o de 10h (casa) e reprovou o de 18h: saiu "organizar a casa" de novo, com itens repetidos (cabide infantil) e um suporte de galão de água. Causa: o fallback caiu na mesma categoria do 10h, e o 18h foi gerado antes do 10h entrar nos recentes.
- `gerar` agora tira dos candidatos o tema do outro carrossel do dia (se não estiver rejeitado/cancelado/falhou); `evita` de casa ganhou galão, bebedouro, celular, TV, notebook, controle remoto.

## 2026-12-15 - Casa e limpeza mais estritas, e mesmo tipo de item não repete em 7 dias (sessão do Reel)
- Dono reprovou os carrosséis de 16/12: casa trouxe caixa de som Alexa e um Jesus decorativo (entraram por "caixa"/"prateleira"); limpeza trouxe fita de vedação de carro e refil Oral-B (por "esponja"/"limpa") e um suporte de vassoura já usado em 12/12 com redação diferente.
- `evita` de `cat_casa` e `cat_limpeza` ampliado (som, bluetooth, decorativo, carro, refil, dental...); `parecido_recente` agora também barra o mesmo TIPO de item (2+ palavras de tipo em comum) nos últimos 7 dias. Os de 16/12 foram reprovados; pet e fitness voltam na rotação.

## 2026-12-15 - Filtro de tema: palavra curta só casa como palavra inteira (sessão do Reel)
- Carrossel de pet de 15/12 18h saiu com "Kit Churrasco Espetos para Air Fryer": a palavra `pet` casava dentro de "es-PET-os". `serve_ao_tema` agora usa palavra inteira (com plural) para palavras de até 4 letras. Teste novo. Pendente: o filtro de fitness deixa passar meias e blusa cropped (`top`, `faixa`, `corda`, `tapete`), e o carrossel de fitness de 15/12 10h saiu com 5 produtos (regra do tema único: menor, mínimo 3). O teste `test_videos.py::...limpeza_apaga` falha por data (não é desta mudança).
- Também 15/12: o calendário ainda mandava quarta ("até R$ 30") e sexta ("combo R$ 200") às 10h para temas por faixa de preço, que misturam assuntos (prévia de 16/12 saiu com cabelo, balança, ferramenta). Tirei essas duas linhas de `CALENDARIO`: esses dias rodam por categoria. Fitness: sem blusa/cropped/varal/tapete de banheiro.

## 2026-12-13 - Link curto da Amazon migrou do PC para o servidor
- Pedido do dono: o servidor fica ligado 24 h, o PC não. Login do perfil dedicado exportado no PC (`amazon_curto_pc.py exportar`, Playwright `storage_state`) e importado num contêiner no servidor (`amazon_curto/Dockerfile`, Chromium do Playwright; o `sudo` pede senha, então nada instalado no sistema). O arquivo de login foi apagado nos dois lados após o import.
- Contêiner `suzuki-amazon-curto` (reinício `unless-stopped`, só em 127.0.0.1:8765, perfil em `~/.suzuki-amazon-srv`); `AMAZON_CURTO_PC_URL` no `~/.suzuki.env` agora aponta para ele (cópia do env antigo em `~/.suzuki.env.bak-antes-amazon-servidor`). Teste real: `amazon._link_curto_pc` devolveu amzn.to.
- PC: serviço parado e partida automática guardada em `~/.suzuki-amazon-pc/suzuki-amazon-link-curto.vbs.desligado` (para voltar: mover para a pasta Inicializar e trocar a URL no env). A imagem oficial do Playwright não baixou (camada chegava corrompida); por isso a imagem é montada a partir do python:3.12-slim.
- Pendente: ver por alguns dias se a Amazon mantém o login vindo do servidor; o vigia avisa (mensagens agora dizem "servidor").

## 2026-12-13 - Slides de produto do carrossel: só o selo com o número, sem etiqueta da loja (sessão do Reel)
- Dono mandou print do Telegram com a etiqueta amarela da loja (LIN CASE, AMAZON...) ao lado do número vermelho e pediu para tirar. `artes/estudio.py`: com o contador do carrossel, só o selo aparece. Carrosséis de 14/12 (celular 10h, beleza 18h) refeitos com isso.

## 2026-12-13 - Selo do número do produto vai para o canto superior esquerdo (sessão do Reel)
- Pedido do dono: o selo vermelho com o número ficava no canto superior direito, escondido pelo contador "2/8" do Instagram, e a pessoa precisa ver o número para comentar QUERO + número. Agora fica no canto superior esquerdo (artes/original.py e artes/estudio.py; na arte de estúdio a etiqueta da loja foi para o lado do selo). Tamanho, cor e contraste iguais. Vale a partir da próxima geração; o resto (capa nova, tema único, preço, legenda, aprovação) não mudou.

## 2026-12-13 - Capa nova do carrossel: foto real de produto + "a partir de R$ X" (sessão do Reel)
- Pedido do dono: os 3 últimos carrosséis (limpeza 12/12, cozinha e organização 13/12) ficaram com 0 curtidas/comentários e a capa era cena genérica. Condição de teste do preço na capa cumprida. Muda só a capa (tema único, aprovação e horários iguais).
- `capa_produto` (artes/capa_achados.py): foto real do produto do lote com mais resolução (fundo = a mesma foto borrada), frase "Achados para X / que valem o clique", chip "a partir de R$ <menor preço do lote, da API na geração>", botão de arrastar. Vale para os temas por categoria; temas sazonais ficam como estavam.
- Merge feito em 13/12 (PR #209, prévia real conferida no servidor e aprovada pelo dono). A capa nova vai ao ar no carrossel de 14/12 10h; medir 3 dias (14–16/12) contra os zerados de 12–13/12. Prompts de cena guardados em `conhecimento/prompts-cenas-capa-por-tema.md`: só gerar se a capa nova responder.
- Ajuste pendente (próxima versão, sem travar o teste): o "a partir de R$ X" vem do produto mais barato, mas a foto é de outro produto (fone x suporte de controle). Corrigir: foto do produto mais barato OU preço do produto fotografado.
- **Para comparar:** capa genérica = carrosséis de 12-13/12 (zerados); capa nova = a partir do primeiro carrossel gerado depois desta entrada. Se em 3 dias a capa nova também ficar zerada, revisar de novo mudando uma variável só.

## 2026-12-12 - Log do aviso de esgotado agora diz o código e o motivo
- Histórico dos 4 canais (8 dias): só o Pegue Promo avisa "esgotado" e todos os 17 cupons avisados já tinham sido postados por nós; os 3 "esgotado de cupom que não postamos" do log eram quase certamente avisos repetidos. O log passou a mostrar `(CODIGO: nunca postado | aviso repetido | registro velho)` para confirmar. Não muda nenhum post.

## 2026-12-11 - Cupom esgotado: posts que ainda usam o cupom são recusados
- Pedido do dono: quando um canal avisa que o cupom acabou, outro canal que ainda não soube não pode gerar post de oferta com esse cupom (ficaria contraditório com o nosso aviso).
- `cupons.marcar_esgotado(codigo, mesmo_sem_post=True)` agora grava o esgotado mesmo de cupom que o nosso canal nunca postou; `encaminhar._processar` recusa post de produto que cita cupom esgotado nas últimas 24 h ("cupom esgotado (X): ignorado"; no chat do dono, avisa). Passadas 24 h o cupom volta a valer (cupom reeditado). Listas de cupons já eram bloqueadas por 7 dias.

## 2026-12-11 - 7 prompts adaptados do Muse registrados (sessão do Reel)
- Nota em `conhecimento/2026-12-11-7-prompts-adaptados-achadinhos.md` (ideias, dor em gancho, roteiro, gancho, legenda, reaproveitar, números). São prompts para usar com uma IA de texto; nada gerado nem publicado. Alinhados com o que já fazemos (QUERO + número, preço da API, tema único, sem #publi).
- Ponto de atenção: o prompt 3 pressupõe mãos demonstrando o produto; IA de vídeo inventa embalagem e a API da Shopee não entrega vídeo (conferido 10/12). Esse formato depende de mãos reais gravadas pelo dono. Só documentação.

## 2026-12-10 - Ponte Telegram-WhatsApp: duas paradas na mesma noite + registro permanente de eventos
- 19:13: o WhatsApp não respondeu ao envio do post 4905 (`WHATSAPP_ENVIO_SEM_RESPOSTA`). A ponte nunca reenvia envio incerto: parou e reiniciou em laço (58x) até o dono conferir o canal; resolvido com `--resolve <chave> skip` (foto não reenviável por esse código). Causa do silêncio do WhatsApp: não provada.
- 22:13: a API do Telegram devolveu 429 e depois 502 e a ponte tratou como fatal (saiu com código 1); o Docker religou em segundos e ela voltou sozinha. Desde ~20:15 havia `ECONNRESET` com o Telegram a cada ~45 min (reconexão automática funcionou). Rede do servidor até o Telegram testada em seguida: normal.
- Novo `ofertas/vigia_ponte.py` (rodado de minuto em minuto pelo `servidor.py`): copia só eventos relevantes do log da ponte para `~/.suzuki-ponte-eventos.jsonl` com hora, reinícios e teste de rede. Só lê, não alerta. Ver: `.venv/bin/python -m ofertas.vigia_ponte 6`.

## 2026-12-10 - Regra do dono: carrossel de UM tema só, nunca mistura (sessão do Reel)
- Regra obrigatória (dono, 10/12/2026): um tema por carrossel; sem produto para fechar o tema, sai um carrossel menor do mesmo tema (mínimo 3), nunca completa com outro tema; sem 3, não gera e avisa.
- Código: tirei o "carrossel normal" misturado que sobrava quando nenhum tema fechava (`postar_carrossel.gerar`); agora escolhe o tema com mais produtos. Testes ajustados (mínimo 3). Resto (foto real, preço da API, QUERO + número, sem #publi, Aprovar no Telegram) igual.

## 2026-12-09 - Link curto da Amazon: serviço do PC passa a reiniciar sozinho (sessão do Reel)
- Dono viu "INCIDENTE | Link curto Amazon" com o PC ligado: o `pythonw` do serviço tinha morrido às 08:39 (log sem erro final) e ninguém o subiu. Reiniciei, o servidor confirmou (teste de verdade com a Amazon: ok) e o login seguia válido.
- Feito no PC (com ok do dono): a partida automática agora é `suzuki-amazon-link-curto.vbs` (Inicializar) que roda oculto `~/.suzuki-amazon-pc/servico-loop.cmd`: roda o serviço com `python.exe` gravando saída e erros no `servico.log` e, se ele parar, escreve o código de saída e sobe de novo em 10 s. Testado matando o processo: voltou sozinho. Modelo em `pc/amazon_curto_pc_servico-loop.cmd.exemplo`.
- Pendente: se cair de novo, o motivo agora fica no log (antes `pythonw` engolia o erro).

## 2026-12-10 - Pesquisa "Melhor IA para Instagram" do dono registrada (sessão do Reel)
- Nota em `conhecimento/2026-12-10-melhor-ia-para-instagram-pesquisa.md` (preços/licenças não conferidos). Confirma o que já fazemos (foto real do produto, preço como texto por código, Reel com zoom suave e legenda). Alertas: IA de vídeo falha em mão segurando objeto; planos grátis de Kling/Firefly/OpusClip/Pika/Leonardo não publicam; Sora foi encerrado. Nenhum gasto novo recomendado. Só documentação.

## 2026-12-10 - Pesquisa "Roteiro e voz para Reels" do dono registrada (sessão do Reel)
- Nota em `conhecimento/2026-12-10-roteiro-e-voz-para-reels-pesquisa.md` (preços/licenças são da pesquisa, não conferidos). Pontos que tocam o projeto: voz Piper faber é CC0 (ok comercial; conferir o arquivo), preço falado por extenso (já fazemos), 55-60 palavras/20 s, frameworks HSO/PAS/BAB, ElevenLabs só pago (Starter ~US$ 6) tem licença comercial: gasto só com o ok do dono.
- Pendente (espera o dono): ok para o fluxo de Reel (geração, aprovação no Telegram, publicação) e instalação da voz Piper no servidor com ele presente.

## 2026-12-09 - Carrossel: ajustes depois da prévia real do dono (sessão do Reel)
- Dono mandou print do carrossel "Achados para a cozinha": ainda faltava parte do guia. Agora: (1) produtos ordenados com o MAIOR DESCONTO primeiro (relatório: abrir com o mais forte); (2) o número do produto aparece num círculo vermelho (é o que a pessoa comenta), no lugar de "3 / 6"; (3) último slide diz COMENTE "QUERO" + o número do achado (antes: "pra receber o link"); (4) cozinha barra sabonete/artesanal/resina (uma forma de sabonete tinha entrado).
- Limite que continua: a foto vem da loja e às vezes é arte do vendedor com texto e preço próprio (o guia pede foto limpa do anúncio); filtrar isso pede checagem de imagem, ainda não feito.

## 2026-12-09 · Piloto de Reel com produto do canal

- Selecionada a Mondial OM-02 da postagem 4482. A Amazon mostrava R$ 114,90 na consulta e a Mondial confirma duas porções por preparo.
- Capa criada no Canva por importação e prévia local de oito segundos com fotos oficiais, voz Faber e SRT para edição no CapCut. Montagem no editor desktop ainda sem validação.
- [Fluxo para repetir o piloto](conhecimento/2026-12-09-do-telegram-ao-reel.md). O material está em revisão local.

Formato de cada entrada (poucas linhas, sem enfeite):

```
## 2026-12-11 · local (Trial Reels conferido)
- Conferido a pedido do dono: Metricool publica Trial Reel, mas o Instagram exige ~200 seguidores (conta profissional; fontes divergem, uma diz 1.000). Com 2 seguidores não vale tentar agora. Retomar ao chegar a ~200. Detalhes na nota `2026-12-11-reels-de-teste-trial-reels-variacoes.md`. Nenhum código mudou.

## 2026-12-11 · local (estudo: Reel sobre Trial Reels e variações)
- Feito: nota `conhecimento/2026-12-11-reels-de-teste-trial-reels-variacoes.md` (1 Reel em francês, UMA FONTE, propaganda de ferramenta). Ideia útil: testar 2 ganchos no mesmo vídeo; não seguir 300 variações/mês, postar de hora em hora nem dar login do Instagram a terceiros.
- Pendente (dono): conferir se Trial Reels vale (Instagram/Metricool) e se testamos 2 ganchos de 1 Reel por semana. Nenhum código mudou.

## 2026-12-09 - Carrossel com TEMA ÚNICO por categoria (sessão do Reel)
- Dono: "achei que você ia seguir as orientações do Muse... não vi mudança total". O carrossel de 10/12 misturava antipulgas, kit de beleza, bola, meia, camiseta e elástico. Agora, sem tema sazonal no calendário, o carrossel roda por CATEGORIA (7: casa, cozinha, beleza, celular, pet, fitness, limpeza; `TEMAS["cat_*"]`, `categoria_do_dia`): só entra produto cujo título tem palavra do assunto (`exige`/`evita`, vale também para canal/Awin/Amazon), até R$ 100, 5 a 6 itens; se faltar produto, tenta a próxima categoria antes de misturar.
- Legenda: 1ª linha "6 achados pra organizar a casa por R$ 211,00" (soma real), lista com preço e desconto, CTA QUERO + número, 4 hashtags do assunto. Capa: foto real rotativa com "Achados para organizar a casa" (sem número). Calendário sazonal e `ate30`/`combo200` seguem como estavam.
- Falta: conferir a prévia real no servidor antes do merge (regra do CLAUDE.md), Reels na rotina seg/qua/sex, enquete/comentário fixado (checar o que a API do Instagram permite).

## 2026-12-09 - Capa dos achados: foto real rotativa, sem repetir fundo (sessão do Reel)
- Dono reprovou a capa azul listrada feita por código e uma arte colorida demais; aprovou o modelo nº 1 (foto real, título à esquerda com barra amarela). `artes/capa_achados.py::capa_foto` (layouts esquerda/faixa/selo/centro) e `postar_carrossel.fundo_rotativo`: os carrosséis ate30, combo200 e sem tema usam `brand/capas/achados-*.jpg` em rodízio por data/turno, nunca o mesmo fundo em posts seguidos; a cada volta completa a foto sai espelhada (5 fundos = 10 posts até repetir). Mais um arquivo `achados-*.jpg` na pasta = mais variedade sem mexer no código. `slide_capa_tema` segue só nos temas sazonais.
- Dono pediu muita variedade: o código só varia o título e o espelho; fundos novos de verdade vêm do Gemini/Codex (prompt B em `conhecimento/prompts-capa-carrossel-codex.md`).

## 2026-12-09 - Link curto da Amazon: serviço do PC se cura sozinho
- Incidente de 08/12 19:55 até 09/12 06:43: o serviço ficou sem gerar link curto e só voltou quando o PC saiu da suspensão (o PC dormiu às 00:35). Nada era registrado no log do serviço.
- `pc/amazon_curto_pc.py`: cada pedido agora tenta direto, recarrega a página e, se falhar, fecha e reabre o Chrome do perfil (o login fica no perfil); registra cada passo com hora em `servico.log`. Testado ao vivo matando o Chrome: recuperou em ~2 s. Sessão da Amazon perdida continua exigindo o comando `login`.
- Copiar `pc/amazon_curto_pc.py` para `~/.suzuki-amazon-pc/` e reiniciar o serviço ao mudar. PC em suspensão também para o serviço (decisão do dono pendente: impedir suspensão).

## 2026-12-09 - Conversor: preço sem ponto de milhar lia só 3 dígitos
- Post "R$ 4981,86 no pix" (TV Samsung, Magalu) saiu como R$ 498,00: a regex de preço aceitava no máximo 3 dígitos antes do ponto de milhar. Corrigido (`_VALOR`) e testado; o dono editou o post à mão.
- Lojas sem conferência de preço (Magalu, Netshoes, Awin) usam o preço do post, então esse erro não era pego. Trava para valor alto proposta ao dono, sem resposta ainda.

## 2026-12-09 - Logo oficial e revisão das capas de Achados
- O dono enviou a nova logo oficial. O PNG passou a ocupar `brand/logo-suzuki-ofertas.png`, com a regra de uso registrada nas instruções e nos prompts de capa.
- Na revisão local, a capa 1 recebeu a marca nova, a 2 ganhou outra composição e a etiqueta da 3 subiu para liberar as sacolas. Prévias para avaliação em `saida/modelos-achados-09dez-v2/`.
- O dono gostou das três revisões e pediu mais opções com artes inéditas. As capas 4, 5 e 6 usam novas cenas de cesta, sacola e caixa com laço. Prévias para avaliação em `saida/modelos-achados-09dez-v3/`.

## 2026-12-08 - Reel Top 3: revisão ponto a ponto (sessão do Reel)
- Dono passou uma revisão do vídeo v2. Conferi os quadros: o gancho JÁ mostrava R$ 54,36 (certo; a soma 10,45+17,01+26,90), o "54,46" da revisão não existe no arquivo. Os outros pontos eram reais e foram corrigidos: abertura falada curta ("3 achados, bora ver!"; o total fica só na tela) e o produto 1 entra em ~2,3 s; nome curto sem repetição ("KNUT Ultra Silver Pérola", `nome_exibicao` tira palavra repetida e "Hair Care" genérico); aviso "Preço sujeito a alteração" subiu no cartão final para longe da legenda (em y 1865 o zoom cortava a borda).
- Pendente: preços vieram do canal; no fluxo real conferir pela API no dia. Reel ainda fora do fluxo diário.

## 2026-12-08 - Reel Top 3: ajustes de ritmo e legenda + 3º PDF do dono (sessão do Reel)
- Prévia real (3 produtos de beleza do canal, voz Faber) ficou com 28 s e a legenda falada em cima da foto. Agora ~25 s (voz 1,3x, folgas menores, fecho mais curto "Tudo isso por R$ X! Comenta QUERO e o número...") e legenda embaixo, abaixo do selo de preço; botão do cartão final cabe na tela.
- 3º PDF do dono ("Prompts de Reels de sucesso", manual para montar à mão): resumo no fim da nota `conhecimento/2026-12-08-guia-reels-sem-aparecer-12-formatos.md`. Nada novo de código por ele.
- Local (Windows): para gerar prévia com voz precisa `PYTHONUTF8=1` (o Piper lê UTF-8); no servidor (Linux) não precisa.

## 2026-12-08 - Reel "Top 3 com total" (formato 3 do guia) (sessão do Reel)
- Dono escolheu o Top 3 com total. Gancho agora "3 achados por R$ 73,35" (`roteiro.gancho_total`; soma real dos preços da API; acima de R$ 100 cada vira "ofertas"); voz: "Olha só: ... por setenta e três reais e trinta e cinco centavos"; fecho falado e cartão final trazem "Tudo isso por R$ X" + "COMENTE QUERO + O NÚMERO". Em cada produto: número em círculo vermelho e desconto (-%) ao lado do preço. Isto substitui a regra de 06/12 de capa sem número.
- Falta: duração-alvo de 15 a 25 s (hoje ~25-30 s com a voz), ligar o Reel ao fluxo diário (seg/qua/sex), achado único, duelo e de/por, preview real com produtos da API no servidor.

## 2026-12-08 - Guia "Reels sem aparecer" (12 formatos) registrado (sessão do Reel)
- Dono mandou o 2º PDF ("mais orientações para ganhar seguidores"): 12 formatos de Reel sem rosto, 7 regras, rotação de 30 dias, medição. Nota em `conhecimento/2026-12-08-guia-reels-sem-aparecer-12-formatos.md`. Só documentação.
- Próximo passo (espera o dono escolher): implementar no Reel o total somado no gancho/tela final, número e desconto na tela, e os formatos achado único, top 3, duelo, ligando seg/qua/sex ao fluxo.

## 2026-12-08 - Relatório de crescimento aplicado ao carrossel e ao Reel (sessão do Reel)
- Dono: "seguir o relatório" nos 5 pontos que batiam com decisões antigas. **Carrossel:** padrão 6 produtos, mínimo 5 (antes 8), temas de Natal/Réveillon limitados a 6; **CTA fixo "QUERO"** (`palavra_do_post` sempre QUERO); legenda com preço e desconto por produto, "Comenta QUERO + o número que eu mando o link" e "Segue @suzukiofertas", sem o "Salve este post" (uma ação só). **Reel:** fecho "Comenta QUERO e o número do achado" e cartão final "COMENTE QUERO + O NÚMERO"; segue com 3 produtos e preço em selo.
- Ainda NÃO feito: Reel 3x por semana no fluxo diário (o Reel nem está ligado ainda), valor total no gancho/capa, capa nova do Codex, enquete diária nos Stories, comentário fixado.
- Efeito imediato: o carrossel das 10h de 08/12 (8 produtos) segue aguardando como foi gerado.

## 2026-12-08 - Relatório e Guia de Crescimento do perfil entra como diretriz (sessão do Reel)
- Dono trouxe o PDF do relatório (8 seguidores, 0 Reels, 28 views de não-seguidores em 28 dias) e pediu para considerá-lo daqui para frente. Resumo e regras em `conhecimento/2026-12-08-relatorio-guia-crescimento-perfil.md`; ponteiro na skill `contexto-redes`.
- Choques com decisões anteriores, **esperam o dono**: carrossel temático de 5-6 itens (vs mínimo 8), 3 Reels/semana de 3-5 produtos (vs 1/dia), preço e total no gancho (vs sem número), CTA fixo QUERO + número (vs palavra alternada). Nada de código mudou ainda.
- Também: o carrossel das 10h de 08/12 foi devolvido de "rejeitado" para "aguardando" a pedido do dono.

## 2026-12-08 - Link curto da Amazon: partida automática oculta no PC + vigia com alerta (sessão do conversor)
- PC do dono: `suzuki-amazon-link-curto.cmd` na pasta Inicializar do Windows roda `pythonw` (sem janela; log em `~/.suzuki-amazon-pc/servico.log`) a partir de uma CÓPIA do script em `~/.suzuki-amazon-pc/` (a pasta do projeto troca de branch). Para atualizar o serviço: copiar `pc/amazon_curto_pc.py` para lá e reiniciar o PC (ou matar o pythonw).
- Vigia no servidor (`ofertas/vigia_amazon.py`, chamado a cada 5 min pelo `servidor.py`): `/saude` do PC faz um teste de verdade (pede o link curto de um produto fixo). 2 falhas seguidas = Telegram "🔴 INCIDENTE | Link curto Amazon" (PC fora do ar, login caído...); voltou = "🟢 RECUPERADO". Estado em `~/.suzuki-vigia-amazon.json`.
- Pedido do dono: ele não monitora o canal; o alerta tem de chegar sozinho.

## 2026-12-08 - Link curto da Amazon pelo PC do dono (sessão do conversor)
- Pesquisa: não existe API da Amazon para link curto (amzn.to/link.amazon só nascem no SiteStripe, logado). Decisão do dono: automatizar o login; NUNCA encurtador de terceiros na Amazon (risco à conta).
- `pc/amazon_curto_pc.py` roda no PC do dono: Chrome com perfil PRÓPRIO (`~/.suzuki-amazon-pc/perfil`), logado uma vez (`login`), e um servidor HTTP na rede de casa (`servir`, porta 8765, token em `~/.suzuki-amazon-pc/token.txt`, só o IP do servidor). `ofertas/amazon.py::_link_curto_pc` pede o link curto a ele (`AMAZON_CURTO_PC_URL`/`AMAZON_CURTO_PC_TOKEN` no `~/.suzuki.env`); PC desligado, sessão caída ou erro: 5 min de pausa e o post sai com o link completo + tag (como antes). O método do cookie ficou só como reserva.
- Testado ao vivo (login feito pelo dono; servidor -> PC -> Amazon devolveu `amzn.to/...`). **Em observação:** quanto tempo o login dura (a ideia é que um perfil só da automação não perca a sessão como o cookie copiado perdia). Se cair, rodar `login` de novo no PC.

## 2026-12-08 - Magalu com link curto (is.gd) (sessão do conversor)
- Dono mostrou que o Pegue Promo divulga a Magalu (geladeira Midea, cupom INFLU100) por is.gd, no mesmo esquema da Netshoes, e pediu o mesmo. `converter_magalu` agora encurta o link da loja `magazinemykesuzuki` pelo is.gd; falhou, sai o link completo. Termos da Magazine Você sobre encurtador não achados (pesquisa sem resultado): risco aceito pelo dono, como na Rakuten.

## 2026-12-08 - Netshoes com link curto (is.gd) (sessão do conversor)
- Dono mostrou que a extensão SuzukiOfertas-Hideki já encurta a Netshoes pelo is.gd (aparece `is.gd/0wqgkM`). O bot agora faz igual: `parceiros._curto_isgd` (gratuito, sem chave) no link da Rakuten; falhou, sai o link completo. Testado ao vivo no servidor: gerou exatamente `is.gd/0wqgkM` (o mesmo da extensão, o is.gd devolve o mesmo código para o mesmo endereço). Só a Netshoes usa is.gd; a Awin usa o tidd.ly da própria API. Risco de termos da Rakuten sobre encurtador: o dono já usa na extensão e pediu.

## 2026-12-08 - Link curto da Awin funcionando (sessão do conversor)
- O link da Nike seguia completo mesmo com o token gravado: o endereço da API estava errado (`/publisher/` no singular dava 404; o certo é `/publishers/`). Teste ao vivo no servidor com a Nike: a Awin devolveu `tidd.ly/...`. Corrigido e com teste do endereço. Vale para Nike, Kabum e as demais lojas da Awin.
- A Netshoes (Rakuten) NÃO passa por esse encurtador: o link dela é o deeplink `click.linksynergy.com/deeplink?...` (ainda longo). Encurtar exige outro caminho (a Rakuten não tem API de link curto como a Awin); ver com o dono se incomoda.

## 2026-12-07 - Capa do carrossel: dono não gostou; prompts para o Codex (sessão do Reel)
- O carrossel das 10h de 08/12 (8 produtos, canal + mínimo 8) ficou aguardando porque o dono não gostou da capa (carrinho sobre fundo azul). Ele vai pedir uma nova ao Codex: prompts (capa inteira e só fundo, paleta da marca, sem número) em `conhecimento/prompts-capa-carrossel-codex.md`.
- Pendente (dono): gerar a capa e salvar em `brand/capas/`; depois, ligar no carrossel (`capa_pronta`/`fundos` em `postar_carrossel.py`) e gerar a prévia. O carrossel de 08/12 10h segue aguardando.

## 2026-12-07 - Carrossel usa o canal Suzuki Ofertas como fonte principal (sessão do Reel)
- Dono: "o canal tem bastante itens para você aproveitar... se usar produtos que já estavam no canal, não republica; posta só dos que ainda não foram". Medido em 07/12: o canal tinha **292 ofertas aproveitáveis em 24 h** (185 Amazon, 82 Mercado Livre, 25 Shopee) e o carrossel só usava ~4: `canal.buscar_ofertas` lia 2 páginas (menos de 1 h do canal, 29 ofertas), `awin.escolher_ofertas(por_loja=3)` cortava para 9 e `MAX_OUTRAS_FONTES = 5`.
- Agora: `canal.buscar_ofertas` lê até passar de 24 h (até 60 páginas; cache de 5 min porque a geração chama 2 vezes), `POR_LOJA_CANAL = 12`, `MAX_OUTRAS_FONTES = 8`. Prévia real no servidor: **8 de 8 produtos vindos do canal**. Awin e Amazon (API) seguem com 3 por loja; a mistura de tipos continua por `cabe`.
- **Não repostar:** produto do canal já era pulado em `aprovar_e_publicar`; agora também o produto que NÃO veio do canal mas já está nele (mesmo produto pelo título, últimas 24 h): `postar_carrossel.marcar_ja_no_canal` põe `ja_no_canal` e `aprovar_e_publicar.deve_postar_no_canal` não o envia ao canal. Só vai ao canal o que ainda não foi nele.
- Os dois carrosséis das 10h de 08/12 que o dono recusou (6 e 5 produtos) saíram ANTES de mínimo-8 e canal chegarem ao servidor.

## 2026-12-07 - Carrossel: mínimo de 8 produtos, fundo liso completa (sessão do Reel)
- Dono recusou o carrossel das 10h de 08/12 duas vezes (4 e 6 produtos): "precisa ser no mínimo 8 produtos, não menos que isso". As gerações de 21:09, 22:38 etc. eram automáticas do servidor (cada recusa libera nova geração) e usavam o código antigo (Amazon fora, busca com 3 tentativas).
- Agora: (1) `escolher` põe foto com cenário primeiro e usa foto de fundo liso da Shopee, no cartão de estúdio (o mesmo da Amazon), só para COMPLETAR; (2) `MINIMO_PRODUTOS = 8` (menor só se o pedido for menor, ex.: `--produtos 5`): abaixo disso o carrossel NÃO vai para aprovação e o dono recebe UM aviso por carrossel no Telegram com o motivo (marca em `saida/sem-produtos-<id>.txt`); o servidor tenta de novo a cada ciclo. Antes o mínimo era 4. Prévia real no servidor: 8 produtos, título "Ofertas que valem o clique" sem número, visual conferido.
- Decisão do dono tomada na prática: fundo liso da Shopee entra em cartão de estúdio. Se ele não gostar do visual, reverter é só tirar a linha que acrescenta os de fundo liso (`com_cenario + [...]` em `escolher`) e aceitar mais avisos de "não gerado".

## 2026-12-07 - Título do carrossel sem número de produtos + por que saem poucos produtos (sessão do Reel)
- Dono: "eu tinha dito para não ficar mencionando o número de produtos, apenas a frase". O carrossel ainda saía "5 ofertas que valem o clique". Agora `TITULOS` e os títulos dos temas `ate30`, `combo200` e `escolar` não têm `{n}` (ex.: "Achados até R$ 30", "Ofertas que valem o clique"); o teto de preço do tema continua (é o tema, não a quantidade). Testes ajustados.
- PR #176 mergeado depois de prévia real no servidor (worktree do branch, `--prever`, nada enviado): a Amazon entra e o cartão de estúdio fica bom. **Mas a prévia das 10h de 08/12 saiu com só 5 produtos, e a causa não é falha de busca:** a Shopee devolve 160 candidatos e `escolher` só aceita foto "com cenário" (`tem_cenario`); passaram 4 de 50. Sobram os produtos do canal, da Awin e 3 da Amazon. **Decisão do dono pendente:** aceitar foto de fundo liso da Shopee em cartão de estúdio (como a Amazon já aparece) para fechar 8, ou manter só foto com cenário e aceitar carrossel menor. A nova geração das 10h de 08/12 não foi pedida na fila: sairia de novo com 5 e o dono recusa carrossel incompleto.

## 2026-12-07 - Carrossel: Amazon ficava de fora e a busca da Shopee falhava em silêncio (sessão do Reel, a pedido da sessão do conversor)
- **Causa 1:** `amazon.normalizar` não devolvia `comissao_pct`, `vendas` e `avaliacao`; o ranking (`agrupar_repetidos`) levantava `KeyError: 'comissao_pct'` e a fonte Amazon era ignorada em TODO carrossel (desde que entrou). Agora os campos vêm com 0 (a API não os traz), como na Awin e no canal.
- **Causa 2:** a Shopee devolve `System Error 10000` em ~40% das buscas por categoria (medido com chamadas reais no servidor, 07/12); eram 3 tentativas com 2 s fixos e algumas palavras ('garrafa térmica', 'beleza') esgotavam. Por isso o carrossel das 10h de 08/12 saiu com **4 produtos** (o normal é 8; o mínimo aceito é 4) sem aviso. Agora: 5 tentativas com espera crescente e a mensagem real do erro no log.
- **Checagem:** a prévia do Telegram começa com "⚠️ Atenção, saiu com X de Y produtos | falhou: busca 'beleza' na Shopee; fonte amazon (KeyError)" quando algo ficou de fora (nada no topo quando tudo corre bem). O "já existe carrossel" agora vem ANTES das buscas (reiniciar o servidor perto das 10h/18h refazia tudo à toa e gerava o ruído do log; o "código 1" nesses casos é só "nada a fazer", não erro). Teste de contrato: oferta da Amazon passa pelo ranking.
- Efeito visível: com a Amazon funcionando, produtos da Amazon passam a poder entrar nos carrosséis (até 3 por loja). **Pendente:** ver a primeira prévia real no servidor depois do merge; o carrossel de 08/12 das 10h (4 produtos) já está aguardando: o dono decide se aprova assim ou cancela para gerar de novo.

## 2026-12-07 - Repostar produto mais barato dentro das 24 h + recuperação de posts perdidos (sessão do conversor)
- **Decisão do dono (07/12):** o bloqueio de 24 h contra repetir produto vale, EXCETO quando o preço do post novo é menor (mais que R$ 1) que o do último post nosso: aí reposta. O estado guarda o último preço postado (`precos` no arquivo de estado).
- Brigadeiro Flormel (canal pobres, 22:01): não foi bloqueio de 24 h (o produto nem estava no estado); o monitor não deixou NENHUMA linha de log, ou seja, a atualização do Telegram não chegou (mesmo sintoma do cupom de 00:00 de 06/12). Novo: `monitor.recuperar` a cada 2 min (`MONITOR_RECUPERAR_S`) lê os últimos 8 posts de cada canal e trata o que não foi tratado (log: "recuperei um post que não chegou em tempo real"). Não coberto por teste unitário: conferir o log.
- Cupons dentro de lista: lista do ML posta só os códigos novos (já postados nas últimas 24 h saem da lista; se todos repetidos, não posta). Lista de cupons da Shopee é repetida/ignorada pelo texto inteiro (não separa por cupom).
- Visto de passagem: o gerador do carrossel está logando "busca ... falhou (RuntimeError)" e "[amazon] fonte ignorada: KeyError: 'comissao_pct'" (Amazon). Não é do monitor; investigar.

## 2026-12-07 - AliExpress ligado ao conversor dos 4 canais; Netshoes com RAKUTEN_ID (sessão do conversor)
- `ofertas/aliexpress.py`: abre o link do post (inclusive s.click de outro afiliado) até o produto, pede o link de afiliado (tracking do dono) e título/foto oficiais à API de afiliados (assinatura HMAC-SHA256). Preço: vale o do post (a API não traz cupom/preço do app), como Awin/Magalu. **Testado ao vivo no servidor** (produto real: título em português, foto e link s.click saíram). Chaves em `ALIEXPRESS_*` no `~/.suzuki.env`.
- `RAKUTEN_ID` gravado no servidor (id do deeplink, não o SID do painel). `AWIN_API_TOKEN` também gravado: o link curto da Awin ainda precisa ser conferido num post real.
- Pendente: ver o primeiro post real de AliExpress, Netshoes, Nike e Kabum no canal; Reserva/Decathlon (Awin) seguem sem MID.

## 2026-12-07 - Awin com link curto (sessão do conversor)
- Dono achou o link completo da Awin gigante no canal. `parceiros._link_curto_awin` pede o link curto (tidd.ly) à API Link Builder da Awin quando `AWIN_API_TOKEN` está no `~/.suzuki.env`; sem token ou com falha, sai o link completo. **Não testado ao vivo** (formato da API conferido só pela documentação de memória): ver o primeiro post da Nike/Kabum depois que o dono gravar o token.
- Pendentes do dono: gravar `AWIN_API_TOKEN`, `ALIEXPRESS_APP_KEY`, `ALIEXPRESS_APP_SECRET` no servidor; mandar o Tracking ID do AliExpress e um link de Netshoes gerado no painel da Rakuten (o `id=` do link; o SID 4770252 do painel NÃO é o id do deeplink). Depois: conversor do AliExpress e `RAKUTEN_ID`.

## 2026-12-07 - Aviso de cupom esgotado sem mencionar o post (sessão do conversor)
- Dono: o aviso "CUPOM X ESGOTADO" saía como resposta (citando o post do cupom); basta a foto com os dizeres. Agora sai como post solto, sem `responder_a`. Continua juntando avisos que chegam em até 30 s.

## 2026-12-07 - Foto da Magalu: o link do post era um encurtador (sessão do conversor)
- O post do GTA VI (Nerd Ofertas, link ofertou.ai/...-Magalu) saiu sem foto: o PR #167 só buscava a prévia de links já reconhecidos como Magalu, e o encurtador não era. Agora `monitor.foto_oficial` abre o encurtador até a loja e pede a prévia da página final ao Telegram (se falhar, tenta o link original); sem foto, o log diz "sem foto oficial na prévia do link". **Ainda não confirmado ao vivo** que a Magalu deixa o Telegram ver a foto: conferir o log do próximo post da Magalu.

## 2026-12-07 - Posts da Amazon levam o convite do Prime (sessão do conversor)
- Dono: todo post da Amazon termina com "Torne-se Prime, 30 dias de teste !" + o link do Prime dele, como ele fazia na mão. Em `texto_canal` (só `fonte == amazon`); o link está em `PRIME_AMAZON` (env `AMAZON_PRIME_LINK` troca). Outras lojas não mudam. Testes novos.

## 2026-12-07 - Preço escrito sem R$ ("de 159,90 por 63,39") agora é lido (sessão do conversor)
- Post da Amazon (bowls Electrolux): "aplique o cupom de R$26,51 no anuncio / de 159,90 por 63,39". O leitor só entendia valores com "R$", então ignorou o preço do post e saiu o da API (R$ 89,90, sem o cupom do anúncio). Agora `precos_do_texto` também lê números com centavos logo depois de "de" e "por". Resultado: sai De R$ 159,90 / Por R$ 63,39. Testes novos.

## 2026-12-07 - Magalu/Netshoes/Awin: foto oficial pela prévia do Telegram (sessão do conversor)
- Dono: posts da Magalu saíam só com texto (a imagem do post tem logo de outro canal, e essas lojas não têm API com foto). A Magalu mostra captcha ao servidor (não contornamos). Agora o monitor pede ao Telegram a prévia do link (`GetWebPage`, og:image da loja) e usa essa foto quando a do post não serve. Se a prévia não trouxer foto, o log diz "sem foto oficial na prévia do link" e o post ainda sai só texto. **Não testado ao vivo**: conferir no próximo post da Magalu; se o log reclamar, pensar em outra fonte de foto.

## 2026-12-07 - Amazon: cupom da página não gera mais tanta confirmação, e o SIM posta o preço do post (sessão do conversor)
- Dono: a API da Amazon não considera o cupom da página, então o monitor achava o preço do post "errado" e pedia SIM/NÃO demais; e ao tocar SIM saía o preço cheio. Agora, para a Amazon, vale o preço do post até 70% abaixo do da API (`CUPOM_MAX_AMAZON = 0.30`; outras lojas seguem 40%), e quando ainda pergunta (desconto maior ou preço que mudou), a prévia já mostra o preço do post e o SIM publica exatamente esse. Outras lojas: o SIM segue postando o preço da loja. Testes novos.

## 2026-12-06 · local (estudo: mais 3 vídeos, voz de IA e Remotion)
- Feito: mais um vídeo de Remotion (agora 4 criadores, CONFIRMADO) na nota do Remotion e nota nova `conhecimento/2026-12-06-voz-ia-elevenlabs-vs-piper.md` (Reel da voz "Adão" da ElevenLabs + vídeo de 2023 desatualizado + preços de blogs). Plano grátis da ElevenLabs não tem licença comercial; Starter ~US$ 6/mês (a conferir no site oficial). Piper segue como voz do Reel.
- Pendente (dono): se quer comparar Piper x ElevenLabs (gasto novo, custo avisado antes; conta criada por ele). Nenhum código mudou.

## 2026-12-06 · local (crítico de nota: anotado para o futuro)
- Decidido (dono): **deixar para depois** o "crítico" que dá nota ao gancho/fala do Reel e do carrossel antes da prévia ir ao Telegram (reescreve até 3x; se não passa, avisa em vez de mandar). Motivo: ainda há pouco volume de Reels reais para saber se ajuda. Não muda o Aprovar.
- Retomar quando houver ~10 Reels/carrosséis reais na prévia (junto com o checklist do carrossel). Só implementar com ok do dono (muda o que ele vê). Detalhes em `conhecimento/2026-12-06-live-automacao-e-ffmpeg-com-agente.md`.

## 2026-12-06 · local (estudo: live de automação e FFmpeg com Codex)
- Feito: nota `conhecimento/2026-12-06-live-automacao-e-ffmpeg-com-agente.md` (2 vídeos, UMA FONTE; da live de 92 min li só trechos). Útil: "crítico" que dá nota ao roteiro antes de entregar (gancho 8+, reescreve até 3x, senão avisa o humano) e FFmpeg com agente (comprimir, tirar ruído, volume, cortar silêncio).
- Pendente (dono): se quer o crítico de nota na prévia do Reel/carrossel (mexe no que ele vê, então só com ok). Nenhum código mudou.

## 2026-12-06 · local (teste do Remotion para o Reel base)
- Feito (a pedido do dono): molde de Reel no Remotion em `experimentos/remotion-reel/` (não usado pelo servidor). Render de 19 s em 32 s, custo zero; trocar o JSON de produtos/preços gerou outro Reel com o mesmo molde. Licença conferida: grátis até 3 pessoas. Resultado e limites na nota `2026-12-06-videos-de-ia-com-agente-codex-remotion-para-reels.md`.
- Pendente (dono): decidir se o Remotion vira o gerador do Reel base (exige Node + Chromium no servidor, só com o dono presente) ou se seguimos no FFmpeg/Pillow.

## 2026-12-06 · local (estudo: 11 vídeos de vídeo com IA no Codex/Remotion)
- Feito: nota `conhecimento/2026-12-06-videos-de-ia-com-agente-codex-remotion-para-reels.md`. Remotion (aberto, grátis, o agente monta o vídeo por código; o mesmo molde roda com preço/oferta novos) aparece em 3 criadores; plugins pagos (Topview, Pollo, Higgsfield) são UMA FONTE e com link de afiliado. O arquivo local era o carrossel das 5 regras, já estudado. As 2 lives da DIO (3 h) são aula de programação: só li a descrição.
- Não seguir: postar 8/dia no automático, dar login das redes ao agente, "API ilimitada" revendida, voz clonada de político.
- Pendente (dono): decidir se testamos o Remotion no Reel base (custo zero; precisa Node e conferir a licença) e a conta de API de vídeo. Nenhum código mudou.

## 2026-12-06 - Aviso de cupom de resgate (Nerd Ofertas) não vira produto (sessão do conversor)
- O post "Próximo Cupom 20% OFF Mercado Livre / Resgate válido até 23h59 / Tutorial" (link meli.la do app) saiu como "Uber Gift Card R$ 50" com o texto do cupom: o conversor tratou o link da campanha como produto. Agora, no monitor, post sem preço com "resgate"/"tutorial" + cupom é ignorado (log: "aviso de cupom de resgate: ignorado"). **Pendente (dono):** definir se esses avisos devem sair no nosso canal (e com qual link/imagem nossa).

## 2026-12-07 (13:14) · local (ponte caiu de novo: causa e correção)
- Causa em duas camadas. (1) O WhatsApp invalidou a sessão (23:40 do dia 6: `WHATSAPP_DESCONECTADO` e QR necessário 1 s depois; 13:14 do dia 7: o canal parou de responder e o programa morreu). **Por que o WhatsApp invalida: não provado** (o log não gravava o motivo; hoje a ponte enviou 33 a 61 mensagens por hora por várias horas, mas a queda de ontem veio com pouco volume). (2) Defeito conhecido do whatsapp-web.js 1.34.8: ao recarregar a página ele tenta registrar de novo `onQRChangedEvent` (`Failed to add page binding ... already exists`) e o erro não tratado mata o processo, que entra em loop pedindo QR.
- Correção no servidor (só lá; a pasta da ponte não está neste repositório): `whatsapp.cjs` ignora esse erro de binding duplicado (grava `WHATSAPP_INJECT_DUPLICADO_IGNORADO`), grava o motivo da desconexão (`motivo`) e os eventos `WHATSAPP_ESTADO` / `WHATSAPP_AUTH_FALHA`; `compose.yaml` monta o `whatsapp.cjs` corrigido e `shm_size` foi de 256m para 1g. Backups: `whatsapp.cjs.bak-ponte-20261207` e `compose.yaml.bak-ponte-20261207` (rollback: copiar de volta e `docker compose up -d --force-recreate`). Se a imagem for reconstruída, o `whatsapp.cjs` do host continua valendo pelo volume.
- Religado por QR (dono escaneou), `PONTE_ATIVA`, 0 reinícios, fila acumulada publicada. **Pendente:** se cair de novo, ler `motivo` e `WHATSAPP_ESTADO` no log (`docker logs ... | grep -E 'MOTIVO|motivo|WHATSAPP_ESTADO'`) para achar o gatilho real (logout, conflito, volume). Não dá para garantir que o WhatsApp não derrube a sessão; a correção evita o loop e deixa o motivo registrado.

## 2026-12-06 (23:40) · local (ponte Telegram-WhatsApp caiu e foi religada)
- Alerta "INCIDENTE | Ponte | 6 reinícios": às 23:40 (BRT) a sessão do WhatsApp da ponte passou a exigir QR (`WHATSAPP_DESCONECTADO`, assinatura UNKNOWN, recuperação falhou) e o container ficou em loop (12 reinícios). O "RECUPERADO" das 23:44 foi falso. O celular ainda listava o aparelho como conectado: o dono removeu e adicionou de novo. **Causa raiz não determinada** (sessão "zumbi" do WhatsApp Web; nada de rede, memória ou OOM nos logs).
- Correção: `docker compose stop`, depois `docker compose run --rm --no-deps bridge node --env-file=.env session-check.cjs --qr` por `ssh -t` numa aba do Terminal (o menu `menu.sh` opção 2 faz o mesmo, mas não dá para digitar nele pelo Claude), dono escaneou, `docker compose up -d --no-build bridge`. Resultado: `WHATSAPP_SESSAO_E_CANAL_VALIDOS`, `PONTE_ATIVA`, 0 reinícios. A sessão (pasta `state/`) não foi apagada.
- Pendente: confirmar a primeira mensagem real do canal Suzuki Ofertas chegando ao WhatsApp. Se cair de novo, olhar o intervalo entre quedas e se o celular estava sem internet; considerar um aviso mais claro de "precisa de QR".

## 2026-12-06 · local (Reel base em movimento implementado, aguarda ok do dono)
- `reels/listao.py`: gancho e produtos agora em movimento (fundo desfocado da própria foto, zoom lento e CORTE para plano fechado no meio de cada produto), selo de preço pequeno (sem tarja grande) e "Preço sujeito a alteração" no fecho. `movimento=False` volta ao estilo antigo; clipes de IA continuam entrando no lugar da foto. Só `previa_listao.py` usa isso (prévia no Telegram, nada publica). Testes: 23 passando (`tests/test_listao*.py`, `tests/test_reels.py`).
- Capa sem número (dono, 06/12/2026): `roteiro.gancho` agora devolve "Achados do dia" / "TOP achados do dia" / "Achados baratinhos do dia" (barato) ou "Ofertas do dia" / "TOP ofertas do dia" / "Ofertas de hoje" (acima de R$ 100). Não usamos "melhores" (regra do `contexto-redes`). Voz Piper (pt_BR-faber-medium, licença CC0) instalada só neste PC fora do repositório; testes 23 passando.
- Voz escolhida pelo dono: **Faber** (pt_BR-faber-medium, CC0), entre faber, cadu, jeff e edresson. Ajustes (06/12): fala mais rápida (VOZ_VELOCIDADE padrão 1.25, Piper com `--length-scale 0.92` e pausa curta), fala com mais contexto (nome + "Serve para..." + "Sai por R$ X, com Y por cento de desconto" + "Preços sujeitos a alteração" no fecho) e acentos corrigidos na pronúncia (`roteiro.ACENTOS`, ex.: líquido). **Para ligar no servidor:** instalar Piper e o modelo Faber lá (PIPER_MODELO).
- Fala em tom de conversa (dono, 06/12/2026: "parece que o cara tá lendo um roteiro"): aberturas que mudam ("Esse aqui, ó:", "Olha só esse:", "E pra fechar:"), "É pra...", "Tá saindo por...", exclamações, convite "Bora ver os achados do dia!" e fecho "Gostou? Comenta QUERO...". Piper com `--noise-scale 0.75 --noise-w-scale 0.9` (mais variação). Limite: a Piper é uma voz de computador; tom realmente à vontade pede TTS melhor (ex.: OpenAI gpt-4o-mini-tts ou ElevenLabs, centavos por Reel; exige conta e chave do dono, entra no contador).
- **Voz decidida (dono, 06/12/2026): ficar com a Piper (Faber).** ElevenLabs descartado por ora: o plano gratuito não tem licença comercial e o Starter custa ~US$ 6/mês (fontes de terceiros, conferir no site); retomar quando o Reel mostrar resultado. O aviso "Preço sujeito a alteração" fica só escrito no cartão final, não falado. Piper local: modelos em `C:\Users\Suzuki\.piper\` (fora do git); **servidor ainda sem Piper** (PIPER_MODELO), instalar com o dono presente.
- Prévia local de 20 s com 3 produtos reais do cache (preços de exemplo). **Pendente (dono):** aprovar o visual; depois eu gero a prévia no servidor com produtos e preços da API, com voz Piper, e só então liga no fluxo diário (1 Reel por dia).

## 2026-12-06 · local (Reels: decisões e desenho do Reel base)
- Decidido pelo dono: **1 Reel por dia** (não 3); Reel não pode ser "panfleto"; clipe de IA só com custo avisado antes. Canva (plano atual) esgotou o limite de IA com 2 clipes; vidIQ rende ~3 clipes/mês e está zerado até 02/01. A API de afiliado da Shopee não traz vídeo (conferido).
- Desenho do Reel base sem IA e pesquisa de IA de vídeo (Kling/Seedance/Wan/Veo, preços aproximados) em `conhecimento/2026-12-06-desenho-reel-base-1-por-dia.md`. Regra "produto nunca se mexe sozinho" na skill `reel-listao`.
- Pendente: dono decide conta de API de vídeo ou plano Pro do Canva; implementar o Reel base em `reels/listao.py`. Servidor: o `~/.suzuki.env` tem uma linha 16 com cookies colados que o shell lê como comando inválido (limpar).

## 2026-12-06 · local (pesquisa de Reels virais de achadinhos/ofertas)
- Feito: skill `ig-viral` + vidIQ (2 buscas, 10 créditos de 125; sem gasto em R$). 24 Reels de contas pequenas e médias no Brasil; nota em `conhecimento/2026-12-06-reels-virais-achadinhos-e-ofertas-br.md`.
- Achado: o gancho com teto de preço (o nosso "menos de R$ 20") já é o padrão forte; falta produto em uso e problema antes do produto. Nenhum Reel novo foi gerado.
- Pendente (dono): decidir se a próxima versão do Reel parte de foto real recortada (FFmpeg) ou testa clipe de IA (custo avisado antes).
- Atualização (a pedido do dono, "veja os vídeos"): assisti a 8 Reels pelo vidIQ (80 créditos, restam 35 até 02/01; sem gasto em R$). Todos mostram o produto em USO; quase nenhum mostra preço por item (preço vira gancho ou âncora); o nosso Reel de teste (foto de anúncio + tarja de preço) é o "panfleto" que o dono descreveu. Detalhes na "Parte 2" da mesma nota. Não podemos dizer "testei": falta produto em mãos, então a saída é clipe de IA a partir da foto real (custo avisado antes).

## 2026-12-06 · local (avisos de cupom esgotado juntos viram um post só)
- Feito: o monitor espera 30 s (`MONITOR_JANELA_ESGOTADO_S`) ao ver um "CUPOM X ESGOTADO" e junta os que chegarem nesse intervalo em UM post ("CUPONS X e Y ESGOTADOS"), respondendo ao post mais antigo dos cupons. Veio de 2 posts seguidos (4UMELI e MELIB5) às 20:48.
- Pendente: só vale para avisos que chegam em até 30 s um do outro.

## 2026-12-06 - Aviso de cupom esgotado saía sem imagem (sessão do conversor)
- Causa: a checagem de imagem (`imagem_post.limpa`, Claude haiku) respondia MARCA para a tela do Mercado Livre "o cupom esgotou" (campo de cupom com o código), então saía só texto. O prompt agora diz que telas do app/site das lojas e o código de cupom nelas não são marca. Testado no servidor: a imagem do MELIE9 virou LIMPA; imagens com marca continuam MARCA.

## 2026-12-06 - Monitor sem limite de posts por hora (sessão do conversor)
- A geladeira Midea (R$ 2.464) ficou de fora às 19:21 por `limite por hora` (10). Esse teto era meu (PR #118, 05/12), nunca aprovado pelo dono; o Telegram não limita canal por hora. **Decisão do dono: tirar o limite** (`max_por_hora: 0` = sem limite em `monitor_canais.json`). Continuam: produto repetido em 24 h, preço divergente pede SIM/NÃO.

## 2026-12-06 · local (experimento: checklist do carrossel)
- Feito: `conhecimento/checklist-carrossel.md` (5 itens de olhar, a partir das 5 regras) e uma linha no `CLAUDE.md` mandando usá-lo ao conferir a prévia. Nenhum código, botão ou aprovação foi alterado. Formato 1080x1350 já tinha teste.
- Decidido (dono): experimentar. Depois de ~5 carrosséis, anotar aqui quais itens falham mais antes de propor mudança de arte.

## 2026-12-06 · local (estudo de imagens do dono)
- Feito: primeira gravação de tela do dono lida com a skill `watch` (motor local, pasta `D:\Cursos\Instagram`): carrossel "5 regras" de design. Nota: `conhecimento/2026-12-06-carrossel-5-regras-flopa-vs-viraliza.md`. Já usamos 1080x1350.
- Decidido: para carrossel/imagem, melhor o dono mandar capturas de tela de cada slide no chat; vídeo vai por arquivo em `D:\Cursos\Instagram` (o chat não recebe vídeo e o bot só abre links).
- Pendente: dono decide se usamos as 5 regras como checklist da prévia.

## 2026-12-06 - Posts de cupom não esperam os 45 s (sessão do conversor)
- Dono: cupom que saiu ou esgotou não precisa aguardar. `encaminhar.post_de_cupom` (esgotado, lista de cupons do ML, cupons da Shopee) faz o monitor pular a espera; só oferta de produto espera.

## 2026-12-06 - Monitor espera 45 s antes de copiar + "Cupom: 200" (sessão do conversor)
- Dono: os canais editam o post logo depois de publicar e o bot já tinha copiado a versão antiga (Pegue Promo, almofada: saiu "Cupom: 200"). Decisão do dono: **esperar um pouco antes de publicar** (`MONITOR_ESPERA_S`, padrão 45 s; relê o post depois da espera; post apagado não sai; aviso de cupom esgotado não espera). Se mesmo assim ainda houver edição, aí fazer o esquema de editar o nosso post (ouvir MessageEdited).
- Linha "Cupom: <só número>" não é mais copiada como cupom.

## 2026-12-06 - Preço "R$ 18 CADA" não vira preço do conjunto (sessão do conversor)
- Post do Pegue Promo: "R$ 18 CADA" + "R$ 54 à vista" (3 frigideiras). O conferidor pegou o menor valor (18) e acusou "diferença grande demais". Agora valores seguidos de "cada"/"por unidade" são ignorados em `precos_do_texto`. Teste novo.

## AAAA-MM-DD · quem (local/nuvem/servidor + assunto)
- **02/12 (nuvem) — Amazon Creators API (`amazon-creators`).** Pedido da sessão "cena de uso", feito porque é só código e custo zero. `ofertas/amazon.py` pela doc oficial (token LwA `api.amazon.com`, versão 3.1 inclui BR; `POST creatorsapi.amazon/catalog/v1/searchItems`; marketplace `www.amazon.com.br`; 1 req/s). Entra em `_outras_fontes` junto de canal/Awin. **Desligada** sem `AMAZON_CREATORS_CREDENTIAL_ID/SECRET`, `AMAZON_CREATORS_VERSION` (padrão 3.1) e `AMAZON_PARTNER_TAG` (lista vazia, nada muda). Liberei `affiliate-program.amazon.com` na rede da nuvem (dono aprovou no app). **Pendente:** dono gravar as chaves só no servidor; depois, prévia real com produtos da Amazon. Campo do título (`itemInfo.title.displayValue`) é o padrão da PA-API; conferir na primeira resposta real.
- Feito: ...
- Decidido (e por quem): ...
- Pendente / quem precisa agir: ...
```

---

## 2026-12-06 · local (virada para o canal aberto Suzuki Ofertas)
- Feito (com OK do dono): `TELEGRAM_CANAL=@SuzukiOfertas` e `TELEGRAM_BOT_TOKEN_CANAL` (`@Suzukimonitor_bot`) no `~/.suzuki.env`; `suzuki-autopost` reiniciado (monitor ouvindo 4 canais); ponte do WhatsApp passou a ler o canal Suzuki Ofertas (`TELEGRAM_CHANNEL_ID` no `.env` dela). Cópias de segurança com token apagadas. Para voltar ao teste: `TELEGRAM_CANAL` e `TELEGRAM_CHANNEL_ID` de volta ao Suzuki Lab e reiniciar os dois.
- Aprendido: sem sudo no servidor; reiniciar o autopost = `kill` no MainPID (systemd sobe de novo e relê o `.env`). O reinício automático por código novo mantém o ambiente antigo (exec), então mudança de variável exige `kill`.
- Pendente: confirmar o primeiro post real no canal aberto e a chegada no WhatsApp.

## 2026-12-06 · local (bot que publica no Suzuki Ofertas)
- Feito: o dono criou `@Suzukimonitor_bot` (admin do canal Suzuki Ofertas, só postar) para o **monitor dos 4 canais** publicar no canal aberto. `telegram_bot.py`: posts no canal passam a sair por `TELEGRAM_BOT_TOKEN_CANAL` se existir; conversa com o dono e botões ficam no `@SzkResposta_bot`. Sem a variável, nada muda. Teste novo em `tests/test_telegram.py`. Na máquina local falham 5 testes que já falhavam antes (3 de `test_telegram` com texto da oferta, 2 de `test_artes` por fonte do Windows).
- Engano meu: montei uma 2ª cópia do worker de encaminhar para esse bot; era o serviço errado. Parada; o worker de teste segue igual.
- Pendente (dono): gravar o token no servidor; depois `TELEGRAM_CANAL=@SuzukiOfertas` e a ponte do WhatsApp para o canal novo. Ver `conhecimento/bots-e-servicos.md`.

## 2026-12-06 · local (mapa de bots e serviços)
- Feito: `conhecimento/bots-e-servicos.md` (qual bot faz o quê, onde roda, canais, plano de migração Lab → Suzuki Ofertas). Descoberta: `@SuzukiAuto_bot` é o bot da ponte do WhatsApp (não está livre; não revogar). Dono decidiu criar um bot novo de produção para o worker. Ler esse arquivo antes de mexer em qualquer bot.
- Pendente: dono cria o bot novo e me diz o nome; token só no terminal do servidor.

## 2026-12-06 · local (ponte Telegram–WhatsApp e worker com canal privado)
- Feito: causa do "reinicia toda hora" = o `suzuki-mobile-worker` (código em `SuzukiOfertas-AgenteAutomatico`, só local) exigia canal público `@SuzukiLab`; com o canal privado caía a cada poucos segundos (892 reinícios). Correção: o worker aceita o ID numérico do canal privado vindo da variável `SUZUKILAB_CHAT_ID` (só no `compose.yaml` do servidor, fora do repositório), imagem nova `suzuki-mobile-worker:privado-20261206` (derivada da anterior, só o arquivo do worker trocado). Resultado: rodando, 0 reinícios, sem erro. Backup do compose: `compose.yaml.bak-antes-canal-privado`; voltar = imagem `retry-45bce286208b`.
- Ponte WhatsApp (`hideki-bridge`): sem reinício, no ar; fila limpa por mim antes (backup `queue.json.bak-antes-limpeza-20261205`), nada pendente. Política de reinício dela ficou `no` (a de antes da pausa); religar `unless-stopped` só com o dono ciente.
- Pendente: ao migrar para o canal do Suzuki Ofertas, trocar `SUZUKILAB_CHAT_ID` no compose do worker e o destino na ponte (`.env`) pelo ID do novo canal privado e reiniciar os dois. Conferir se o texto de consentimento do worker ainda fala "@SuzukiLab".

## 2026-12-06 · local (Amazon sem depender do cookie)
- Decidido (dono: "não quero ficar arrumando cookie"): o post da Amazon nunca depende da sessão da SiteStripe. Com sessão boa sai `amzn.to`; caída, sai o link completo com a nossa tag, sem aviso ao dono (só linha no log) e sem atraso (30 min sem tentar de novo depois de uma falha).
- Não dá para renovar o cookie sozinho: ele nasce no navegador do dono (ler o cookie do Chrome está bloqueado) e a Amazon derruba a sessão ao ser usada de outro IP. `atualizar_cookie.ps1` segue opcional, só para voltar ao link curto.
- O site mcpdoafiliado só diz que a Amazon converte "só com a tag"; não mostra como faz o link.

## 2026-12-06 · local (troca da conta do monitor + esgotado com imagem)
- Feito: monitor passou para a conta do número de trabalho (login ok nos 4 canais, serviço ouvindo); lembretes de troca apagados. Aviso de "cupom esgotado" agora usa a imagem do post de origem (tela "o cupom esgotou" do ML), salvo se tiver logo/@ de outro canal; o do Pegue Promo das 10:44 tinha saído só com texto.
- Pendente: o dono pode apagar o app e a conta antigos em my.telegram.org; ver o próximo cupom ao vivo no laboratório.

## 2026-12-06 · local (cupom que não replicou)
- Feito: o post de cupom do ML das 00:00 (nerdofertas) não saiu no canal e o log ficou mudo; reproduzindo a mesma mensagem na mão, o código posta certo. Agora o monitor registra qualquer erro do tratamento no log e chama `catch_up` ao conectar (recebe o que saiu com a conexão fora).
- Corrigido de passagem: lista de cupom de Magalu, Amazon, KaBuM e C&A era lida como lista do ML (título e link do ML). Agora só vale se o post citar Mercado Livre/meli.
- Pendente: ver no próximo cupom se o monitor trata ao vivo; se continuar mudo, o problema é a conexão do Telethon, não a regra.

## 2026-12-05 · local (capas sem repetir foto + 8 fundos novos)
- Feito: o dono reclamou que a capa repete a mesma foto. Cada post agora usa um fundo diferente do anterior (rodízio por dia e turno, inclusive 10h e 18h do mesmo dia). Fundo novo = salvar `brand/capas/achados-<cena>.jpg`, sem mexer no código. Gerei no Gemini 5 fundos de achados (cozinha, lavanderia, quarto, escritório, varanda) e 3 de réveillon (champanhe dourado, sacada com fogos, mesa verde e dourado); o réveillon deixou de usar o fundo de achados.
- Decidido (IA): fundos claros demais (banheiro bege, mesa prateada) ficaram de fora, porque o título cream/dourado some neles. Fundo novo precisa ser escuro ou de cor média.
- Pendente: mais fundos de achados (ideal ~14, hoje 6) e de escolar (janeiro); renovar de tempos em tempos. O Gemini às vezes põe balão em forma de número (ano): conferir antes de salvar.

## 2026-12-06 · local (fundos de capa com tema de compra, no lugar dos cenários de casa)
- Feito: o dono achou estranho capa com cozinha/quarto ("tinha que ser algo de oferta, compra"). Troquei os 5 fundos de casa por 4 de compra, feitos no Gemini: caixas de entrega com sacola amarela, carrinho de compras, caixa de presente com etiquetas em branco, três sacolas lisas (azul marinho/royal/petróleo, amarelo e vermelho da marca). Capas de teste conferidas: título legível nos quatro.
- Regra para novos fundos: tema compra/oferta/entrega, sem texto nem marca, metade de cima lisa e escura, sem pessoas. Os de réveillon (champanhe, sacada, mesa verde) ficaram; dois mostram taças: perguntei ao dono se prefere trocar.
- Pendente: ampliar o conjunto (hoje 5 de achados contando o antigo) para não repetir por semanas; escolar (janeiro) sem fundo próprio.

## 2026-12-05 · local (posts de cupom: lista do ML, cupons da Shopee e cupom esgotado)
- Feito: `ofertas/cupons.py`. Lista de cupons do ML vira post do dono (arte do canal dele + link da lista dele); cupons da Shopee viram post com os 2 links de resgate dele (que tambem entram em todo post de produto da Shopee); "cupom esgotado" e avisado como resposta ao post original, so para cupons que o canal postou. Post de produto do ML com cupom sai no formato do dono. Testado nos ~3200 posts dos 4 canais.
- Decidido (dono): trocar os links de lista por um link so (a lista dele). Os links "Valido na lista" dos outros afiliados nao podem ser convertidos: abrem o perfil social e a lista do outro afiliado, com a tag dele. Avisar esgotado, ja que a operacao e automatica.
- Decidido (dono, depois): cupons da Shopee usam a imagem do post de origem (e a tela de resgate do proprio site), sem arte propria; vale a mesma checagem de logo de outro canal.
- Pendente (dono): a lista dele no ML precisa ter produtos validos para os cupons postados.

## 2026-12-05 · local (mais lojas: Awin, Netshoes, Magalu; encurtadores)
- Feito: `ofertas/parceiros.py` converte Awin (Nike, Kabum, adidas, Polishop, LG, Mizuno, Fut Fanatics), Netshoes (Rakuten) e Magalu (Magazine Voce `magazinemykesuzuki`). O bot agora abre encurtadores dos canais (tinyurl, is.gd, tidd.ly, ofertou.ai, pobres.com.br, meli.promo), que antes eram ignorados. Titulo pula manchete em maiusculas.
- Decidido (dono): Nike aprovada na Awin; Netshoes liberada na Rakuten, com cupom nominal `SUZUKI` no lugar do cupom do canal de origem. O SUZUKI e so da Netshoes e so entra quando o canal de origem publicou o cupom nominal dele (codigo na linha); nem toda oferta aceita (10% ate R$ 50, ja subiu para R$ 100; nao vale em produtos com selo Selecao). Nessas lojas nao ha como conferir preco: vale o preco do post.
- Pendente (dono): `RAKUTEN_ID` no `~/.suzuki.env` (sem ele a Netshoes responde erro); codigo Awin da Reserva e da Decathlon; dizer se o cupom SUZUKI vale para outras lojas.

## 2026-12-05 · local (monitor ligado; post até 10% mais barato)
- Feito: monitor ligado com 4 canais (login com conta pessoal do dono, temporária até o número do trabalho). Descoberta: o Mercado Livre mostra preço menor para quem está logado (ex.: R$ 176,26 contra R$ 185,53 sem login).
- Decidido (dono): no encaminhamento manual, post até 10% mais barato que o preço público posta direto com o preço do post (desconto de conta); mais que isso, ou post mais caro, pergunta.

## 2026-12-05 · local (configuração do Instagram conferida)
- Feito: dono conferiu no app do @suzukiofertas: "Limitar interações" já estava desativado; "Compartilhamento e reutilização" já estava quase todo ligado (Stories, posts e Reels reutilizáveis, destaque com produtos). Estavam desligados: Downloads, incorporações de sites e áudio na Meta AI.
- Sugestão (a decidir pelo dono): ligar Downloads e incorporações para facilitar o compartilhamento; áudio na Meta AI fica desligado.

## 2026-12-05 · local (estudo de vídeos)
- Feito: 1 vídeo novo lido (Reel "perfil configurado errado limita o alcance"): `conhecimento/2026-12-05-reel-config-do-perfil-e-palavras-chave.md`. Palavras-chave no vídeo: CONFIRMADO (5+ fontes). Configurações "Limitar interações" e "Compartilhamento e reutilização": UMA FONTE.
- Pendente (dono, 1 minuto): conferir no app do Instagram se "Limitar interações" está desligado e "Compartilhamento e reutilização" ligado.

## 2026-12-05 · local (monitor confia no preço do post; SuzukiLab privado)
- Decidido (dono): no monitor em tempo real, o bot sempre confia no preço do post, porque a API da Shopee não mostra Pix nem cupom. Se a loja estiver mais barata, vale a loja; se a diferença passar de 40%, pergunta. O encaminhamento manual continua conferindo.
- Feito: o valor parcelado ("R$ 1.989 em até 10x") deixou de ser lido como "De". O SuzukiLab virou privado: o bot passou a postar pelo ID gravado em TELEGRAM_CANAL no servidor (#121).

## 2026-12-05 · local (skill `/entregar`)
- Feito: `.claude/skills/entregar/SKILL.md`: testes, diário, PR, merge e limpeza segura da própria branch/worktree (nunca `main`, `claude/autopost-dados`, `-D`, `--force` nem `stash`; dúvida = não apagar).
- Decidido (dono): criar a skill, com as travas de limpeza.
- Pendente: usar em uma entrega real e ajustar se algo atrapalhar.

## 2026-12-05 · local (estudo de vídeos)
- Feito: 1 vídeo novo lido (Reel "skill autopilot" no Claude Code): `conhecimento/2026-12-05-skill-autopilot-fluxo-de-desenvolvimento.md`, UMA FONTE.
- Pendente: dono decide se quer uma skill curta `/entregar` (testes, PR, merge, diário, limpeza de branch/worktree); nada criado.

## 2026-12-05 · local (imagem do post de origem)
- Feito: `ofertas/imagem_post.py`. A imagem que vem no post (encaminhado ou do monitor) é conferida pelo Claude do servidor (haiku, sem custo extra, ~8 s). Se estiver LIMPA, entra no post, com a foto da loja de reserva. Com logo, @ ou marca d'água de outro canal, ou com preço escrito na imagem, usa a foto da loja.
- Decidido (dono): reaproveitar as imagens editadas por IA dos canais de origem, porque costumam ser melhores que a do anúncio, exceto quando têm o logo do canal. É uma exceção à regra de ouro 3 (foto da loja), só para o conversor e o monitor.
- Pendente: validar com posts reais. A checagem foi testada no PC com uma foto limpa e outra com @.

## 2026-12-05 · local (monitor de canais em tempo real)
- Feito: `monitor.py` (thread no servidor, telethon) e `entrar_monitor.py` (login uma vez). O post capturado vai ao conversor em modo automático: sem avisos, sem repetidos, com filtro de desconto e limite por hora (`monitor_canais.json`). Também: Pix da Amazon lido da página pública (#116) e cupom de código postado direto, confiando no post (#117).
- Decidido (dono): replicar canais escolhidos em tempo real, porque cada minuto conta. A conta do monitor é um número do trabalho dele, que ele controla, com verificação em duas etapas e uso só para leitura.
- Pendente (dono): criar a conta, entrar nos canais, gravar `TG_API_ID`/`TG_API_HASH`, `pip install telethon`, rodar `entrar_monitor.py` e mandar a lista de canais. O monitor está desligado até lá (lista vazia).

## 2026-12-04 · local (conversor: testes reais, cupom, Pix e Amazon)
- Feito: ML testado de ponta a ponta no @SuzukiLab (SIM/NÃO e post). Preço sem centavos (#108), cupom copiado do post (#109), link curto da Amazon conferido com a tag, retry no 503 e link limpo `/dp/ASIN?tag=` de reserva (#112, #114), regra do Pix (este PR).
- Decidido (dono): cupom e Pix não dá para validar, então a prévia usa o preço do post, mostra os dois valores e o dono confere no SIM. A sessão da Amazon pode cair: renovar com o cookie da linha `getShortUrl`.
- Pendente (dono): captura automática de canais com conta própria (chip novo num celular parado; api_id/api_hash do my.telegram.org no `~/.suzuki.env`), lista de canais e filtros.

## 2026-12-04 · local (conversor de ofertas encaminhadas)
- Feito: `ofertas/encaminhar.py` (+ `links.py`, `mercadolivre.py`, `converter` em `shopee.py`/`amazon.py`). O dono encaminha a oferta ao `@SzkResposta_bot`; o servidor troca o link pelo nosso, confere o preço e posta no canal no formato dele. Link de loja vai ao conversor; os outros links continuam na fila de vídeos.
- Decidido (dono): substitui o projeto `SuzukiOfertas-AgenteAutomatico`, que travava nas próprias regras. Encaminhar = quer postar. Preço diferente gera prévia com SIM/NÃO, e o SIM posta com o preço novo. Amazon com link curto da SiteStripe. Mesmo bot do autopost.
- Decidido (IA, padrão avisado): tolerância de R$ 1,00. Canal `@SuzukiLab` até o dono aprovar o resultado.
- Pendente (dono): pôr `ML_COOKIE`, `ML_ETIQUETA` e `AMAZON_SITESTRIPE_COOKIE` no `~/.suzuki.env`, testar encaminhando ofertas reais.

## 2026-12-04 · local (cursos de acabamento de Reel e carrossel)
- Feito. Duas aulas transcritas localmente e resumidas em notas sobre ritmo, legenda, enquadramento e destaque de produto e preço.
- Decidido pelo dono. Aproveitar o método como proposta para Pillow e FFmpeg. Business Model Canvas fica fora.
- Pendente. Novo lote só com aval do dono, com FM2S e ChatGPT Complete restritos a prompts, marketing e imagens.

## 2026-12-04 · local (arte do convite aprovada pelo dono)
- Feito: convite "Qual produto você procura?" para status do WhatsApp e canal do Telegram. Estilo aprovado pelo dono: arte inteira pedida ao Gemini com foto real de banco de imagens (Pexels) e texto exato; registrado em `contexto-redes`. O dono posta sozinho.
- Decidido (dono): texto final é o dele ("comenta o que você precisa" / "Que procuramos para você"). Hoje o Canva estourou a cota de geração; Paint e arte em código (Pillow) reprovados.

## 2026-12-04 · local (convite 'Quer pedir um produto?'; estilo de arte)
- Feito: duas artes de convite (status do WhatsApp 1080x1920 e canal do Telegram 1080x1350) com o logo novo (redondo). Dono reprovou o estilo das duas: "parece imagem montada no Paint" (amadora). Registrado em `contexto-redes` (regra: acabamento de designer; usar Canva ou arte pronta do Gemini; pedir exemplos ao dono). O Paint NÃO deve ser usado (um registro anterior dizia o contrário por mal-entendido; corrigido).
- **Pendente:** refazer a arte (Canva), com exemplos do dono; ele ainda não aprovou postar. Decidir se o logo novo substitui o antigo nos carrosséis.

## 2026-12-04 · local (terceiro lote de cursos)
- Feito. Quatorze aulas transcritas localmente. Três notas registram o método orgânico do Low Ticket, o cronograma de Instagram e as tarefas reutilizáveis do Claude.
- Decidido pelo dono. CONFIRMADO exige vídeos distintos. Táticas de automação em massa de interações e compra de seguidores ficam fora do estudo aplicável.
- Pendente. O dono decide se quer testar o calendário de uma semana, um gancho orgânico ou uma tarefa avulsa de pesquisa e rascunho.

## 2026-12-03 · local (segundo lote de cursos)
- Feito. Doze aulas transcritas localmente. A nota de Instagram agora cobre o módulo 4 inteiro do Método Venda no Automático. Master Criativos ganhou uma nota sobre headlines e storytelling de quatro atos.
- Decidido pelo dono. CONFIRMADO exige vídeos distintos. Mudanças de carrossel, legenda e Reel ficam como propostas.
- Pendente. O dono decide se quer testar os ganchos ou a demonstração curta sugeridos nas notas.

## 2026-12-03 · local (primeiro lote de cursos)
- Feito. Quatro aulas transcritas localmente, com duas notas em `conhecimento/` sobre POV e Instagram orgânico.
- Decidido pelo dono. Produto e foto reais da loja, sem rosto ou voz de pessoa real. Mudanças de conteúdo e gastos só como proposta.
- Pendente. O dono escolhe a próxima leva de aulas de Instagram do Método Venda no Automático e Master Criativos.

## 2026-12-03 · local (cursos do dono passam para o Codex)
- Feito: `conhecimento/INSTRUCOES-CODEX-CURSOS.md` com o roteiro para o Codex estudar os cursos do dono no PC e gravar notas em `conhecimento/`.
- Decidido (dono): os cursos serão estudados pelo Codex porque os tokens do Claude só voltam no sábado após as 15h.
- Pendente: dono abre o Codex na pasta do projeto, manda ler esse arquivo e informa o caminho da pasta dos cursos.

## 2026-12-03 · local (teste de vídeo por IA no PC: descartado)
- Testado: Gemini grátis (vídeo exige R$ 24,99/mês), Dreamina no CapCut (créditos 0; 10 s = 1.790) e **Wan2.2 5B local** (Pinokio, GTX 1070: ~22 min por clipe de 2 s, qualidade só razoável; foto de anúncio com texto vira lixo, foto limpa funciona).
- Decidido (dono): **não compensa gerar vídeo no PC dele** (demora e resultado insatisfatório). Wan parado; 24 GB em `C:\pinokiopi\wan.git` podem ser apagados (aguarda OK).
- Mantido: o Reel que ele quer é mão usando o produto, não panfleto (regra em `reel-listao`). **Pendente:** como produzir isso sem o PC dele (IA paga quando o canal crescer, ou outro caminho); nada pago sem aviso de custo. Material do teste em `saida/reel-teste/` (local, não vai ao git).

## 2026-12-03 · local (CapCut conectado; novo estilo de Reel)
- Feito: CapCut instalado pelo dono e operado por computer use (projeto aberto, Reel de teste mudo importado). Pro custa R$ 6,50 só no 1º mês e depois R$ 65,90/mês: seguimos no grátis.
- Decidido (dono): o Reel NÃO é panfleto (foto + preço, igual ao carrossel). Ele quer vídeo de **mão usando/mostrando o produto** ("olha o que eu achei"). Regra gravada em `reel-listao`. **Pendente:** escolher como produzir (IA a partir da foto real, ou filmar de verdade) e custo.

## 2026-12-03 · local (estudo de vídeos)
- Feito: 1 vídeo novo lido (Reel "plano de 100 mil em 30 dias"): `conhecimento/2026-12-03-plano-100-mil-seguidores-em-30-dias.md`, UMA FONTE. Ideia a propor: medir 10 dias e repetir tema vencedor em outro formato (viral vira carrossel).
- Pendente: dono decide se quer testar.

## 2026-12-03 · local (réveillon na segunda e quinta)
- Feito: réveillon passa de terça/quinta para segunda/quinta (10h, 10 a 23/12), para dar mais espaço entre posts do mesmo tema. Decidido (dono).

## 2026-12-03 · local (réveillon só até 23/12)
- Feito: réveillon vai de 10/12 a 23/12 (terça/quinta, 10h); de 24 a 31/12 só achados comum. Decidido (dono): não dá tempo de chegar.

## 2026-12-03 · local (tema às 10h, achados às 18h)
- Feito: `CALENDARIO` agora põe o tema do dia às 10h (pico de audiência no Metricool) e o achados comum às 18h, valendo a partir de 05/12; sexta: presentes 10h, decoração 18h. `CALENDARIO.md` regenerado.
- Decidido (dono: "o que achar melhor"). **Pendente:** comparar o alcance de 10h e 18h no Metricool em ~2 semanas; se igual, pode voltar.

## 2026-12-03 · local (servidor endurecido)
- Conferido e feito com o dono presente: senha do SSH já desligada, `ufw` ativo (SSH só da rede interna), Docker 29.10.0 -> 29.10.1 e `libtiff6` atualizados; ponte e `suzuki-mobile-worker` voltaram sozinhos, autopost ativo. O contêiner antigo `media-b3-a2` (só `sleep`) não voltou: sem uso.
- Decidido (dono): calendário mês a mês (feito em `CALENDARIO.md`, PR #91). Próximo: conferir o calendário de dezembro com o dono.

## 2026-12-03 · local (calendário numa tabela só)
- Feito: regras de dia/tema saíram do código solto e viraram a lista `CALENDARIO` em `postar_carrossel.py` (mesmo resultado, conferido dia a dia de nov/2026 a mar/2027); `CALENDARIO.md` na raiz com a tabela de dezembro e resumo de janeiro; teste confere a tabela.
- Decidido (dono): regras de 03/12 (escolar só jan/fev, réveillon ter/qui desde 10/12 e sex 25/12, Natal nas sextas até 18/12).
- Pendente: fundo próprio de réveillon e de escolar no Gemini; sextas de janeiro (inclusive 01/01) caem no combo, dono decide se 01/01 sai.

## 2026-12-03 · local (escolar só em janeiro; réveillon a partir de 10/12)
- Feito: tema `reveillon` (10 itens até R$ 100, sem bebida, palavra REVEILLON) em terça/quinta (e sexta depois de 24/12) a partir de 10/12; sextas até 24/12 seguem Natal. Escolar só em janeiro e fevereiro.
- Decidido (dono): em dezembro só Natal e réveillon. **Pendente:** fundo próprio de réveillon no Gemini (por ora usa o fundo de achados).

## 2026-12-03 · local (fonte maior nas capas de fundo liso)
- Feito: `slide_capa_foto` agora começa em 132 (letra Anton) nos fundos lisos; fundos com faixa de madeira seguem limitados a 74. Encolhe sozinho se a frase não couber.
- Decidido (dono): tamanho "maior" entre 92/112/132. Vale já na geração das 21h07.

## 2026-12-03 · local (fundos de embrulho e de achados; capa com foto sem tema)
- Feito: mais dois fundos feitos no Gemini com prompts bem diferentes: **mesa de embrulho** (flat lay, ardósia cinza, papel kraft, fitas, alecrim) entrou na alternância dos presentes (natal50/natal100: lareira e embrulho); **achados** (vitrine em azul-marinho e amarelo, sacolas, carrinho, fones; sem texto) para os carrosséis **sem tema**, que antes usavam a capa desenhada por código (reprovada). Agora a capa sem tema é a foto com o título dividido em 2 linhas (`linhas_do_titulo`, 2ª linha em dourado). Se o arquivo do fundo faltar, volta à capa antiga.
- Decidido (dono, 03/12): prompts distintos; fechar a janela "Salvar como" é com ele (Enter ou Esc; cuidado: o Esc também interrompe o comando da IA em andamento).
- Pendente: o fundo de achados é único por enquanto (variar depois); fundo de material escolar (a partir de 20/12).

## 2026-12-03 · local (terceiro fundo: mesa de ceia)
- Feito: fundo **mesa de ceia** (parede verde-floresta, toalha vinho, velas, romãs e tangerinas; sem árvore, lareira ou presentes): `brand/capas/natal-mesa-ceia.jpg`. A decoração agora alterna entre 3 fundos bem diferentes (sala com lareira, azul e prata, mesa de ceia). Capas conferidas renderizadas.
- Observação: a janela "Salvar como" do download volta a cada extração; ela é uma janela do Explorador de Arquivos mas a ferramenta de controle barra o clique ("Claude overlay intercepted"), então não dá para a IA fechá-la. O dono cancela quando passar (ou ignora; não atrapalha o resto). Arrastar a janela do Gemini também é barrado (Explorador só aceita clique simples).
- Pendente: fundo de mesa de embrulho (presentes), escolar e achados; quando o dono estiver no PC.

## 2026-12-03 · local (fundos variados; alternância por data)
- Feito: o dono notou que os fundos do Gemini saíam parecidos. Novo fundo **azul e prata** (sala moderna, árvore branca flocada, janela com neve, parede azul-marinho; sem lareira nem madeira): `brand/capas/natal-azul-prata.jpg`. `fundo_do_dia()` alterna por data entre os fundos de cada tema (decoração: sala com lareira e azul-prata; presentes: por enquanto 1). Regra de prompts variados na skill `contexto-redes`.
- Decidido (dono, 03/12): prompts distintos para o Gemini gerar cenas diferentes.
- Pendente: mais fundos (mesa de ceia verde-floresta, mesa de embrulho kraft, escolar, achados) quando a janela "Salvar como" for cancelada: ela ficou aberta sobre o Gemini e a IA não consegue clicar nela (o dono cancela). Cuidado: ao ler a área de transferência pode haver conteúdo pessoal do dono; usar só o link do Gemini.

## 2026-12-03 · local (biblioteca de fundos sem custo; capa dos presentes)
- Feito: o dono não quer gasto agora (API do Gemini só quando o canal evoluir) e precisa que funcione sem ele no PC. Solução **grátis**: gerar os fundos de capa no app do Gemini (sem texto) **uma vez, com o PC dele ligado**, guardar em `brand/capas/` e reaproveitar; o servidor escreve a frase por cima. Fundos prontos: `natal-sala-sem-texto.jpg` (decoração) e `natal-presentes-sem-texto.jpg` (presentes). Capas dos presentes (natal50/natal100) agora usam a foto: "Ideias de presente de Natal / até R$ X" e "Ainda não comprou / o presente de Natal?" (alternam por data).
- Como extrair a imagem do Gemini (app): Nova conversa → pedido sem texto → compartilhar → link público (na área de transferência) → abrir no navegador do app → `canvas` + `<a download>` → o arquivo aparece em `AppData/Local/Claude-Data/*/downloads-under-way/` (abre como PNG) → salvar em `brand/capas/`. Envio para `127.0.0.1` pela página do Gemini é bloqueado; o Chrome pede aprovação por domínio. Cada extração deixa uma janela "Salvar como" aberta no app (só cosmético).
- Decidido (dono, 03/12): sem custo agora; API de imagem só depois que o canal crescer (custo de referência: cerca de US$ 0,04 por imagem).
- Pendente: mais fundos quando o dono estiver no PC: material escolar (a partir de 20/12), achados normais e variações da sala.

## 2026-12-03 · local (atualização de segurança conferida; imagens sem o PC)
- Feito: o dono colou o log do `upgrade-seguranca`: rodou às 04h20 e terminou com sucesso (só o aviso padrão de "sessões com binários antigos"). Conferi pelo SSH: **sem `reboot-required`**, serviço `suzuki-autopost` ativo, uptime de 1 semana e 4 dias. Pendência de segurança fechada; falta só o endurecimento (SSH sem senha, ufw), com o dono presente.
- Esclarecimento: o SSH do **Git Bash** (ferramenta Bash) não tem a chave e dá "Permission denied (publickey)"; o SSH que funciona é o do **PowerShell** num terminal aberto pela IA (`mcp__terminal__run_in_terminal`, IP da rede de casa, `BatchMode=yes`). A IA não digita no terminal que o dono abriu (só em abas dela).
- Decidido (dono, 03/12): as 18h de hoje publicam mesmo (aprovado); o teste do CTA no celular ele faz depois; imagens do Gemini precisam funcionar **sem o PC dele por perto**.
- Pendente: proposta de gerar os fundos pela API do Gemini no servidor (custo ~US$ 0,04 por imagem, chave só no servidor): espera o "ok" do dono (regra de custo).

## 2026-12-03 · local (CTA padrão = variante da pesquisa)
- Feito: o dono escolheu a variante **"pesquisa"** como padrão do último slide: COMENTE “PALAVRA” / pra receber o link / etiqueta ATENÇÃO / segue o perfil ANTES de comentar pro link chegar certinho. A variante `dono` continua disponível (`variante="dono"`).
- Decidido (dono, 03/12): variante da pesquisa.
- Pendente: conferir no celular do dono se quem não segue cai em "solicitações de mensagem" (a frase promete que o link chega "certinho" para quem segue). Valem já no próximo carrossel gerado (21h07).

## 2026-12-03 · local (CTA do último slide: texto do dono + pesquisa nos perfis)
- Feito: o dono mudou o CTA para **COMENTE “PALAVRA” / pra receber o link / Atenção, já segue o perfil para economizar!** (sem o @) e pediu para pesquisar como os perfis de achadinhos e de **canais de ofertas** fazem. Abri 10 posts no Instagram dele (Chrome, só leitura): dois perfis grandes (13 a 15 mil comentários por carrossel) pedem "COMENTE/DIGITE PALAVRA para receber o link" + "**SEGUE ANTES DE COMENTAR** para a mensagem chegar certa"; canais de ofertas usam "entre no canal (é grátis)", "COMENTE EU QUERO" e "economizar". Nota em `conhecimento/cta-perfis-de-ofertas-2026-12-03.md`.
- `VARIANTES_CTA` (`artes/carrossel.py`): `dono` (padrão, texto exato dele) e `pesquisa` ("ATENÇÃO / segue o perfil ANTES de comentar pro link chegar certinho"), para testar depois com os números do Metricool.
- Decidido (dono, 03/12): texto `dono` como padrão. Pendente: o dono escolhe se prefere a `pesquisa`; conferir no celular dele se quem não segue cai em "solicitações" antes de afirmar isso na imagem.

## 2026-12-03 · local (texto do último slide, versão do dono)
- Feito: o dono ainda não estava satisfeito com o último slide e ditou o texto: **COMENTE “PALAVRA” / que te envio o link / e segue o perfil para não perder ofertas assim**, **sem citar o @** (a pessoa já está no perfil). `slide_final` (estilo azul da marca, logo grande) agora segue esse texto: "COMENTE" grande, a palavra em botão amarelo entre aspas, "que te envio o link" e a chamada para seguir. Conteúdo descido para equilibrar o espaço.
- Decidido (dono, 03/12): esse texto para o último slide de todos os carrosséis; "link" aqui é pedido pelo dono (a regra de não pôr link na legenda continua valendo para o link em si).
- Pendente: nada. Vale no próximo carrossel gerado (o servidor se atualiza sozinho).

## 2026-12-03 · local (último slide novo, estilo A "marca")
- Feito: o dono achou o último slide (CTA) "fraquinho" e o logo pequeno. Criei 3 estilos (`slide_final_forte`: marca, amarelo, foto de Natal) e ele escolheu o **A (azul da marca)**: logo grande (400 px, anel branco e sombra), "QUER RECEBER AS OFERTAS?" em Anton, botão amarelo enorme "COMENTE ___", "e eu te envio no direct", "SALVE PARA COMPRAR DEPOIS" e @suzukiofertas. `slide_final()` (usado por todos os carrosséis) agora devolve esse estilo; os estilos amarelo e foto ficam prontos para usar depois.
- Decidido (dono, 03/12): último slide estilo A para todos os carrosséis.
- Pendente: nada. O servidor se atualiza sozinho: vale já no carrossel que ele gera às 21h07.

## 2026-12-03 · local (decoração só semana que vem; 18h revisto)
- Feito: o dono revisou o carrossel aprovado das 18h de hoje ("8 presentes de Natal até R$ 100", imagem reenviada a ele) e decidiu que a decoração de Natal NÃO se repete nesta sexta (já saiu hoje às 10h): `natal_decor` só a partir de 08/12 (sexta 11/12 em diante). Sexta 04/12: 10h = carrossel normal de achados, 18h = presentes até R$ 100. Diário enxugado (entradas antigas para `conhecimento/diario-ANTIGO.md`).
- Decidido (dono, 03/12): decoração só da semana que vem; o lembrete das 9h (atualização de segurança) ele faz sozinho; "fora do fluxo" (Reel mini-listão, sessão 02, endurecimento do servidor) fica de lado por enquanto.
- Pendente: conferir hoje o post das 10h (primeiro de 18 imagens, limite de 20 da Meta nunca testado; 16 mensagens no canal do Telegram).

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

