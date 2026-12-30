"""Gera o carrossel de ofertas (capa + produtos + último slide chamando para os canais), guarda e pede aprovação.

Uso: python3 postar_carrossel.py [--produtos N] [--agora] [--forcar] [--prever] [--turno 10h] [--hora 10] [--tema ate30|combo200]
O 'Comente <PALAVRA>' fica só no último slide (a palavra muda a cada carrossel, em rodízio); a DM leva para os canais (Telegram e WhatsApp).
Os produtos, com link de afiliado, vão para o canal do Telegram quando o carrossel é publicado.
"""
import json
import re
import sys
import time
from pathlib import Path

from PIL import Image

import pipeline as pl
import stories_muse
from contexto import trava_cta
import telegram_bot as tg
from artes.capa_achados import capa_foto, capa_produto, melhor_foto
from artes.carrossel import resumo, slide_capa_foto, slide_capa_simples, slide_capa_tema, slide_final, slide_produto
from artes.estilos import nome_exibicao
from artes.original import tem_cenario
from artes.render import AVISO, baixar_foto
from ofertas import amazon, awin, canal, shopee, tema_ia, usos
from reels.roteiro import TETO_ATE
from ofertas.ranking import (_mesmo_produto, _tipo, mesmo_tipo, carregar_reprovadas, filtrar_e_ranquear, filtrar_fotos,
                             registrar)

TMP = Path("saida/carrossel")
# Palavra que a pessoa comenta para receber a DM (o dono responde na mão). Sem acento, uma palavra, fácil de digitar.
PALAVRAS = ["QUERO", "OFERTA", "LINK", "ACHADO", "PROMO"]
HASHTAGS = ["#achadinhos", "#ofertas", "#promoção"]
LADO_MIN_OUTRAS = 500   # fotos do canal chegam reduzidas pelo Telegram (450 a 800 px); abaixo disso fica borrado
POR_LOJA_CANAL = 12
MAX_OUTRAS_FONTES = 8   # o canal do dono é a fonte principal (dono, 07/12/2026): até o carrossel inteiro pode vir dele, da Awin e da Amazon; a Shopee completa
# Teste (decidido com o dono em 01/12/2026, a partir de 12 vídeos sobre Reels): título de capa em forma de PERGUNTA x AFIRMAÇÃO.
# O estilo usado fica gravado em cada carrossel (`estilo_titulo`) para comparar o desempenho depois.
# Título do carrossel SEM número de produtos, só a frase (dono, 06 e 07/12/2026: "parar de quantificar na capa"; o carrossel ainda saía "5 ofertas que valem o clique").
TITULOS = [("afirmacao", "Achadinhos com preço bom hoje", "Ofertas com preço bom hoje"),
           ("pergunta", "Qual desses achados você levaria?", "Qual dessas ofertas você levaria?"),
           ("afirmacao", "Ofertas que valem o clique", "Ofertas que valem o clique"),
           ("pergunta", "Você já viu esses preços hoje?", "Você já viu esses preços hoje?"),
           ("afirmacao", "Achados para garantir hoje", "Ofertas para garantir hoje"),
           ("pergunta", "Qual desses você compraria?", "Qual dessas ofertas você compraria?")]
# "Achado" é coisa BARATA (até R$ 100 por produto); acima disso o texto diz "oferta" (decisão do dono, 02/12/2026; skill contexto-redes).
# Cada modelo tem a forma "achado" (barato) e a forma "oferta" (mais caro), com a concordância certa.


# Temas por dia da semana (ideia de um vídeo, 01/12/2026; teste decidido com o dono). Só no carrossel principal (sem --turno).
# Quarta: tudo até R$ 30. Sexta: combo que cabe em R$ 200. Sem oferta suficiente (mínimo 4), o carrossel sai normal.
TEMAS = {"ate30": {"max_preco": 30, "titulo": "Achados até R$ 30"},
         "combo200": {"max_preco": 90, "orcamento": 200, "titulo": "Achados que cabem em R$ 200"}}
# Temas sazonais (dono, 02/12/2026). Só buscam por palavras do tema (não misturam canal/Awin, que não são curados para o tema) e aceitam foto de fundo branco
# (a capa não usa foto de produto). A palavra é do tema, não do preço: "presentes", "material escolar", nunca "achados". Cada tema tem VÁRIOS títulos de capa:
# "top" (Top 8, sem valor fixo) e "ate" (até R$ X); o título do dia roda por data.
BUSCAS_PRESENTE = ["presente de natal", "kit presente", "presente criativo", "caneca", "pelúcia", "perfume", "luminária", "porta retrato",
                   "meias", "kit maquiagem", "carteira", "garrafa térmica", "chaveiro", "kit skincare"]
BUSCAS_ESCOLAR = ["material escolar", "mochila escolar", "estojo escolar", "caderno", "kit canetas", "lápis de cor", "lancheira", "garrafa escolar",
                  "apontador", "caneta marca texto", "fichário", "kit escolar"]
# Relevância pelo TÍTULO da loja (a busca da Shopee traz ruído: "lápis de olho" em material escolar): `exige` = ao menos uma palavra; `evita` = nenhuma.
ESCOLAR_EXIGE = ["caderno", "lápis", "lapis", "caneta", "canetinha", "mochila", "estojo", "apontador", "borracha", "régua", "regua", "tesoura", "cola ",
                 "marca texto", "marca-texto", "fichário", "ficharioo", "lancheira", "escolar", "papel", "pasta", "agenda", "giz", "tinta", "massinha", "compasso"]
ESCOLAR_EVITA = ["olho", "sobrancelha", "labial", "maquiagem", "cabelo", "cabeleireiro", "profissional", "fone", "bluetooth", "pix", "marmita", "térmica", "termica",
                 "bolsa feminina", "unha", "barba", "cílios", "cilios", "massagem"]
# Presente de verdade, "como se fosse dar para uma pessoa" (dono, 02/12/2026): o título precisa ser de algo que se dá de presente; fora embalagem, roupa de boneca,
# decoração de Natal (isso é outro tema) e coisa genérica. Só produtos bem avaliados e com vendas (quando a fonte informa).
NATAL_EXIGE = ["perfume", "body splash", "colônia", "colonia", "caneca", "garrafa", "carteira", "relógio", "relogio", "necessaire", "bolsa", "abajur", "pelúcia", "pelucia", "caixa de som", "jogo de", "quebra-cabeça", "porta-joias", "porta joias", "difusor", "vela", "cesta", "óculos", "oculos",
               "cinto", "colar", "brinco", "pulseira", "hidratante", "skincare", "kit maquiagem", "escova", "massageador", "tábua", "tabua", "toalha", "pijama", "kit presente",
               "kit de presente", "porta retrato", "porta-retrato", "kit cuidados", "garrafinha", "marmita", "térmica", "termica"]
NATAL_EVITA = ["saco", "saquinho", "embalagem", "sacola", "organza", "boneca", "reborn", "ventilador", "bota", "sapato", "papai noel", "natalin", "enfeite", "guirlanda",
               "pisca", "árvore", "arvore", "meia de natal", "automotivo", "carro", "moto", "ferramenta", "solar", "lembrancinha", "festa", "cães", "cachorro", "gato", "pet ", "trilho", "spot", "adesivo", "dtf", "eletrificado", "chaveiro", "lâmpada", "lampada", "refletor", "adulto +18", "sexy", "lingerie", "cartas", "cartão", "cartao"]
DECOR_EXIGE = ["natal", "natalin", "papai noel", "noel", "guirlanda", "pisca", "árvore", "arvore", "enfeite", "bola", "presépio", "presepio", "gorro", "meia de natal", "bota de natal"]
DECOR_EVITA = ["saco", "saquinho", "organza", "embalagem", "roupa", "boneca", "adulto", "sexy", "fantasia", "caneca", "perfume", "automotivo", "carro"]
TEMAS["natal50"] = {"min_preco": 15, "max_preco": 50, "buscas": BUSCAS_PRESENTE, "so_buscas": True, "capa": "natal", "palavra": "PRESENTE",
                    "rotulo": "Ideias de presente de Natal", "hashtags": ["#presentedenatal", "#natal", "#ofertas"],
                    "exige": NATAL_EXIGE, "evita": NATAL_EVITA, "nota_min": 4.6, "vendas_min": 100,
                    "fundos": [("brand/capas/natal-presentes-sem-texto.jpg", 340), ("brand/capas/natal-embrulho.jpg", None)],
                    "titulos": [("foto", "Ideias de presente de Natal até R$ 50", ("Ideias de presente de Natal", "*até R$ 50*"), None),
                                ("foto", "Ainda não comprou o presente de Natal? Olha essas ideias", ("Ainda não comprou", "*o presente de Natal?*"), None)]}
