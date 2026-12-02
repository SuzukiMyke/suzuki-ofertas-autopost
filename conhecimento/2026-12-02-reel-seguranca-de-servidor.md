# Reel "servidor aberto na internet" (segurança de servidor), 02/12/2026

Fonte: 1 Reel de Instagram (1 min 30 s) de um criador de conteúdo de programação, enviado pelo dono em 01/12/2026. **UMA FONTE.**
Assunto fora do nicho de ofertas; vale por dois motivos: (1) o servidor do projeto é um servidor na internet e (2) mostra uma estrutura de Reel que funciona.
Os números dele (robô em 74 s, "9 mil tentativas em um dia") são do próprio criador e **não foram verificados**.

## Estrutura do Reel (método, não conteúdo)
1. **Gancho em forma de experimento** nos primeiros 5 s: "E se você deixasse X sem contar pra ninguém? Eu deixei. Em 74 segundos já tinha robô."
   Pergunta + resultado com número específico.
2. **História em ordem**: o que ele fez, o que aconteceu, por que aconteceu (explicado em 3 passos curtos), o que ele fez para se proteger.
3. **Fecho com lista curta de ações** e dois pedidos: "me segue" e "manda pra quem acabou de pôr o primeiro aplicativo no ar" (compartilhar com um alvo claro).
4. **Legenda repete a lista** (convite a salvar), com fontes e aviso de que endereços e imagens são exemplo.

## Checklist de segurança que ele cita (UMA FONTE; conferir com a documentação oficial antes de agir)
- Abrir só as portas necessárias; liberar o SSH antes de ligar o firewall.
- Entrar por chave SSH, não por senha.
- Não deixar o arquivo `.env` em pasta servida pelo site.
- Porta publicada pelo Docker pode pular o firewall (UFW); API do Docker nunca aberta e sem proteção.

## O que PODERIA mudar no projeto (proposta, nada aplicado)
- **Servidor:** conferir esses 4 pontos (senha SSH desligada, `.env` fora de pasta pública, portas abertas, Docker). Tarefa para a sessão do servidor.
- **Conteúdo:** o molde "e se eu... / eu fiz o teste" com número verdadeiro serve de gancho para Reel de oferta (ex.: "testei 3 achados de cozinha").
  Já temos o "3 achados por menos de R$ X"; o pedido de compartilhar com alguém específico é novo e testável na legenda.
