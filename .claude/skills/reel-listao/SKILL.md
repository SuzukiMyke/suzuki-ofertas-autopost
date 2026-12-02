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

## 1. Escolher os produtos (o erro que mais custa)
- **Mesma faixa de preço.** Cada produto custa **até R$ 100** e o mais caro **não passa de 5x o mais barato** (`reels/roteiro.py`: `problemas_listao`, `escolher_listao`).
- **Mesmo tema** sempre que der (cozinha, organização, carro...). Dois produtos do mesmo tipo não entram juntos.
- Se não houver 3 que combinem: **não gere o Reel**. Nunca complete o trio com um produto caro ou de outro mundo.
- Caso real (02/12/2026): 2 produtos baratos + 1 celular de R$ 4.000 geraram "3 achados por menos de R$ 4.200". Verdade na letra, mentira no sentido. O dono reprovou.

## 2. Gancho honesto (os 5 primeiros segundos)
Teste: *a pessoa toca em qualquer um dos produtos: o preço bate com o que eu disse?* Se não, reescreva.
- Aprovados: "{n} achados por menos de R$ X" (X = próximo múltiplo de 10 acima do mais caro, só se a faixa passou na checagem); "{n} achados de cozinha até R$ X".
- Pode ter curiosidade, desde que **verdadeira**: "o que dá pra levar com R$ 100". O molde "eu testei / eu fiz" só se testamos de verdade.
- **Proibido:** teto muito acima da maioria dos produtos; "baratinho" para o que não é; superlativos ("melhor", "incrível", "perfeito"); número inventado ("9 em cada 10");
  urgência falsa ("só hoje", "acaba agora") sem dado; promessa de resultado ou de saúde; "grátis".

## 3. Fala por produto
- Nome curto (`nomes.json` / `nome_exibicao`) + "para que serve" em **até 7 palavras**, só com o que o título da loja diz (`ofertas/usos.py`). Sem número, sem elogio.
- Não sabe para que serve? Só o nome (e o desconto, se for 10% ou mais). **Melhor calar que inventar.**
- O preço aparece na tela, vindo da API; não precisa ser falado.

## 4. Fecho e legenda
- Fecho falado: "Comente {PALAVRA} que eu te mando os links." (palavra do dia, `postar_carrossel.palavra_do_post`).
- Legenda: 1ª linha = o gancho; uma linha por produto (nome e preço da API); "Preço sujeito a alteração."; o pedido; 3 a 5 hashtags. Sem `#publi`, sem link.
- Passe o texto por `ig-human` (sem travessão, sem jargão de IA) e por `ig-caption` se precisar mexer na legenda.

## 5. Checklist antes de mostrar ao dono (marque cada item)
1. `problemas_listao` devolveu lista vazia?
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