TEMAS["natal100"] = {"min_preco": 40, "max_preco": 100, "buscas": BUSCAS_PRESENTE, "so_buscas": True, "capa": "natal", "palavra": "PRESENTE",
                     "rotulo": "Ideias de presente de Natal", "hashtags": ["#presentedenatal", "#natal", "#ofertas"],
                     "exige": NATAL_EXIGE, "evita": NATAL_EVITA, "nota_min": 4.6, "vendas_min": 100,
                     "fundos": [("brand/capas/natal-presentes-sem-texto.jpg", 340), ("brand/capas/natal-embrulho.jpg", None)],
                     "titulos": [("foto", "Ideias de presente de Natal até R$ 100", ("Ideias de presente de Natal", "*até R$ 100*"), None),
                                 ("foto", "Ainda não comprou o presente de Natal? Olha essas ideias", ("Ainda não comprou", "*o presente de Natal?*"), None)]}
# Variedade na decoração (dono, 02/12/2026: "itens diferentes"): cada produto cai numa categoria pelo título (a primeira que combinar) e o carrossel
# limita quantos itens da mesma categoria entram (2; se faltar produto, sobe até 4).
CATEGORIAS_DECOR = [
    ("arvore", ["saia para", "saia de"]),
    ("luzes", ["led", "luz", "luzes", "pisca", "cordão", "cordao", "fio de fada", "projetor", "cortina de", "lâmpada", "lampada"]),
    ("flores", ["flor", "flores", "galho", "galhos", "bagas", "berry", "buquê", "buque", "ramo", "poinsétia", "poinsetia", "folhagem"]),
    ("guirlanda", ["guirlanda", "festão", "festao", "grinalda"]),
    ("vestir", ["gorro", "chapéu", "chapeu", "touca", "meia", "bota", "pantufa"]),
    ("porta", ["capa de porta", "porta de", "tapete", "capacho", "adesivo", "painel", "cortina"]),
    ("mesa", ["manta", "almofada", "toalha", "caminho de mesa", "jogo americano", "panetone", "centro de mesa", "vela", "castiçal", "castical", "prato", "xícara", "xicara", "copo"]),
    ("miniatura", ["trem", "poste", "miniatura", "mini ", "vila", "casinha", "casa de", "globo", "caixa de música", "caixa musical"]),
    ("arvore", ["saia", "pingente", "pendente", "bola", "bolas", "bolinha", "topo", "árvore", "arvore"]),
    ("bonecos", ["papai noel", "boneco", "noel", "rena", "elfo", "duende", "urso", "anjo"]),
]


def categoria_decor(titulo: str) -> str:
    t = " " + (titulo or "").lower() + " "
    for nome, palavras in CATEGORIAS_DECOR:
        if any(w in t for w in palavras):
            return nome
    return "outros"


BUSCAS_DECOR = ["decoração de natal", "enfeite de natal", "guirlanda de natal", "pisca pisca natal", "árvore de natal", "bola de natal", "gorro papai noel",
                "meia de natal", "bota papai noel", "luz de natal", "enfeite árvore de natal", "decoração natalina mesa",
                "tapete de natal", "capa de cadeira natal", "jogo americano natal", "vela natal", "caixa de música natal", "boneco de neve decoração",
                "papai noel decoração", "adesivo parede natal", "enfeite de porta natal", "centro de mesa natal", "presépio", "cachecol natal casa"]
TEMAS["natal_decor"] = {"n": 16, "ordem": "vendas", "categorias": categoria_decor, "max_preco": 100, "buscas": BUSCAS_DECOR, "so_buscas": True, "capa": "natal", "palavra": "DECORAR",
                        "rotulo": "Ideias de decoração de Natal", "hashtags": ["#decoracaodenatal", "#natal", "#ofertas"],
                        "exige": DECOR_EXIGE, "evita": DECOR_EVITA, "nota_min": 4.5, "vendas_min": 50,
                        "genericas": ["natal", "natalino", "natalina", "decoração", "decoracao", "decorativo", "decorativa", "enfeite", "enfeites", "papai", "noel", "festa", "família",
                                      "feliz", "artificial", "luxo", "kit", "led", "leds", "luz", "luzes", "fio", "cordão", "cordao", "modelo", "modelos", "peça", "peças", "unidade",
                                      "verde", "vermelho", "vermelha", "branco", "branca", "dourado", "dourada", "grande", "pequeno", "mini", "casa", "árvore", "arvore",
                                      "boneco", "bonecos", "bola", "bolas", "pisca", "natal®"],
                        "arvore": True,
                        "arvore": True, "fundos": [("brand/capas/natal-sala-sem-texto.jpg", 445), ("brand/capas/natal-azul-prata.jpg", None), ("brand/capas/natal-mesa-ceia.jpg", None)],
                        "fundo_madeira": 445,
                        "titulos": [("foto", "Coisas que não podem faltar na decoração de Natal", ("Coisas que *não podem faltar*", "na decoração de *Natal*"), None)]}
# Réveillon (dono, 03/12/2026: em dezembro só Natal; depois do dia 15, coisas de réveillon; escolar só em janeiro). Só produto de festa/virada, nada de bebida.
BUSCAS_REVEILLON = ["decoração réveillon", "kit réveillon", "taça acrílico dourada", "balão número ano novo", "chapéu de ano novo", "tiara ano novo", "confete festa",
                    "pisca pisca dourado", "balão metalizado dourado", "painel feliz ano novo", "vela ano novo", "enfeite de mesa ano novo", "cortina metalizada dourada",
                    "faixa feliz ano novo", "kit festa ano novo", "copo dourado descartável", "prato descartável dourado", "bola de espelho"]
REVEILLON_EXIGE = ["réveillon", "reveillon", "ano novo", "2027", "dourad", "prateado", "metalizad", "taça", "taca", "confete", "balão", "balao", "painel", "cortina", "tiara", "chapéu", "chapeu"]
REVEILLON_EVITA = ["natal", "natalin", "papai noel", "adulto", "sexy", "fantasia", "lingerie", "vinho", "champanhe", "espumante", "cerveja", "bebida", "automotivo", "carro", "infantil", "aniversário", "aniversario", "chá de", "cha de"]
TEMAS["reveillon"] = {"n": 10, "min_preco": 10, "max_preco": 100, "buscas": BUSCAS_REVEILLON, "so_buscas": True, "palavra": "REVEILLON",
                      "rotulo": "Ideias para o Réveillon", "hashtags": ["#reveillon", "#anonovo", "#ofertas"],
                      "exige": REVEILLON_EXIGE, "evita": REVEILLON_EVITA, "nota_min": 4.5, "vendas_min": 50,
                      "fundos": [(f"brand/capas/reveillon-{n}.jpg", None) for n in ("champanhe-dourado", "sacada-fogos", "mesa-verde-dourado")],   # feitos no Gemini (05/12/2026); mais um arquivo = mais um nome aqui
                      "titulos": [("foto", "Tudo para o seu Réveillon", ("Tudo para o seu", "*Réveillon*"), None),
                                  ("foto", "Ideias para virar o ano com estilo", ("Ideias para virar", "*o ano com estilo*"), None)]}
TEMAS["escolar"] = {"max_preco": 150, "buscas": BUSCAS_ESCOLAR, "so_buscas": True, "amazon": True, "capa": "escolar", "palavra": "ESCOLAR",
                    "rotulo": "Material escolar para a volta às aulas", "hashtags": ["#materialescolar", "#voltaasaulas", "#ofertas"],
                    "exige": ESCOLAR_EXIGE, "evita": ESCOLAR_EVITA,
                    "titulos": [("top", "Top material escolar"), ("top", "Volta às aulas: ofertas de material escolar")]}
