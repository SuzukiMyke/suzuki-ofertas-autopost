# Vídeo com IA dentro do agente (Codex/Claude Code): o que serve para os nossos Reels

Estudo de 06/12/2026 de 11 vídeos que o dono mandou (relatórios no repositório privado de conhecimento, pasta `videos/2026-12-06-*`)
mais 1 arquivo local. Só o que os vídeos mostram e falam; nada foi testado por nós. Marcas: CONFIRMADO = 2 ou mais criadores
independentes; UMA FONTE = um criador só; CONFLITO = divergem.

## O que eram
- **Método com ferramenta de código (grátis):** `4VKYHxomEyg`, `W0QiSVxIKvI`, `DgV9f-xBqmX` (Remotion; o 4º, `5aT9g07_m1w`, também cita Remotion).
- **Plugins pagos que ligam o agente a modelos de vídeo:** Topview (`yUXBrHI7OmE`), Pollo (`UNG05V4VMpg`), Higgsfield (`-L5YpHJ87PE`).
- **Divulgação de ferramenta:** Reel curto de estrutura de produção de vídeo com Claude Code/Codex (`DfnL_UNHOd6`); notícia antiga do Sora (`C3Yp2VVJYjg`, fev/2024, sem uso para nós).
- **Duas lives de ~3 h da DIO** (Canva open source com Codex; agentes com Codex e Claude Code): só li a descrição; são aula de programação, não de Reel. Não estudei o conteúdo.
- **Arquivo local** (`D:\Cursos\Instagram`): é o mesmo carrossel das "5 regras" já estudado em `2026-12-06-carrossel-5-regras-flopa-vs-viraliza.md`. Nada novo.

## 1. Remotion: vídeo montado por código (CONFIRMADO, 3 criadores)
- É um editor de vídeo **aberto e gratuito que o agente opera escrevendo código**: animação de texto junto com a fala, tela dividida,
  zoom no momento certo, cortes, transições. Instala-se pedindo ao próprio agente. O criador de `4VKY...` e o de `W0Qi...` testaram
  o Hyperframes (também aberto) e preferiram o Remotion; FFmpeg faz a parte de áudio/cor.
- **Ponto que mais importa para nós** (`DgV9f...`): o mesmo código roda de novo e **o movimento se repete igual**; dá para trocar
  só o dado (a oferta de 50% para 30%) sem refazer o vídeo, e a identidade da marca fica. É exatamente o nosso caso: preço, produto
  e texto mudam todo dia, o "molde" do Reel fica.
- **Pasta da marca** (logo, cores, fontes, versão clara e escura) consultada em toda animação; uma pasta por projeto (CONFIRMADO, 2 criadores).
  Já temos `brand/` e a paleta.
- **Método de ajuste** (CONFIRMADO, 2 criadores): a primeira versão quase nunca fica boa; pedir **um ajuste por vez, dizendo o segundo
  exato** ("no segundo 14 a legenda cobre o rosto"); dizer quando aprovou, para o agente repetir o que deu certo. Um dos criadores gastou
  ~5 h para chegar ao resultado ("não é apertar botão"); a edição final rodou em ~14 min.
- **Licença (conferida na página oficial de preços do Remotion):** grátis para pessoa física e empresa de até 3 pessoas, uso comercial ilimitado; acima disso é pago. É "código disponível" (source-available), não open source de verdade. Para nós, hoje, grátis.

## 2. Plugins pagos ligando o agente a vídeo de IA (UMA FONTE cada; todos com link de afiliado na descrição)
- **Topview:** com a foto do produto o agente gera 3 variações de anúncio (avatar feminino, masculino, produto), com sincronia labial;
  dá para pedir "analise o gancho, o ritmo e a estrutura deste vídeo viral e crie 3 variações com as minhas mídias". Editor por trecho
  e timeline. Modelos citados: Seedance 2.5, Kling 3.0, MiniMax H3. Plano Pro inclui alguns modelos "grátis".
- **Pollo:** imagem (GPT Image 2.5) → vídeo (Seedance 2.5, até 30 s) → várias cenas com o mesmo personagem → juntar no "director".
  **Boa prática mostrada:** pedir ao agente para **consultar o saldo e informar o custo estimado em créditos antes de gerar**.
  Os cortes saíram secos e foi preciso ajustar na plataforma.
- **Higgsfield:** o criador deixou o agente gerar e postar **8 vídeos por dia, 1 a cada 2 h**, com **teto de 20 créditos por vídeo**
  (e 240/dia). Vídeos de 5 s custam caro; plano mais barato citado US$ 6, o dele US$ 50. Resultado dele: primeiro vídeo 1.200
  visualizações, o seguinte 52; ele mesmo diz que é onda de perfis "esquisitos" e que ainda vai medir. **Sem resultado comprovado.**
