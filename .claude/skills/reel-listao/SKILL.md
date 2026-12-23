---
name: reel-listao
description: >-
  Monta ou revisa o roteiro de um Reel "listão de achados" (mini-listão): escolhe
  produtos que combinam, escreve um gancho honesto, a fala por produto, o fecho e a
  legenda. Use quando o dono pedir Reel de achados/ofertas, mini-listão, roteiro ou
  legenda de Reel de oferta, ou reclamar que o gancho, o preço ou os produtos do Reel
  estão estranhos.
---

# reel-listao

Regras do projeto valem sempre (`CLAUDE.md`): produto e preço **reais, da API**; nunca inventar característica; sem `#publi` e sem link na legenda;
um pedido só ("Comente PALAVRA"); nada de gasto sem avisar; **nada é publicado sem o toque em Aprovar no Telegram**.

## 1. Escolher os produtos: o tema nasce do que conseguimos, sempre no MESMO PATAMAR de preço
- Regra do dono (02/12/2026): **nunca** 3 ou 4 produtos baratos + 1 caro "para fechar o valor". Se não há produtos baratos suficientes, **cria-se um tema mais alto com o que existe**, e todos ficam no mesmo patamar.
- Patamares: até R$ 30, 50, 100, 200, 300, 500, 1.000, 2.000, 3.000, 5.000, 10.000. `reels/roteiro.py` → `escolher_listao` sobe do mais barato para o mais caro e usa o primeiro patamar que tem N produtos entre teto/5 e teto.
- `problemas_listao` recusa qualquer conjunto em que o mais caro passe de 5x o mais barato.
- **Mesmo tema** (cozinha, organização, carro...) sempre que der; dois produtos do mesmo tipo não entram juntos.
- Se nenhum patamar tem N produtos: **não gere o Reel**.
- Caso real: 2 produtos baratos + 1 celular de R$ 4.000 geraram "3 achados por menos de R$ 4.200". Verdade na letra, enganoso no sentido. O dono reprovou.

## 2. Gancho honesto (os 5 primeiros segundos)
Teste: *a pessoa toca em qualquer um dos produtos: o que eu disse bate?* Se não, reescreva.
- **A capa NÃO tem número nem teto de preço** (dono, 06/12/2026: "vamos parar de quantificar na capa"). Títulos (`roteiro.TITULOS_ACHADOS` e `TITULOS_OFERTAS`):
  barato (até R$ 100 cada) = "Achados do dia", "TOP achados do dia", "Achados baratinhos do dia"; mais caro = "Ofertas do dia", "TOP ofertas do dia", "Ofertas de hoje". Alternam por dia.
  O dono sugeriu também "Melhores ofertas do dia": **não usamos "melhores"** (só com critério provado, `contexto-redes`); "TOP" ficou porque é gíria, sem prometer ranking.
- **A palavra segue o preço (regra do dono): "achado" é coisa BARATA (até R$ 100 cada).** Acima disso não existe "achado": use "ofertas". Vale para gancho, fala, legenda e título.
- Pode ter curiosidade, desde que **verdadeira**. O molde "eu testei / eu fiz" só se testamos de verdade.
- **Proibido:** teto de outro patamar; "baratinho" para o que não é; superlativos ("melhor", "incrível", "perfeito"); número inventado ("9 em cada 10");
  urgência falsa ("só hoje") sem dado; promessa de resultado ou de saúde; "grátis".
- Com preço acima de R$ 1.000 na fala, **ouvir a voz** antes de mostrar ao dono (ex.: "3.100" pode sair estranho).

## 3. Fala por produto
- Nome curto (`nomes.json` / `nome_exibicao`) + "para que serve" em **até 7 palavras**, só com o que o título da loja diz (`ofertas/usos.py`). Sem número, sem elogio.
- Não sabe para que serve? Só o nome (e o desconto, se for 10% ou mais). **Melhor calar que inventar.**
- O preço aparece na tela, vindo da API; não precisa ser falado.
- **Valores na voz vão por extenso** (`roteiro.para_voz`: "R$ 3.100" vira "três mil e cem reais"); a legenda na tela mantém "R$ 3.100". A voz lê cifrão e ponto de milhar de forma errada.

## 4. Fecho e legenda
- Fecho falado: "Comente {PALAVRA} que eu te mando os links." (palavra do dia, `postar_carrossel.palavra_do_post`).
- Legenda: 1ª linha = a trava "Segue o perfil e comenta {PALAVRA} pra DM chegar 📩" (com vários produtos, "{PALAVRA} + o número"; dono, 22/12/2026), repetida no comentário fixado; 2ª = o gancho; uma linha por produto (nome e preço da API); "Preço sujeito a alteração."; 3 a 5 hashtags. Sem `#publi`, sem link.
- Passe o texto por `ig-human` (sem travessão, sem jargão de IA) e por `ig-caption` se precisar mexer na legenda.

## 5. Checklist antes de mostrar ao dono (marque cada item)
1. `problemas_listao` devolveu lista vazia (mesmo patamar)?
2. O gancho passa no teste do item 2?
3. Todas as frases "para que serve" saem só do título, sem número nem elogio?
4. Os preços na tela são os da API de agora?
5. Há um único pedido (Comente PALAVRA)?
6. Foto real do produto (nunca inventada) e sem produto de marca de terceiros proibida (`reprovadas.json`)?

Validar rápido (em Python, na pasta do projeto):
```
python -c "from reels import roteiro; print(roteiro.problemas_listao(OFERTAS))"
```

## 6. Aprender com cada reclamação
Quando o dono reprovar um Reel, acrescente aqui, em 2 linhas, **o caso real e a regra nova** (e, se der, um teste em `tests/test_listao_faixa.py`). Esta skill melhora a cada erro.
- **03/12/2026, estilo do Reel (dono):** Reel de "panfleto" (foto do produto + preço + texto, como o carrossel) **não é o que ele quer**. O Reel deve ser **mão usando/mostrando o produto**
  ("olha o que eu achei"), estilo vídeo de pessoa, só a mão aparecendo. Regra: produto sempre o real da API; nada de "eu comprei/eu testei" se não aconteceu
  (usar "olha o que eu achei"); vídeo gerado por IA leva o selo "Feito com IA" da Meta e não pode mostrar função que o título da loja não diz. O formato slide com preço fica no carrossel.
- **06/12/2026, teste de clipes de IA (dono):** no clipe do Canva a tampa da omeleteira **abriu sozinha**, sem ninguém tocar. Regra: **produto nunca se mexe sozinho**; toda abertura, giro ou encaixe é feito por uma **mão visível** que o move (como nos virais). No pedido ao Canva/vidIQ escrever "a tampa só se move quando a mão a levanta"; o plano de cada clipe começa com o produto já no estado inicial e a mão entra para agir. Também: o produto não pode parecer "colado" no cenário (preferir o Canva ao vidIQ para a cena); omelete/comida não faz parte do produto e pode variar, mas tampa, puxador e pés têm de ser os da foto.
- **21/12/2026, vídeo do produto (dono):** vídeo só da **foto exata do anúncio do link** (outro modelo é propaganda enganosa); só postar se o link existir e o preço bater no dia. Ritmo: 3 Reels por semana, seg/qua/sex 19h.