# CALENDÁRIO: ÚNICA fonte de verdade de "que tema sai em que dia" (dono, 03/12/2026). A primeira regra que casar vale; sem regra = carrossel normal (achados do dia).
# dias: weekday() (segunda=0 ... domingo=6); de/ate: (mês, dia) inclusive; turno: "10h" ou "18h"; tema: nome em TEMAS, ou (tema_semana_ímpar, tema_semana_par) pela semana ISO.
# Ver CALENDARIO.md para a tabela dia a dia.
CALENDARIO = [
    # Até 04/12 vale o desenho antigo (10h livre, tema às 18h): a prévia de sexta 04/12 já foi gerada e aprovada assim.
    {"dias": (4,),      "de": (12, 1),  "ate": (12, 4),  "turno": "18h", "tema": ("natal100", "natal50")},
    {"dias": (2, 4),    "de": (12, 1),  "ate": (12, 4),  "turno": "10h", "tema": None},                          # 10h de 02/12 e 04/12: sem tema (valem as regras de 10h abaixo só de 05/12 em diante)
    # Dono (03/12/2026): o tema do dia vai às 10h (pico de audiência no Metricool) e o achados comum às 18h. Comparar o alcance depois de ~2 semanas.
    {"dias": (4,),      "de": (12, 5),  "ate": (12, 24), "turno": "10h", "tema": ("natal100", "natal50")},      # sexta 10h: presentes (têm prazo de entrega), semanas alternadas
    {"dias": (4,),      "de": (12, 8),  "ate": (12, 24), "turno": "18h", "tema": "natal_decor"},                 # sexta 18h: decoração de Natal
    {"dias": (4,),      "de": (12, 25), "ate": (12, 31), "turno": "10h", "tema": None},                          # sexta 25/12: sem combo (dia de Natal)
    {"dias": (0, 3),    "de": (12, 10), "ate": (12, 23), "turno": "10h", "tema": "reveillon"},                  # réveillon: segunda e quinta (mais espaço entre os posts; dono, 03/12/2026) até 23/12 (depois não dá tempo de chegar; dono, 03/12/2026)
    {"dias": (1, 3),    "de": (1, 1),   "ate": (2, 29),  "turno": "10h", "tema": "escolar"},                    # material escolar: só janeiro e fevereiro
    # quarta (até R$ 30) e sexta (combo R$ 200) saíram em 15/12/2026: misturavam assuntos, contra a regra do dono de tema único; agora rodam por categoria.
]


# ---- TEMA ÚNICO POR POST (relatório de crescimento do dono, 08/12/2026, erro 2: "cada post mistura produtos sem nenhuma relação") ----
# Quando o calendário não manda um tema sazonal, o carrossel roda por CATEGORIA: todos os produtos do mesmo assunto (título da loja com alguma palavra de `exige`,
# nenhuma de `evita`), até R$ 100 cada (achados), 5 a 6 itens. Gancho da legenda: "6 achados pra organizar a casa por R$ 211,00"; 4 hashtags do assunto.
# Peça íntima ou de usar no corpo não entra em categoria nenhuma (29/12/2026: "Adesivos Para O Peito Em Forma De Manga" no carrossel de cozinha).
INTIMOS = ["sutiã", "sutia", "lingerie", "calcinha", "mamilo", "para o peito", "para os seios"]


def _categoria(chave: str, assunto: str, gancho: str, rotulo: str, buscas: list[str], exige: list[str], tags: list[str], evita: list[str] | None = None) -> dict:
    return {"max_preco": TETO_ATE, "buscas": buscas, "exige": exige, "evita": (evita or []) + INTIMOS, "capa_foto": True, "categoria_achados": True,
            "titulo": f"Achados {assunto}", "gancho": gancho, "rotulo": rotulo, "hashtags": tags}


TEMAS["cat_casa"] = _categoria("casa", "para organizar a casa", "pra organizar a casa", "Organização da casa",
                               ["organizador", "caixa organizadora", "prateleira", "potes de armazenamento", "suporte", "sapateira", "cabide"],
                               ["organizador", "organizadora", "prateleira", "caixa", "pote", "suporte de parede", "suporte parede", "suporte para parede", "suporte de shampoo", "suporte porta", "suportes porta", "suporte de esponja", "suporte de papel", "cesto", "gancho", "cabide", "sapateira", "porta ", "gaveta", "armazen"],
                               ["#organizacaodacasa", "#casaorganizada", "#achadinhos", "#ofertas"],
                               ["pet", "cão", "cães", "gato", "natal", "fantasia", "som", "alexa", "alaxe", "bluetooth", "jesus", "oratório", "oratorio", "decorativo", "decorativa", "imagem", "santo", "santa", "estátua", "enfeite", "carro", "automotivo", "monitor", "led", "inteligente", "galão", "galao", "bebedouro", "celular", "tv", "notebook", "controle remoto", "telefone", "disco", "furadeira", "adaptador", "lixa", "infantil", "documento", "escolar", "necessaire", "maquiagem", "feminina", "masculina", "bolsa", "sutiã", "sutia", "lingerie", "calcinha", "sem alça", "fecho frontal", "sem fio", "cânfora", "canfora", "pastilha", "antimofo"])   # evita: caixa de som/Alexa e Jesus passaram por "caixa"/"prateleira" (16/12/2026)
TEMAS["cat_cozinha"] = _categoria("cozinha", "para a cozinha", "pra cozinha", "Achados para a cozinha",
                                  ["utensílios de cozinha", "pote hermético", "escorredor", "forma de silicone", "faca de cozinha", "espremedor"],
                                  ["cozinha", "panela", "faca", "pote", "tábua", "tabua", "espremedor", "escorredor", "forma", "marmita", "fritadeira", "ralador", "colher", "jarra", "garrafa", "copo", "frigideira", "assadeira", "espátula", "espatula"],
                                  ["#cozinha", "#utilidadesdomesticas", "#achadinhos", "#ofertas"], ["pet", "cão", "cães", "gato", "natal", "boneca", "sabonete", "artesanal", "resina", "vela", "gesso", "canivete", "lavanderia", "sabão", "amaciante", "gancho de parede"])
TEMAS["cat_beleza"] = _categoria("beleza", "de beleza e cuidados", "de beleza e cuidados", "Beleza e cuidados",
                                 ["hidratante", "shampoo", "máscara capilar", "creme para o rosto", "perfume", "esmalte", "kit skincare"],
                                 ["hidratante", "creme", "shampoo", "condicionador", "máscara", "mascara", "sérum", "serum", "sabonete", "perfume", "body", "loção", "locao", "protetor", "esmalte", "batom", "skincare", "capilar", "cabelo", "facial"],
                                 ["#beleza", "#skincare", "#achadinhos", "#ofertas"],
                                 ["pet", "cães", "cão", "gato", "ração", "tinta", "ferrugem", "portão", "portao", "sintético", "sintetico", "parede", "ambiente", "umidificador", "difusor", "aromatizador", "automotivo", "carro",
                                  "sabão", "sabao", "roupa", "frase", "placa", "quadro", "garrafa", "térmica", "termica"])   # esmalte sintético p/ portão e aroma de ambiente passaram em beleza (17/12/2026)
TEMAS["cat_celular"] = _categoria("celular", "pro celular e tecnologia", "pro celular e tecnologia", "Celular e tecnologia",
                                  ["carregador", "cabo usb", "suporte para celular", "fone bluetooth", "capinha", "power bank", "mouse"],
                                  ["carregador", "cabo", "fone", "suporte para celular", "suporte de celular", "suporte celular", "suporte veicular", "suporte para notebook", "suporte de notebook", "suporte notebook", "suporte para tablet", "capinha", "película", "pelicula", "power", "usb", "bluetooth", "mouse", "teclado", "caixa de som", "ring light", "hub"],
                                  ["#tecnologia", "#acessoriosparacelular", "#achadinhos", "#ofertas"],
                                  ["massagem", "massageador", "liquidificador", "vassoura", "adaptador tomada", "adaptador de tomada", "tomada usb", "tomada com usb", "carro elétrico", "carro eletrico"])   # entraram por "USB", "suporte" e "carregador" (rejeitados em 23/12 e 30/12)
TEMAS["cat_pet"] = _categoria("pet", "para o pet", "pro seu pet", "Achados para pets",
                              ["coleira", "petisco", "caminha pet", "brinquedo para cachorro", "arranhador", "comedouro", "tapete higiênico"],
                              ["pet", "cão", "cães", "cachorro", "gato", "gatos", "ração", "racao", "coleira", "petisco", "arranhador", "comedouro", "caminha", "antipulgas", "tapete higi"],
                              ["#pet", "#amopets", "#achadinhos", "#ofertas"],
                              ["natal", "almofada", "decoração", "decoracao", "sofá", "sofa", "enfeite", "humano", "petisqueira", "churrasco", "festa", "frios", "servir", "gelo", "caminhada"])   # almofada de Natal entrou por "ração" dentro de "decoração" (17/12/2026)