- Todos são **demonstrações de quem vende ou indica a ferramenta**; preço e qualidade vêm só deles.

## 3. Padrão de comunicação (CONFIRMADO, 4 criadores)
Quatro dos vídeos fecham com **"comente PALAVRA que eu te envio"** (REMOTION, CÓDIGO, VÍDEO, "eu quero"), entregando o material por
mensagem. É o mesmo mecanismo do nosso fecho "Comente QUERO" e do link na DM. Ganchos vistos: "Para tudo, ...", "Você sabia que
dá para...", "Um pedido já pode acionar uma produção inteira...", mostrar o antes e depois lado a lado nos primeiros segundos.

## 4. O que NÃO seguir
- **Postar 8 vezes por dia, em conta nova, no automático** (decisão do dono: 1 Reel por dia; conta nova com excesso é apontada como risco).
- **Deixar login e senha das redes ligados ao agente** (Higgsfield): contra a nossa regra de segredos e de aprovação humana (Telegram).
- **Revendedor de "API ilimitada" do Codex/Claude por R$ 19,90** e **voz clonada de político real para viralizar** (`5aT9g07_m1w`):
  risco de conta, de termos de uso e de enganar o público. Não usar.
- Influenciador virtual "esquisito" e vídeo sem produto real: contra a regra "produto sempre real".

## O que PODERIA mudar (só proposta; nada foi alterado)
1. **Teste com Remotion no Reel base** (custo zero): refazer o Reel do dia como molde animado (zoom lento, texto palavra por palavra,
   preço vindo da API) para comparar com o FFmpeg/Pillow atual. Ganho possível: texto animado e transições mais simples; já fazemos
   render por código, então o ganho não é grande. Precisa instalar Node no PC/servidor e conferir a licença: decisão do dono.
2. **Clipe de IA a partir da foto real, com teto por vídeo:** copiar a boa prática do Pollo/Higgsfield (estimar o custo antes e limitar
   créditos por vídeo) no nosso contador, quando o dono liberar um item pago. Já há as opções de preço na nota
   `2026-12-06-desenho-reel-base-1-por-dia.md`; estes vídeos não trazem preço melhor que o que já levantamos.
3. **Método de ajuste ao revisar Reel:** registrar o ajuste pedido com segundo e motivo, e o que o dono aprovou, na skill `reel-listao`
   (já tem o registro de reprovações; falta o de aprovações).
4. **Variações a partir de um Reel viral:** pedir ao modelo para analisar gancho/ritmo/estrutura (Topview) é o que já fazemos com
   `ig-viral`; manter só estrutura e gancho, nunca copiar nem reeditar o vídeo de outro criador.

Não criei skill nova: o método ainda não foi testado por nós. Se o teste do item 1 funcionar, vale uma skill `reel-remotion`.

## Teste feito em 06/12/2026 (resultado)
- Molde de Reel vertical no Remotion em `experimentos/remotion-reel/`: gancho, 3 produtos (zoom lento, nome, selo de preço pequeno, legenda
  palavra por palavra) e fecho com "Preço sujeito a alteração". Fotos de exemplo, não produtos reais.
- Instalação: `npm install` e pronto (Node 24 já havia). Render de 19 s em **32 s** (10 MB), sem custo. Trocar os dados por um JSON (outro gancho,
  2 produtos, outros preços) gerou outro Reel com o mesmo molde em ~30 s: **o ponto de "molde fixo, dado novo" funcionou**.
- Sem voz nem música (a voz Piper e a trilha continuariam vindo do `reels/` atual). Falta: encaixar voz/legenda sincronizada, clipe, e decidir
  se vale trocar o FFmpeg/Pillow (que já funciona no servidor) por isto. Ganho real: animação de texto e transições bem mais fáceis de escrever e ajustar.
- Risco: Node e Chromium no servidor Ubuntu (mudança no servidor: só com o dono presente).

## Complemento: 4º vídeo sobre Remotion (`jMRw4xbLcTo`, 21 min, mais tarde no mesmo dia)
- Mesmo método dos outros: instalar o Remotion como plugin dentro do Codex, **uma pasta por projeto**, imagens com nome simples na pasta e citadas no pedido,
  pedir **cena a cena com duração em segundos** ("essa cena dura 2 s; ao fim os logos saem um para cada lado") e corrigir com **captura de tela marcada** apontando o problema.
  Ele também diz que "só dá certo com permissão": deixa acesso total porque o PC é só para IA e recomenda revisar permissões em PC pessoal.
- Mostra um erro típico: ao mexer numa cena o agente mudou outra (texto em 3 linhas); foi preciso pedir "mantenha o resto como estava".
  Regra para nós: ao pedir ajuste de Reel, dizer o que NÃO pode mudar.
- Com isso o Remotion passa a ter **4 criadores independentes** (CONFIRMADO). O criador vende curso; é demonstração, sem resultado de audiência.
