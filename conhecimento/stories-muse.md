# Stories do carrossel (Muse) - decisão do dono em 23/12/2026

A cada carrossel gerado, o servidor grava na branch `claude/autopost-dados`:

`https://raw.githubusercontent.com/SuzukiMyke/suzuki-ofertas-autopost/claude/autopost-dados/stories/stories-AAAA-MM-DD-10h.json` (e `-18h`)

Lista com um objeto por produto: `numero` (o do selo vermelho), `nome_curto`, `gancho`, `preco` (número), `foto_url`, `link_afiliado`, `loja`
(shopee/amazon/mercadolivre), `tema`, `gerado_em`, `data_post`, `carrossel_id`, `aprovacao_url`, `aviso` e, quando houver, `obs_preco` ("no Pix").

## Regras para quem monta os Stories
1. Abrir `aprovacao_url`: só montar e publicar se `status` for `aprovado` ou `publicado` **e** `geracao` for igual a `gerado_em` (carrossel rejeitado é refeito e o arquivo muda).
2. Um Story por objeto: foto de `foto_url`, gancho, preço grande, `aviso` ("Preço sujeito a alteração"), logo `brand/logo-suzuki-ofertas.png` e adesivo de link "Comprar" com `link_afiliado`.
3. Não trocar preço, foto nem link, e não inventar característica. Se houver `obs_preco`, mostrar junto do preço.
4. Conferir cada arte com os próprios olhos antes de mostrar ou publicar (regra do dono).
5. Preço com várias opções (ex.: mangueira de 5 a 40 m) é o da menor: não escrever o tamanho maior no Story.