TEMAS["cat_fitness"] = _categoria("fitness", "para treinar", "pra treinar", "Achados para treinar",
                                  ["elástico de resistência", "corda de pular", "garrafa academia", "tapete yoga", "luva de treino", "halter"],
                                  ["elástico", "elastico", "treino", "academia", "fitness", "yoga", "halter", "corda", "garrafa", "legging", "top ", "faixa", "caneleira", "munhequeira", "tapete yoga", "tapete de yoga", "tapete de treino", "tapete para treino", "squeeze"],
                                  ["#treino", "#fitness", "#achadinhos", "#ofertas"], ["pet", "cão", "cães", "gato", "blusa", "cropped", "vestido", "varal", "camisola", "blusinha", "brinquedo", "laptop", "minigame", "infantil", "frente única", "frente unica", "crianças", "criancas", "azeite", "mordedor", "bebê", "bebe", "baby", "chocalho", "vidro", "pillow", "escara", "casal", "solteiro", "queen", "massageador"])   # blusa/cropped/varal entraram por "top "/"corda" (15/12/2026)
TEMAS["cat_limpeza"] = _categoria("limpeza", "para a limpeza", "pra limpeza da casa", "Limpeza da casa",
                                  ["rodo", "vassoura", "esponja", "pano de microfibra", "balde", "mop", "limpa vidros"],
                                  ["limpeza", "rodo", "vassoura", "pano", "esponja", "detergente", "mop", "balde", "microfibra", "limpa", "escova", "desentupidor", "lixeira"],
                                  ["#limpeza", "#casalimpa", "#achadinhos", "#ofertas"],
                                  ["pet", "cães", "cão", "gato", "ração", "carro", "automotivo", "vedação", "vedacao", "som", "refil", "oral-b", "dental", "dente", "elétrica", "eletrica", "bluetooth", "cabelo", "facial", "maquiagem", "tinta", "pintar", "pintura", "toalha de banho", "toalhas de banho", "piscina", "cueca", "roupeiro", "banho", "corporal"])   # fita de vedação de carro e refil Oral-B passaram por "esponja"/"limpa" (16/12/2026)
# ---- Mais categorias (dono, 21/12/2026: "mais temas, para ter mais opções de escolha"; catálogo de fitness/limpeza era raso) ----
TEMAS["cat_cama_banho"] = _categoria("cama_banho", "de cama e banho", "de cama e banho", "Cama e banho",
                                     ["toalha de banho", "jogo de lençol", "travesseiro", "cobertor", "tapete de banheiro", "fronha", "roupão"],
                                     ["toalha", "lençol", "lencol", "travesseiro", "cobertor", "manta", "edredom", "fronha", "tapete de banheiro", "roupão", "roupao", "cortina de banheiro", "colcha"],
                                     ["#camaebanho", "#casa", "#achadinhos", "#ofertas"],
                                     ["pet", "cães", "cão", "gato", "bebê", "bebe", "infantil", "natal", "carro", "automotivo", "praia", "piscina", "mesa", "pano de prato", "rosto e", "fantasia", "cirúrgico", "cirurgico", "encosto", "salão", "salao", "cabelo", "lash", "cílios", "cilios"])
TEMAS["cat_ferramentas"] = _categoria("ferramentas", "para ferramentas e reparos", "pra ferramentas e reparos", "Ferramentas e reparos",
                                      ["chave de fenda", "kit ferramentas", "fita isolante", "trena", "furadeira", "alicate", "parafusadeira"],
                                      ["ferramenta", "chave", "alicate", "martelo", "trena", "furadeira", "parafusadeira", "serra", "fita isolante", "fita veda", "nível", "nivel", "maleta", "lanterna", "cola", "broca"],
                                      ["#ferramentas", "#bricolagem", "#achadinhos", "#ofertas"],
                                      ["pet", "cães", "cão", "gato", "brinquedo", "infantil", "bebê", "bebe", "boneca", "maquiagem", "cabelo", "unha", "carro", "automotivo", "moto", "bike", "bicicleta", "celular", "fone", "bronzeadora", "beads", "pixel", "dupla face", "parafina", "sobrancelha", "veda frestas", "botões", "botoes", "costura", "roupas", "camisa", "diamantada", "copo", "tomada", "interruptor"])   # tomada com USB não é ferramenta (dono rejeitou o de 26/12 18h)
TEMAS["cat_ferramentas"]["max_preco"] = 60   # sem parafusadeira de R$ 99 no meio de itens de R$ 17-25 (dono rejeitou o de 22/12 18h)
TEMAS["cat_escritorio"] = _categoria("escritorio", "para escritório e estudos", "pra escritório e estudos", "Escritório e estudos",
                                     ["caderno", "caneta", "agenda", "organizador de mesa", "mouse pad", "suporte notebook", "lápis"],
                                     ["caderno", "caneta", "agenda", "lápis", "lapis", "marca texto", "pasta", "mouse pad", "suporte notebook", "suporte para notebook", "organizador de mesa", "papel", "grampeador", "régua", "regua", "post-it", "planner"],
                                     ["#escritorio", "#papelaria", "#achadinhos", "#ofertas"],
                                     ["pet", "cães", "cão", "gato", "natal", "sutiã", "papel higiênico", "papel higienico", "papel toalha", "papel de parede", "parede", "infantil", "fantasia", "cabelo", "unha", "carro", "laço", "laco", "lupa", "amplificador", "estilete", "cortadora", "broche", "maquiagem", "joias", "gaveteiro", "cílios", "henna", "sobrancelha", "microblading", "papelão", "papelao", "capa agenda", "cartão", "cartao", "maquiagens", "pincéis", "pinceis", "polygel", "lixadeira", "bobina"])
TEMAS["cat_viagem"] = _categoria("viagem", "pra viagem", "pra viagem", "Viagem",
                                 ["mala de viagem", "mochila", "necessaire", "organizador de mala", "travesseiro de pescoço", "garrafa dobrável", "cadeado"],
                                 ["mala", "mochila", "necessaire", "bagagem", "viagem", "pescoço", "pescoco", "cadeado", "etiqueta de mala", "pochete", "bolsa de viagem"],
                                 ["#viagem", "#malaprontinha", "#achadinhos", "#ofertas"],
                                 ["pet", "cães", "cão", "gato", "escolar", "infantil", "bebê", "bebe", "natal", "carro", "automotivo", "moto", "notebook", "fantasia", "mochila térmica de entrega", "bicicleta", "bike", "corrente", "broche", "alfinete", "badge", "guarda-chuva", "balança", "balanca", "peixe", "cílios", "cilios", "lash", "amostras", "maquiagem"])
TEMAS["cat_jardim"] = _categoria("jardim", "pro jardim e varanda", "pro jardim e varanda", "Jardim e varanda",
                                 ["vaso de planta", "mangueira", "regador", "luminária solar", "suporte para vasos", "tesoura de poda", "jardinagem"],
                                 ["vaso", "mangueira", "regador", "jardim", "jardinagem", "planta", "poda", "luminária solar", "luminaria solar", "varanda", "cachepô", "cachepo", "horta", "adubo", "semente"],
                                 ["#jardim", "#plantas", "#achadinhos", "#ofertas"],
                                 ["pet", "cães", "cão", "gato", "natal", "fantasia", "sanitário", "sanitario", "vaso sanitário", "vaso sanitario", "acessório vaso", "carro", "automotivo", "praia", "artificial", "artificiais", "jiboia", "hera", "sala", "torneira", "ducha", "led", "neon", "fita", "higiênica", "higienica", "cozinha", "banheiro"])

CATEGORIAS_ACHADOS = [k for k, v in TEMAS.items() if v.get("categoria_achados")]
for _k in ("ate30", "combo200"):
    TEMAS[_k]["capa_foto"] = True   # capa com foto real rotativa (dono, 09/12/2026)


def categoria_do_dia(quando, turno: str = "") -> list[str]:
    """Ordem de tentativa das categorias no dia: a primeira é a do rodízio (muda a cada post, 2 por dia); se faltar produto nela, tenta as seguintes."""
    k = (quando.toordinal() * 2 + (1 if turno else 0)) % len(CATEGORIAS_ACHADOS)
    return CATEGORIAS_ACHADOS[k:] + CATEGORIAS_ACHADOS[:k]


