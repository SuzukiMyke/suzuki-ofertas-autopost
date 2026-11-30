# Origem das skills `ig-*`

Cópia fiel, sem alterações, das 13 skills do repositório https://github.com/Jakeschincariol/instagram-agent-skill,
commit `d03c56b` (13/09/2026), licença MIT (`LICENSE` nesta pasta). Estão em `.claude/skills/ig-*`.
Código conferido em 30/11/2026: os 6 programas Python não usam rede, nem `eval`/`exec`/`subprocess`; só fazem contas com texto
e gravam um arquivo de saída. As skills são instruções em Markdown e dizem para nunca publicar, nunca fazer login no Instagram
pelo usuário e nunca raspar páginas.

NÃO usar o repositório parecido `postzen-dev/instagram-agent-skill` (publica por um serviço pago de terceiros).

## Adaptação ao nosso projeto (sem mexer nos arquivos copiados)
- Onde a skill manda ler/gravar `~/.claude/instagram/...` (voz, plano, swipe), usar esta pasta: `conhecimento/instagram-agent/...`
  (o diretório pessoal some quando a sessão acaba; o repositório não). `voice.md` é o modelo da voz do perfil, a ser preenchido.
- As regras do `CLAUDE.md` do projeto valem acima das skills: legenda sem `#publi`, sem link e sem explicar a DM; aprovação do dono
  por botão no Telegram; foto real do produto; nada de publicar direto.
- `ig-human` só limpa marcas de texto de IA (travessão, aspas curvas). Não esconde que o conteúdo foi feito com IA: a marcação
  de "criado com IA" do Instagram continua valendo.
