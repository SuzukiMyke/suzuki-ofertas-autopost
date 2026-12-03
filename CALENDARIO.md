# Calendário de temas dos carrosséis

Fonte única: a lista `CALENDARIO` em `postar_carrossel.py` (a primeira regra que casar vale; sem regra = carrossel normal de achados, ou nada nos dias sem postagem). Esta tabela foi **gerada rodando `tema_do_dia`**; se mudar a regra, regenerar (ver o fim do arquivo).

Regras do dono (03/12/2026): escolar só em janeiro/fevereiro; em dezembro só Natal e réveillon; Natal nas sextas até 18/12 (presentes às 10h, alternando até R$ 100 e até R$ 50 por semana ISO; decoração às 18h); réveillon segunda e quinta de 10/12 a 23/12 (depois não dá tempo de chegar; de 24 a 31/12 só achados comum); o tema do dia vai às 10h (pico de audiência) e o achados comum às 18h, valendo a partir de 05/12 (a sexta 04/12 já estava aprovada com o desenho antigo); quarta = achados até R$ 30; achados só coisa barata; capas sem oferta; fundos em `brand/capas/`.

## Pendências
- Réveillon ainda usa o fundo de achados; falta fundo próprio, feito no Gemini.
- Fundo de material escolar (para janeiro) ainda não existe.
- Fundo de achados é um só por enquanto (variar depois).
- Sextas de janeiro (inclusive 01/01) caem no combo (`combo200`); decidir se 01/01 sai.

## Dezembro/2026

| Data | 10h | 18h |
|---|---|---|
| 04/12 sex | achados do dia | Presentes de Natal (R$ 40–100) (`natal100`) |
| 09/12 qua | Achados até R$ 30 (`ate30`) | achados do dia |
| 10/12 qui | Réveillon (R$ 10–100) (`reveillon`) | achados do dia |
| 11/12 sex | Presentes de Natal (R$ 15–50) (`natal50`) | Decoração de Natal (16 itens, até R$ 100) (`natal_decor`) |
| 14/12 seg | Réveillon (R$ 10–100) (`reveillon`) | achados do dia |
| 16/12 qua | Achados até R$ 30 (`ate30`) | achados do dia |
| 17/12 qui | Réveillon (R$ 10–100) (`reveillon`) | achados do dia |
| 18/12 sex | Presentes de Natal (R$ 40–100) (`natal100`) | Decoração de Natal (16 itens, até R$ 100) (`natal_decor`) |
| 21/12 seg | Réveillon (R$ 10–100) (`reveillon`) | achados do dia |
| 23/12 qua | Achados até R$ 30 (`ate30`) | achados do dia |
| 30/12 qua | Achados até R$ 30 (`ate30`) | achados do dia |

Sábados e domingos, e dias sem linha acima: sem tema; e os dias sem linha acima saem com o carrossel comum de achados (os dois horários saem todo dia).

## Janeiro/2027 (resumo)

- Terça e quinta, 10h: material escolar (`escolar`, até R$ 150, palavra ESCOLAR).
- Quarta, 10h: achados até R$ 30.
- Sexta, 10h: combo que cabe em R$ 200 (`combo200`, cada item até R$ 90).
- 18h: achados do dia.

## Regenerar

Rodar `python -c` percorrendo as datas com `postar_carrossel.tema_do_dia(data, turno)` (turno `"10h"` ou `""` para 18h). O teste `tests/test_temas.py` confere a tabela.