def fundo_do_dia(cfg: dict, quando, turno: str = ""):
    """Fundo da capa do tema, alternando entre os que existem em `brand/capas/` (dono, 03/12/2026: fundos bem diferentes em paleta e cenário; 04/12/2026: "não gosto de
    repetir": cada post usa um fundo diferente do anterior, inclusive os dois do mesmo dia). Devolve (caminho, onde termina a madeira ou None) ou (None, None) se nenhum
    arquivo existir. Quanto mais arquivos na pasta, mais tempo até repetir."""
    opcoes = [(c, m) for c, m in cfg.get("fundos", []) if Path(c).exists()]
    if not opcoes:
        return None, None
    return opcoes[(quando.toordinal() * 2 + (0 if turno else 1)) % len(opcoes)]


def fundos_da_pasta(prefixo: str) -> list[tuple[str, None]]:
    """Todos os `brand/capas/<prefixo>-*.jpg` (ordem alfabética). Para ganhar um fundo novo basta salvar o arquivo na pasta, sem mexer no código."""
    return [(str(f).replace("\\", "/"), None) for f in sorted(Path("brand/capas").glob(f"{prefixo}-*.jpg"))]


# Carrosséis sem tema (achados do dia): capa com foto de fundo feita no Gemini (se o arquivo existir) em vez da capa desenhada por código, que o dono reprovou.
FUNDOS_SEM_TEMA = fundos_da_pasta("achados")   # achados-fundo.jpg, achados-cozinha.jpg...


