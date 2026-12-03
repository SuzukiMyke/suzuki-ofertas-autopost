# Calendário de temas dos carrosséis

Fonte única: a lista `CALENDARIO` em `postar_carrossel.py` (a primeira regra que casar vale; sem regra = carrossel normal de achados, ou nada nos dias sem postagem). Esta tabela foi **gerada rodando `tema_do_dia`**; se mudar a regra, regenerar (ver o fim do arquivo).

Regras do dono (03/12/2026): escolar só em janeiro/fevereiro; em dezembro só Natal e réveillon; Natal nas sextas até 18/12 (decoração às 10h, presentes às 18h, alternando até R$ 100 e até R$ 50 por semana ISO); réveillon terça e quinta a partir de 10/12 e na sexta 25/12; quarta = achados até R$ 30; 24/12 é réveillon; achados só coisa barata; capas sem oferta; fundos em `brand/capas/`.

## Pendências
- Réveillon ainda usa o fundo de achados; falta fundo próprio, feito no Gemini.
- Fundo de material escolar (para janeiro) ainda não existe.
- Fundo de achados é um só por enquanto (variar depois).
- Sextas de janeiro (inclusive 01/01) caem no combo (`combo200`); decidir se 01/01 sai.

## Dezembro/2026

| Data | 10h | 18h |
|---|---|---|
| 01/12 ter | — | — |
| 02/12 qua | — | Achados (`ate30`), até R$ 30, palavra rodízio |
| 03/12 qui | — | — |
| 04/12 sex | — | Presentes de Natal (`natal100`), R$ 40–100, palavra PRESENTE |
| 08/12 ter | — | — |
| 09/12 qua | — | Achados (`ate30`), até R$ 30, palavra rodízio |
| 10/12 qui | — | Réveillon (`reveillon`), R$ 10–100, palavra REVEILLON |
| 11/12 sex | Decoração de Natal (`natal_decor`), até R$ 100, palavra DECORAR | Presentes de Natal (`natal50`), R$ 15–50, palavra PRESENTE |
| 15/12 ter | — | Réveillon (`reveillon`), R$ 10–100, palavra REVEILLON |
| 16/12 qua | — | Achados (`ate30`), até R$ 30, palavra rodízio |
| 17/12 qui | — | Réveillon (`reveillon`), R$ 10–100, palavra REVEILLON |
| 18/12 sex | Decoração de Natal (`natal_decor`), até R$ 100, palavra DECORAR | Presentes de Natal (`natal100`), R$ 40–100, palavra PRESENTE |
| 22/12 ter | — | Réveillon (`reveillon`), R$ 10–100, palavra REVEILLON |
| 23/12 qua | — | Achados (`ate30`), até R$ 30, palavra rodízio |
| 24/12 qui | — | Réveillon (`reveillon`), R$ 10–100, palavra REVEILLON |
| 25/12 sex | — | Réveillon (`reveillon`), R$ 10–100, palavra REVEILLON |
| 29/12 ter | — | Réveillon (`reveillon`), R$ 10–100, palavra REVEILLON |
| 30/12 qua | — | Achados (`ate30`), até R$ 30, palavra rodízio |
| 31/12 qui | — | Réveillon (`reveillon`), R$ 10–100, palavra REVEILLON |

Segundas, sábados e domingos: sem tema; as 10h dos dias sem linha acima ficam livres.

## Janeiro/2027 (resumo)

- Terça e quinta, 18h: material escolar (`escolar`, até R$ 150, palavra ESCOLAR).
- Quarta, 18h: achados até R$ 30.
- Sexta, 18h: combo que cabe em R$ 200 (`combo200`, cada item até R$ 90).
- 10h: livre.

## Regenerar

Rodar `python -c` percorrendo as datas com `postar_carrossel.tema_do_dia(data, turno)` (turno `"10h"` ou `""` para 18h). O teste `tests/test_temas.py` confere a tabela.