def fundo_rotativo(quando, turno: str = "") -> tuple[str, bool] | None:
    """Fundo da capa dos carrosséis de achados: nunca o mesmo em dois posts seguidos (dono, 09/12/2026: "se não meu feed vai ficar tudo igual").
    Roda pelos arquivos `brand/capas/achados-*.jpg`; a cada volta completa a foto sai ESPELHADA, então com N fundos a repetição só vem depois de 2N posts.
    Mais um arquivo na pasta = mais variedade, sem mexer no código."""
    if not FUNDOS_SEM_TEMA:
        return None
    k = quando.toordinal() * 2 + (1 if turno else 0)
    return FUNDOS_SEM_TEMA[k % len(FUNDOS_SEM_TEMA)][0], bool((k // len(FUNDOS_SEM_TEMA)) % 2)


def linhas_do_titulo(titulo: str) -> tuple[str, str]:
    """Divide o título em duas linhas equilibradas; a 2ª ganha o destaque dourado (`*...*`)."""
    pal = titulo.split()
    if len(pal) < 2:
        return titulo, ""
    melhor = min(range(1, len(pal)), key=lambda k: abs(len(" ".join(pal[:k])) - len(" ".join(pal[k:]))))
    return " ".join(pal[:melhor]), "*" + " ".join(pal[melhor:]) + "*"


def tema_do_dia(quando, turno: str = "", forcado: str | None = None) -> str | None:
    if forcado:
        return forcado if forcado in TEMAS else None
    hora = "10h" if turno else "18h"
    for r in CALENDARIO:
        if quando.weekday() in r["dias"] and r["turno"] == hora and r["de"] <= (quando.month, quando.day) <= r["ate"]:
            t = r["tema"]
            return t[1 - quando.isocalendar()[1] % 2] if isinstance(t, tuple) else t   # tupla: semana ímpar = 1º, par = 2º
    return None


def dentro_do_orcamento(ofertas: list[dict], teto: float, n: int) -> list[dict]:
    """Da lista já ranqueada, pega os primeiros que cabem no teto somado (até n produtos)."""
    saida, total = [], 0.0
    for o in ofertas:
        if len(saida) < n and total + o["preco"] <= teto:
            saida.append(o)
            total += o["preco"]
    return saida


def palavra_do_post(quando, turno: str = "", barato: bool = True, tema: str | None = None) -> str:
    """CTA fixo: sempre QUERO (relatório de crescimento do dono, 08/12/2026: "nunca troque a palavra por campanha ou data"). Os argumentos ficam só por compatibilidade."""
    return "QUERO"


def _preco_txt(o: dict) -> str:
    """' - R$ 11,45 (-73%)': preço e desconto na lista da legenda (relatório de 08/12/2026: legenda sem preço não vende). Sem preço, nada."""
    if not o.get("preco"):
        return ""
    t = f" - R$ {o['preco']:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    d = round(o.get("desconto_pct") or 0)
    return t + (f" (-{d}%)" if d > 0 else "")


def legenda_carrossel(ofertas: list[dict], titulo: str, palavra: str = "QUERO", total: float | None = None, tema: str | None = None) -> str:
    barato = all(o["preco"] <= TETO_ATE for o in ofertas if "preco" in o)
    cfg = TEMAS.get(tema or "", {})
    hashtags = (cfg.get("hashtags") or [h for h in HASHTAGS if barato or h != "#achadinhos"]) + (["#shopee"] if all(o.get("fonte", "shopee") == "shopee" for o in ofertas) else [])
    itens = "\n".join(f"{i}. {nome_exibicao(o)}" + (f" — {o['uso']}" if o.get("uso") else "") + _preco_txt(o) for i, o in enumerate(ofertas, 1))
    lojas = ", ".join(dict.fromkeys(("Shopee" if o.get("fonte") == "shopee" else (o.get("loja") or "").replace(" BR", "")) for o in ofertas if o.get("loja")))   # Shopee: o campo `loja` é a loja do vendedor, o que aparece é o marketplace
    rotulo = cfg.get("rotulo") or ("Achadinhos e ofertas de hoje" if barato else "Ofertas de hoje")
    busca = f"{rotulo}: {lojas}.\n\n" if lojas else ""   # frase que as pessoas pesquisam, só com as lojas que de fato estão no post
    soma = f"\nSomando tudo: R$ {total:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") + "\n" if total else ""
    if cfg.get("gancho"):   # tema único: 1ª linha = tema + soma real dos preços ("6 achados pra organizar a casa por R$ 211,00"); relatório de 08/12/2026
        soma_real = sum(o["preco"] for o in ofertas if o.get("preco"))
        titulo = f"{len(ofertas)} achados {cfg['gancho']} por " + f"R$ {soma_real:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        soma = ""
    return f"{trava_cta(palavra, numero=True)}\n\n{titulo} 🔥\n\n{busca}{itens}\n{soma}\n{AVISO}.\n\n" + " ".join(hashtags)


def _outras_fontes(historico: dict, recentes: list[dict], cache: Path) -> list[dict]:
    """Ofertas do canal do dono (prioridade) e da Awin. Qualquer falha de uma fonte é só avisada: o carrossel sai com as outras."""
    saida: list[dict] = []
    for nome, buscar in (("canal", canal.buscar_ofertas), ("awin", awin.buscar_ofertas), ("amazon", amazon.buscar_ofertas)):
        try:
            # canal: só 3 por loja cortava 292 ofertas em 9 (diag de 07/12/2026). Ele só tem Amazon, Mercado Livre e Shopee e já é a fonte principal; a mistura
            # de produtos continua garantida por `cabe` (sem dois do mesmo tipo). Awin e Amazon (API) seguem com 3 por loja.
            achadas = awin.escolher_ofertas(buscar(), historico, por_loja=POR_LOJA_CANAL if nome == "canal" else 3)
        except Exception as e:  # rede, formato, chave ausente...
            print(f"[{nome}] fonte ignorada: {type(e).__name__}: {str(e)[:120]}")
            FALHAS.append(f"fonte {nome} ({type(e).__name__})")
            continue
        achadas = [o for o in achadas if not pl.parecido_recente(o, recentes)]
        try:
            achadas = filtrar_fotos(achadas, lambda url: min(baixar_foto(url, cache).size), minimo=LADO_MIN_OUTRAS)
        except Exception as e:
            print(f"[{nome}] fotos ignoradas: {type(e).__name__}")
            continue
        saida += achadas
    return saida


# Faixas do carrossel sem tema: tudo barato (até R$ 100, "achados") ou, se faltar produto, o mesmo patamar (mais caro até 5x o mais barato).
FAIXAS_CARROSSEL = [(0, TETO_ATE)] + [(t / 5, t) for t in (200, 300, 500, 1000, 2000, 3000, 5000, 10000)]
BUSCAS_TEMA = ["organizador", "utensílios de cozinha", "acessórios celular", "casa e decoração",
               "beleza", "pet", "ferramentas", "garrafa térmica"]   # variedade para montar os temas baratos


FALHAS: list[str] = []   # falhas que sobraram depois das tentativas (busca da Shopee, fonte ignorada): vão no aviso da prévia ao dono
MAXIMO_A_CONFERIR = 240   # produtos por categoria que o Claude lê antes de escolher
TENTATIVAS_BUSCA = 5     # a Shopee devolve 'System Error 10000' em ~40% das buscas (medido em 07/12/2026); 3 tentativas não bastavam


def _candidatas(tema_ativo: bool, historico: dict, recentes: list[dict], teto, min_desconto: float, buscas: list[str] | None = None) -> list[dict]:
    ofertas = shopee.buscar_ofertas()
    if tema_ativo:   # tema barato: a lista dos mais vendidos quase não tem produto barato, então busca por categoria
        vistos = {o["id"] for o in ofertas}
        for kw in (buscas or BUSCAS_TEMA):
            extra = []
            for tentativa in range(TENTATIVAS_BUSCA):   # a Shopee falha de vez em quando ('System Error'); tenta de novo, esperando mais a cada vez
                try:
                    extra = shopee.buscar_ofertas(keyword=kw, paginas=1, limite=40)
                    break
                except Exception as e:
                    if tentativa == TENTATIVAS_BUSCA - 1:
                        print(f"[tema] busca '{kw}' falhou {TENTATIVAS_BUSCA}x: {type(e).__name__}: {str(e)[:150]}")
                        FALHAS.append(f"busca '{kw}' na Shopee")
                    else:
                        time.sleep(2 * (tentativa + 1))
            ofertas += [o for o in extra if o["id"] not in vistos and not vistos.add(o["id"])]
    return [o for o in filtrar_e_ranquear(ofertas, historico, reprovadas=carregar_reprovadas(), min_desconto=min_desconto)
            if not pl.parecido_recente(o, recentes) and (teto is None or o["preco"] <= teto)]


def _palavra_no_titulo(w: str, titulo: str) -> bool:
    """Palavra curta ('pet', 'gato', 'cão') só vale como palavra inteira, com plural: 'es-PET-os' (kit churrasco) não é pet (dono, 15/12/2026)."""
    w = w.lower()
    if w != w.strip():
        return w in titulo
    if len(w) > 4:   # começo de palavra: "ração" não casa dentro de "decoração" (almofada de Natal no carrossel de pet, 17/12/2026); "organizador" ainda casa "organizadores"
        return re.search(rf"(?<![a-zà-ú0-9]){re.escape(w)}", titulo) is not None
    return re.search(rf"(?<![a-zà-ú0-9]){re.escape(w)}s?(?![a-zà-ú0-9])", titulo) is not None


# Anúncio com várias opções no título ("Kit 6/12", "1/2/3 Caneta", "6/12 peças"): o preço é o da menor e a foto é da maior (26/12/2026).
VARIAS_OPCOES = re.compile(r"\bkit\s*\d+/\d+|(?<![\d/.,])\d+(?:\s?/\s?\d+){2,}(?![\d/])|\b\d+/\d+\s*(?:pcs|peças|pecas|unid|un\b)|\b\d+\s+ou\s+\d+\s*(?:potes|pcs|peças|pecas|unid|andares|metros)", re.I)


EM_FORMA_DE = re.compile(r"\b(?:em|no|com) (?:forma|formato) (?:de|da|do)\b")


def serve_ao_tema(o: dict, t: dict, exigir: bool = True) -> bool:
    """Título da loja tem alguma palavra do tema (`exige`) e nenhuma proibida (`evita`). Sem listas no tema, vale tudo."""
    titulo = " " + (o.get("titulo") or "").lower() + " "
    if VARIAS_OPCOES.search(titulo):
        return False
    if t.get("nota_min") and o.get("avaliacao") is not None and o["avaliacao"] < t["nota_min"]:
        return False
    if t.get("vendas_min") and o.get("vendas") is not None and o["vendas"] < t["vendas_min"]:
        return False
    sem_formato = EM_FORMA_DE.sub(" ", titulo)   # "em forma de manga" descreve o formato, não é forma de assar
    if exigir and t.get("exige") and not any(_palavra_no_titulo(w, sem_formato) for w in t["exige"]):
        return False
    return not any(_palavra_no_titulo(w, titulo) for w in t.get("evita", []))


def _amazon_do_tema(t: dict, historico: dict, recentes: list[dict]) -> list[dict]:
    """Produtos da Amazon para o tema (busca pelas palavras do tema). Sem chaves ou com falha: lista vazia, o tema sai só com a Shopee."""
    try:
        achadas = awin.escolher_ofertas(amazon.buscar_ofertas(t["buscas"]), historico, por_loja=3)
    except Exception as e:
        print(f"[amazon] tema ignorado: {type(e).__name__}: {str(e)[:120]}")
        return []
    return [o for o in achadas if not pl.parecido_recente(o, recentes) and t.get("min_preco", 0) <= o["preco"] <= t["max_preco"] and serve_ao_tema(o, t)]


def escolher(n: int, historico: dict, recentes: list[dict], tema: str | None = None, patamar: bool = True) -> list[dict]:
    cache = Path("saida/fotos")
    t = TEMAS.get(tema or "")
    teto = t["max_preco"] if t else None
    buscas = t.get("buscas") if t else None
    cand = _candidatas(bool(t), historico, recentes, teto, 10, buscas)
    if t and len(cand) < 8:   # pouca coisa com desconto de 10%: afrouxa o desconto para achar mais itens
        cand = _candidatas(True, historico, recentes, teto, 0, buscas)
    if not t and patamar:   # sem tema: a lista geral tem pouca coisa barata; completa com a busca por categoria (só até R$ 100)
        vistos = {o["id"] for o in cand}
        cand += [o for o in _candidatas(True, historico, recentes, TETO_ATE, 10) if o["id"] not in vistos]
    if t and t.get("min_preco"):
        cand = [o for o in cand if o["preco"] >= t["min_preco"]]
    julga = bool(t and t.get("categoria_achados"))   # categoria: quem escolhe é o Claude, lendo o nome inteiro (dono, 22/12/2026); sem exigir palavra
    if t:
        cand = [o for o in cand if serve_ao_tema(o, t, exigir=not julga)]
        if t.get("ordem") == "vendas":   # "mais vendidos" (dono, 02/12/2026): a ordem vem do número de vendas informado pela loja
            cand = sorted(cand, key=lambda o: o.get("vendas") or 0, reverse=True)
    do_canal = []
    if julga:   # antes das fotos (que são caras de baixar): quem tem a palavra do tema vai na frente, o resto também é lido
        do_canal = [o for o in _outras_fontes(historico, recentes, cache) if o["preco"] <= teto and serve_ao_tema(o, t, exigir=False)]
        cand = sorted(cand, key=lambda o: not serve_ao_tema(o, t))[:MAXIMO_A_CONFERIR]
        conferidas = tema_ia.do_tema(do_canal + cand, tema)
        if conferidas is None:   # sem o Claude, volta a valer a exigência da palavra
            FALHAS.append("conferência do tema pelo Claude (confira item por item)")
            do_canal, cand = [o for o in do_canal if serve_ao_tema(o, t)], [o for o in cand if serve_ao_tema(o, t)]
        else:
            ids = {o["id"] for o in conferidas}
            do_canal, cand = [o for o in do_canal if o["id"] in ids], [o for o in cand if o["id"] in ids]
    boas = filtrar_fotos(cand[:(150 if (t and t.get("categorias")) else 60)], lambda url: min(baixar_foto(url, cache).size))
    if not (t and t.get("so_buscas")):   # a capa não usa mais foto de produto: no tema de presentes, fundo branco também vale (cartão da marca)
        # Foto com cenário vem primeiro. Fundo liso (a maioria da Shopee: só 4 de 50 têm cenário) COMPLETA o carrossel no cartão de estúdio,
        # o mesmo que a Amazon já usa. Antes ficava de fora e o carrossel saía com 4 a 6 produtos (dono, 07/12/2026: "como combinado", 8 produtos).
        com_cenario = [o for o in boas if tem_cenario(baixar_foto(o["foto"], cache))]
        ids = {o["id"] for o in com_cenario}
        boas = com_cenario + [o for o in boas if o["id"] not in ids]
    escolhidas: list[dict] = []

    genericas = set(t.get("genericas", ())) if t else set()   # palavras do próprio tema não contam como "tipo" (todo item de decoração tem "Natal")

    categoria = t.get("categorias") if t else None
    cap = {"v": 2}   # máximo de itens da mesma categoria (sobe se faltar produto)

    def cabe(o):  # sem dois produtos do mesmo tipo no mesmo carrossel
        if categoria and sum(1 for e in escolhidas if categoria(e["titulo"]) == categoria(o["titulo"])) >= cap["v"]:
            return False
        if any(pl._nomes_de_tipo(o["titulo"]) & pl._nomes_de_tipo(e["titulo"]) for e in escolhidas):   # dois mops no mesmo carrossel (30/12/2026)
            return False
        if genericas:
            tipo = _tipo(o["titulo"]) - genericas
            return not any(_mesmo_produto(o, e) or (tipo & (_tipo(e["titulo"]) - genericas)) for e in escolhidas)
        return not any(mesmo_tipo(o, e) for e in escolhidas)
    if t and t.get("so_buscas"):   # tema sazonal: só a busca do tema (Shopee e, se o tema pedir, Amazon)
        outras = _amazon_do_tema(t, historico, recentes) if t.get("amazon") else []
    elif julga:
        outras = do_canal
    else:
        outras = [o for o in _outras_fontes(historico, recentes, cache) if (teto is None or o["preco"] <= teto) and (not t or serve_ao_tema(o, t))]

    def montar(pool_outras: list[dict], pool_boas: list[dict]) -> list[dict]:
        escolhidas.clear()
        for o in pool_outras:
            if len(escolhidas) < min(MAX_OUTRAS_FONTES, n) and cabe(o):
                escolhidas.append(o)
        for o in pool_boas:
            if len(escolhidas) < n and cabe(o):
                escolhidas.append(o)
        return list(escolhidas)

    if t or not patamar:
        for cap["v"] in ((2, 3, 4) if categoria else (99,)):   # primeiro tenta variedade máxima; se faltar produto, afrouxa
            if len(montar(outras, boas)) >= n:
                break
    else:   # sem tema: o carrossel inteiro fica no mesmo patamar (dono, 02/12/2026): 'achados' = barato, nunca com produto caro no meio
        minimo = min(4, n)
        for exige in (n, minimo):
            for lo, hi in FAIXAS_CARROSSEL:
                dentro = lambda o: lo <= o["preco"] <= hi   # noqa: E731
                if len(montar([o for o in outras if dentro(o)], [o for o in boas if dentro(o)])) >= exige:
                    break
            else:
                continue
            break
    if t and t.get("orcamento"):
        escolhidas = dentro_do_orcamento(escolhidas, t["orcamento"], n)
    return escolhidas


MINIMO_TEMA_MENOR = 6   # dono (21/12/2026): "proibido carrossel sem 6 itens daqui pra frente": nada de carrossel menor (antes 3, decisão de 10/12)
MINIMO_PRODUTOS = 6  # dono (21/12/2026): todo carrossel tem 6 itens, nunca menos (antes 5). Sem 6 produtos em nenhuma das 12 categorias: não gera e avisa.
# (histórico) # dono, 07/12/2026: "precisa ser no mínimo 8 produtos, não menos que isso" (ele recusava os de 4 e de 6). Menos que isso: não envia para aprovar, avisa.


def _avisar_sem_produtos(id_post: str, achou: int, minimo: int, prever: bool = False) -> None:
    """Carrossel que não fecha o mínimo NÃO vai para aprovação: o dono é avisado UMA vez por carrossel, com o motivo (o servidor tenta de novo a cada reinício)."""
    if prever:
        return
    marca = Path("saida") / f"sem-produtos-{id_post}.txt"
    if marca.exists():
        return
    motivo = ("; ".join(dict.fromkeys(FALHAS)) or "poucos produtos passaram nos filtros (foto, preço no mesmo patamar, sem repetir nas últimas 24 h)")
    try:
        tg.avisar_dono(f"⚠️ Carrossel {id_post} NÃO foi gerado: só {achou} produtos (mínimo {minimo}). Motivo: {motivo}. O servidor tenta de novo no próximo ciclo.")
        marca.parent.mkdir(parents=True, exist_ok=True)
        marca.write_text(str(achou))
    except Exception as e:   # aviso é só um extra: nunca derruba a geração
        print(f"aviso ao dono falhou: {type(e).__name__}")


def marcar_ja_no_canal(ofertas: list[dict]) -> int:
    """Produto que NÃO veio do canal mas já está nele (mesmo produto, pelo título, nas últimas 24 h) leva `ja_no_canal`: depois de ir ao Instagram
    ele não é repostado no canal (dono, 07/12/2026: "posta só dos produtos que ainda não foram no canal"). Os do próprio canal já eram pulados."""
    n = 0
    for o in ofertas:
        if o.get("fonte") != "canal" and any(_mesmo_produto(o, c) for c in canal.ULTIMAS):
            o["ja_no_canal"] = True
            n += 1
    return n


def aviso_da_geracao(n: int, pedido: int, falhas: list[str]) -> str:
    """Frase para o dono na prévia quando algo ficou de fora: carrossel com menos produtos que o pedido ou fonte/busca que falhou.
    Vazio quando tudo correu bem (sem enfeite). É a checagem que faltava: ontem saiu um carrossel de 4 produtos e ninguém ficou sabendo."""
    partes = []
    if n < pedido:
        partes.append(f"saiu com {n} de {pedido} produtos")
    if falhas:
        partes.append("falhou: " + "; ".join(dict.fromkeys(falhas)))
    return ("Atenção, " + " | ".join(partes) + ".") if partes else ""


def id_do_post(dia: str, turno: str = "") -> str:
    """Um carrossel por dia ('2026-11-30-carrossel'); com --turno, vários no mesmo dia ('2026-11-30-carrossel-12h')."""
    return f"{dia}-carrossel" + (f"-{turno}" if turno else "")


def gerar(n=6, agora=False, forcar=False, prever=False, turno="", hora=None, tema_forcado=None):
    FALHAS.clear()
    quando = pl.agora_brt().replace(second=0, microsecond=0) if agora else pl.data_do_post(hora=pl.HORA_CARROSSEL if hora is None else hora)
    dia = quando.date().isoformat()
    id_post = id_do_post(dia, turno)
    existente = pl.ler_dados(pl.caminho_agenda(id_post)) if not prever else None
    if existente and existente.get("status") not in ("rejeitado", "cancelado", "falhou") and not forcar:
        # antes de buscar nada: reiniciar o servidor perto do horário refazia todas as buscas (e os avisos de falha) à toa
        sys.exit(f"Já existe carrossel para {dia} (status {existente['status']}): nada a fazer.")
    historico = pl.ler_dados("historico.json", {})
    recentes = pl.ler_dados("titulos_recentes.json", [])
    quando_prev = pl.data_do_post(hora=pl.HORA_CARROSSEL if hora is None else hora)
    tema = tema_do_dia(quando_prev, turno, tema_forcado)
    categorias = categoria_do_dia(quando_prev, turno)   # tema único por categoria: é o tema do dia sem tema sazonal e a reserva quando o sazonal não fecha
    # o outro carrossel do mesmo dia (10h/18h) já usa um tema: este não repete (dono, 16/12/2026: duas vezes "organizar a casa" no mesmo dia, com itens repetidos)
    usados = {ag.get("tema") for t in ("", "10h") if t != turno
              for ag in [pl.ler_dados(pl.caminho_agenda(id_do_post(dia, t)))] if ag and ag.get("status") not in ("rejeitado", "cancelado", "falhou")}
    if not tema_forcado:
        categorias = [c for c in categorias if c not in usados]
        if tema in usados:
            tema = None
    if not tema:
        tema, categorias = categorias[0], categorias[1:]
    if tema:
        n = min(TEMAS[tema].get("n", n), 6)   # relatório 08/12/2026: no máximo 6 por carrossel; decoração de Natal: 16 produtos (capa + 16 + último slide = 18, abaixo do limite de 20 da API)
    pedido = n
    minimo = min(MINIMO_PRODUTOS, n)
    ofertas = escolher(n, historico, recentes, tema) if tema else []
    melhor = (tema, ofertas)
    for outra in categorias:   # faltou produto no tema do dia: tenta as categorias; nunca mistura assuntos (regra do dono, 10/12/2026)
        if len(ofertas) >= minimo:
            break
        print(f"[tema] sem ofertas suficientes para '{tema}': tentando '{outra}'")
        tema = outra
        ofertas = escolher(n, historico, recentes, tema)
        if len(ofertas) > len(melhor[1]):
            melhor = (tema, ofertas)
    if len(ofertas) < minimo:   # nenhum tema fechou: carrossel menor do tema com mais produtos (mínimo 3), nunca completa com outro tema
        tema, ofertas = melhor
        minimo = min(MINIMO_TEMA_MENOR, minimo)
    if len(ofertas) < minimo:
        _avisar_sem_produtos(id_post, len(ofertas), minimo, prever)
        sys.exit(f"Só {len(ofertas)} ofertas boas hoje (mínimo {minimo}): nenhum carrossel gerado.")
    n = len(ofertas)
    if not tema or TEMAS[tema].get("categoria_achados"):   # abre com o produto mais forte: maior desconto primeiro (relatório de 08/12/2026)
        ofertas.sort(key=lambda o: -(o.get("desconto_pct") or 0))
    marcar_ja_no_canal(ofertas)
    aviso = aviso_da_geracao(n, pedido, FALHAS)

    cache = Path("saida/fotos")
    fotos = [baixar_foto(o["foto"], cache) for o in ofertas]
    barato = max(o["preco"] for o in ofertas) <= TETO_ATE
    estilo_titulo, m_achado, m_oferta = TITULOS[quando.toordinal() % len(TITULOS)]
    modelo = m_achado if barato else m_oferta
    if tema:
        cfg = TEMAS[tema]
        if cfg.get("titulos"):
            kind, modelo, *extra = cfg["titulos"][quando.toordinal() % len(cfg["titulos"])]
            linhas_capa, selo_capa = (extra + [None, None])[:2] if extra else (None, None)
            estilo_titulo = f"tema-{tema}-{kind}"
        else:
            kind, estilo_titulo, modelo = "ate", f"tema-{tema}", cfg["titulo"]
            linhas_capa = selo_capa = None
    titulo = modelo.format(n=n)
    mapa_usos = usos.para_que_serve(ofertas)   # 'para que serve' (só a partir do título da loja; filtrado; falha = sem frase)
    for o in ofertas:
        if o["id"] in mapa_usos:
            o["uso"] = mapa_usos[o["id"]]
    palavra = palavra_do_post(quando, turno, barato, tema)
    # Capa chamativa SEM produto nem preço (pedido do dono, 02/12/2026): o carrossel não começa já com uma oferta; os produtos vêm nas lâminas seguintes.
    pronta = TEMAS[tema].get("capa_pronta") if tema else None
    if pronta and Path(pronta).exists():   # arte pronta (feita no Canva, com o texto dentro): só ajusta ao tamanho do carrossel
        capa = Image.open(pronta).convert("RGB").resize((1080, 1350), Image.LANCZOS)
    elif tema and TEMAS[tema].get("categoria_achados") and fotos:   # capa nova (dono, 13/12/2026): foto real de produto do lote + frase de curiosidade + 'a partir de R$ X' (menor preço da API)
        menor = f"{min(o['preco'] for o in ofertas):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        capa = capa_produto(melhor_foto(fotos), TEMAS[tema]["titulo"], "que valem o clique", f"a partir de R$ {menor}")
    elif tema and TEMAS[tema].get("capa_foto") and fundo_rotativo(quando, turno):   # achados: foto real + título à esquerda (aprovado pelo dono em 09/12/2026, nº 1)
        fundo, espelhar = fundo_rotativo(quando, turno)
        l1, _, l2 = TEMAS[tema]["titulo"].partition(" ")
        capa = capa_foto(fundo, l1, l2, layout="esquerda", espelhar=espelhar)
    elif tema and kind == "foto" and fundo_do_dia(TEMAS[tema], quando, turno)[0]:   # capa com foto de fundo (Gemini, sem texto) + frase curta
        fundo, madeira = fundo_do_dia(TEMAS[tema], quando, turno)
        capa = slide_capa_foto(fundo, *linhas_capa, madeira_ate=madeira)
    elif not tema and fundo_rotativo(quando, turno):   # sem tema: foto real rotativa + título em duas linhas, mesmo estilo
        fundo, espelhar = fundo_rotativo(quando, turno)
        capa = capa_foto(fundo, *linhas_do_titulo(titulo), layout="esquerda", espelhar=espelhar)
    else:
        capa = slide_capa_tema(TEMAS[tema]["capa"], "top" if kind == "foto" else kind, TEMAS[tema]["max_preco"], n, tuple(l.replace("*", "") for l in (linhas_capa or TEMAS[tema].get("linhas") or ())) or None, selo_capa, bool(TEMAS[tema].get("arvore"))) if tema and TEMAS[tema].get("capa") else slide_capa_simples(titulo, n)
    lam = [capa] + [slide_produto(o, f, i, n) for i, (o, f) in enumerate(zip(ofertas, fotos), 1)]
    desloca = 1
    lam.append(slide_final(palavra))
    TMP.mkdir(parents=True, exist_ok=True)
    arquivos, urls = {}, []
    for k, im in enumerate(lam, 1):
        loc = TMP / f"{id_post}-{k:02d}.jpg"
        im.save(loc, quality=93)
        rel = f"posts/{id_post}/slide-{k:02d}.jpg"
        arquivos[rel] = loc
        urls.append(pl.url_publica(rel))
    resumo_img = TMP / f"{id_post}-resumo.jpg"
    resumo(lam).save(resumo_img, quality=88)
    if prever:
        print(f"PRÉVIA {resumo_img} | {n} produtos | tema: {tema or 'nenhum'} | " + "; ".join(o["id"] for o in ofertas))
        print("LEGENDA:\n" + legenda_carrossel(ofertas, titulo, palavra, sum(o["preco"] for o in ofertas) if tema == "combo200" else None, tema))
        return
    ag = {"id": id_post, "tipo": "carrossel", "dia": dia, "data_post": quando.strftime("%Y-%m-%dT%H:%M:%S"),
          "legenda": legenda_carrossel(ofertas, titulo, palavra, sum(o["preco"] for o in ofertas) if tema == "combo200" else None, tema),
          "lembrete": f"📌 Comente e fixe no post: {trava_cta(palavra, numero=True)}",
          "estilo_titulo": estilo_titulo, "tema": tema, "palavra": palavra, "ofertas": ofertas,
          "urls_imagens": urls, "urls_produtos": urls[desloca:desloca + n],  # com capa de produto: lâmina 1 = produto 1; capa simples: produtos a partir da 2
          "status": "aguardando", "geracao": pl.agora_brt().isoformat(timespec="seconds")}
    registrar(ofertas, historico, caminho=TMP / "historico.json")
    tg.pedir_aprovacao_carrossel(id_post, resumo_img, f"{dia} às {quando:%H:%M}", titulo, ag["legenda"], aviso)
    arquivos.update({pl.caminho_agenda(id_post): ag, "historico.json": json.loads((TMP / "historico.json").read_text()),
                     "titulos_recentes.json": recentes[-800:] + [{"dia": dia, "titulo": o["titulo"]} for o in ofertas]})
    try:   # lista para os Stories do Muse: se falhar, o carrossel segue normal
        arquivos.update(stories_muse.arquivos(ag))
    except Exception as e:
        print(f"[stories] não exportado: {type(e).__name__}: {str(e)[:150]}")
    pl.salvar_dados(arquivos, f"Carrossel {id_post}: {n} produtos")
    print(f"Prévia enviada ao dono. Carrossel {id_post} com {n} produtos aguardando aprovação.")


if __name__ == "__main__":
    n = int(sys.argv[sys.argv.index("--produtos") + 1]) if "--produtos" in sys.argv else 6
    turno = sys.argv[sys.argv.index("--turno") + 1] if "--turno" in sys.argv else ""
    hora = int(sys.argv[sys.argv.index("--hora") + 1]) if "--hora" in sys.argv else None
    tema = sys.argv[sys.argv.index("--tema") + 1] if "--tema" in sys.argv else None
    gerar(n, agora="--agora" in sys.argv, forcar="--forcar" in sys.argv, prever="--prever" in sys.argv, turno=turno, hora=hora, tema_forcado=tema)
