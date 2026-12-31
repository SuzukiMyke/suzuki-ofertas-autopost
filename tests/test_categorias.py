"""Tema único por post (relatório de crescimento do dono, 08/12/2026): categoria do dia, filtro por palavra do assunto e gancho da legenda com a soma."""
from datetime import date

import postar_carrossel as pc


def _of(i, titulo, preco):
    return {"id": str(i), "titulo": titulo, "preco": preco, "loja": "Shopee", "fonte": "shopee", "desconto_pct": 50}


def test_categoria_do_dia_roda_e_nunca_repete_em_posts_seguidos():
    seq = [pc.categoria_do_dia(date(2026, 12, d), t)[0] for d in range(9, 16) for t in ("10h", "")]
    assert all(a != b for a, b in zip(seq, seq[1:]))
    assert set(pc.categoria_do_dia(date(2026, 12, 9))) == set(pc.CATEGORIAS_ACHADOS)   # a lista toda fica como reserva


def test_filtro_do_tema_barra_produto_de_outro_assunto():
    casa = pc.TEMAS["cat_casa"]
    assert pc.serve_ao_tema(_of(1, "Organizador de Gavetas 6 Peças", 20), casa)
    assert not pc.serve_ao_tema(_of(2, "Bola de Society Umbro", 40), casa)
    assert not pc.serve_ao_tema(_of(3, "Caixa organizadora para gatos", 30), casa)   # 'gato' está em evita


def test_legenda_do_tema_tem_gancho_com_a_soma_real_e_4_hashtags():
    ofs = [_of(1, "Organizador A", 11.45), _of(2, "Potes B", 42.00), _of(3, "Suporte C", 19.90)]
    leg = pc.legenda_carrossel(ofs, "Achados para organizar a casa", "QUERO", None, "cat_casa")
    assert leg.startswith("Segue o perfil e comenta QUERO + o número pra DM chegar 📩\n\n3 achados pra organizar a casa por R$ 73,35 🔥")
    assert "1. Organizador - R$ 11,45 (-50%)" in leg and "Segue o perfil e comenta QUERO + o número pra DM chegar" in leg
    assert len([h for h in leg.split("\n")[-1].split() if h.startswith("#")]) >= 4


def test_capa_do_tema_usa_foto_e_titulo_sem_numero():
    assert pc.TEMAS["cat_casa"]["capa_foto"] and not any(c.isdigit() for c in pc.TEMAS["cat_casa"]["titulo"])


def test_foto_que_nao_baixa_tira_so_o_produto_e_nao_derruba_a_geracao():
    from ofertas.ranking import filtrar_fotos
    def lado(url):
        if "ruim" in url:
            raise ConnectionError("reset")
        return 900
    ofs = [{"id": "a", "foto": "http://x/ok.jpg"}, {"id": "b", "foto": "http://x/ruim.jpg"}, {"id": "c", "foto": "http://x/ok2.jpg"}]
    assert [o["id"] for o in filtrar_fotos(ofs, lado)] == ["a", "c"]


def test_capa_produto_usa_foto_real_e_tem_o_tamanho_do_carrossel():
    from PIL import Image
    from artes.capa_achados import capa_produto, melhor_foto
    pequena, grande = Image.new("RGB", (200, 200), "red"), Image.new("RGB", (800, 800), "blue")
    assert melhor_foto([pequena, grande]) is grande
    capa = capa_produto(grande, "Achados para a cozinha", "que valem o clique", "a partir de R$ 12,90")
    assert capa.size == (1080, 1350)
    assert capa.getpixel((540, 700)) == (0, 0, 255)   # centro = a foto real do produto


def test_palavra_curta_so_casa_como_palavra_inteira():
    t = pc.TEMAS["cat_pet"]
    assert not pc.serve_ao_tema({"titulo": "Kit Churrasco Espetos Para Air Fryer"}, t)   # es-PET-os não é pet
    assert pc.serve_ao_tema({"titulo": "Caminha Pet Suede"}, t)
    assert pc.serve_ao_tema({"titulo": "Roupa para Pets"}, t)                            # plural
    assert pc.serve_ao_tema({"titulo": "Coleira para cachorro"}, t)


def test_fitness_nao_aceita_blusa_cropped_nem_tapete_de_banheiro():
    t = pc.TEMAS["cat_fitness"]
    assert not pc.serve_ao_tema({"titulo": "Blusa Feminina Cropped Top Halter Frente Única"}, t)
    assert not pc.serve_ao_tema({"titulo": "Tapete de Banheiro Antiderrapante"}, t)
    assert not pc.serve_ao_tema({"titulo": "Corda de Varal Retrátil"}, t)
    assert pc.serve_ao_tema({"titulo": "Tapete Yoga Antiderrapante"}, t)
    assert pc.serve_ao_tema({"titulo": "Corda de Pular Speed"}, t)


def test_casa_e_limpeza_barram_caixa_de_som_jesus_e_fita_de_carro():
    """Carrosséis de 16/12/2026 reprovados: caixa de som Alexa e Jesus em 'organizar a casa'; fita de vedação de carro e refil Oral-B em 'limpeza'."""
    import postar_carrossel as pc
    casa, limpeza = pc.TEMAS["cat_casa"], pc.TEMAS["cat_limpeza"]
    assert not pc.serve_ao_tema({"titulo": "Alaxe Caixa De Som Inteligente Bluetooth LED"}, casa)
    assert not pc.serve_ao_tema({"titulo": "Mini Jesus Sentado Decorativo Oratório Prateleira"}, casa)
    assert pc.serve_ao_tema({"titulo": "Kit Organizadores Com 14 Gavetas Empilhavel"}, casa)
    assert not pc.serve_ao_tema({"titulo": "Fita de Vedação de Esponja Carro Anti-Ruído"}, limpeza)
    assert not pc.serve_ao_tema({"titulo": "Oral-B Refil para Escova Elétrica"}, limpeza)
    assert not pc.serve_ao_tema({"titulo": "Tinta de Parede Acrílica Esponja"}, limpeza)
    assert pc.serve_ao_tema({"titulo": "Limpa Vidros Magnético Dupla Face"}, limpeza)


def test_mesmo_tipo_recente_com_redacao_diferente_conta_como_repetido():
    import pipeline as pl
    from datetime import date
    rec = [{"dia": "2026-12-12", "titulo": "5 pcs Mop Suporte Vassoura Utensílios Organizadores De Vassouras E Rodos"}]
    o = {"titulo": "10 Pcs Suporte Organizador De Vassouras E Rodos Mop Sem Furar"}
    assert pl.parecido_recente(o, rec, hoje=date(2026, 12, 15))


def test_casa_barra_suporte_de_galao_e_de_celular():
    import postar_carrossel as pc
    casa = pc.TEMAS["cat_casa"]
    assert not pc.serve_ao_tema({"titulo": "Suporte para Galão de Água 20 litros com Torneira"}, casa)
    assert not pc.serve_ao_tema({"titulo": "Suporte para Celular de Mesa"}, casa)
    assert pc.serve_ao_tema({"titulo": "Suporte De Shampoo Preto Organizador Banheiro"}, casa)


def test_beleza_barra_tinta_esmalte_de_portao_e_aroma_de_ambiente():
    import postar_carrossel as pc
    b = pc.TEMAS["cat_beleza"]
    assert not pc.serve_ao_tema({"titulo": "Tinta Direto na Ferrugem Esmalte Sintético Para Portão"}, b)
    assert not pc.serve_ao_tema({"titulo": "Essências 20ml + Umidificador Aromas para Casa Perfume Ambiente"}, b)
    assert pc.serve_ao_tema({"titulo": "Esmalte Risque Cremoso Vermelho"}, b)


def test_pet_nao_casa_racao_dentro_de_decoracao():
    import postar_carrossel as pc
    pet = pc.TEMAS["cat_pet"]
    assert not pc.serve_ao_tema({"titulo": "Almofadas Retangular Laço Natal Decoração Super Elegante"}, pet)
    assert pc.serve_ao_tema({"titulo": "Caminha Pet Redonda Sherpa"}, pet)
    assert pc.serve_ao_tema({"titulo": "Ração Premium para Cães 10kg"}, pet)
    assert pc.serve_ao_tema({"titulo": "Kit Organizadores Com 14 Gavetas"}, pc.TEMAS["cat_casa"])


def test_pet_barra_petisqueira_de_festa():
    import postar_carrossel as pc
    pet = pc.TEMAS["cat_pet"]
    assert not pc.serve_ao_tema({"titulo": "5 Unidades vPetisqueira Barquinha Canoa Petiscos Churrasco Festa Frios"}, pet)
    assert pc.serve_ao_tema({"titulo": "Petisco Natural para Cães 500g"}, pet)


def test_fitness_barra_blusinha_e_brinquedo():
    import postar_carrossel as pc
    f = pc.TEMAS["cat_fitness"]
    assert not pc.serve_ao_tema({"titulo": "Blusinha Frente Única Feminina Academia"}, f)
    assert not pc.serve_ao_tema({"titulo": "Laptop Minigame Notebook brinquedo eletrônico crianças treino"}, f)
    assert pc.serve_ao_tema({"titulo": "Cordas de Pular Profissionais Academia"}, f)


def test_fitness_barra_garrafa_de_azeite_e_mordedor_de_bebe():
    import postar_carrossel as pc
    f = pc.TEMAS["cat_fitness"]
    assert not pc.serve_ao_tema({"titulo": "LYOR - Garrafa para Azeite de Vidro com Tampa Plástica 200ml"}, f)
    assert not pc.serve_ao_tema({"titulo": "Kit 6 Peças Mordedor Bebe Sensorial Silicone Chocalho Halter Baby"}, f)
    assert pc.serve_ao_tema({"titulo": "Garrafa Academia Squeeze 1 Litro"}, f)


def test_fitness_barra_pillow_top_de_cama():
    import postar_carrossel as pc
    f = pc.TEMAS["cat_fitness"]
    assert not pc.serve_ao_tema({"titulo": "Pillow Top Massageador Colchonete Caixa De Ovo Anti-escaras Solteiro Casal Queen"}, f)
    assert pc.serve_ao_tema({"titulo": "Colchonete de Academia Yoga Pilates 90x40"}, f)


def test_repeticao_30_dias_mesmo_produto_e_14_dias_mesmo_tipo():
    import pipeline as pl
    from datetime import date
    hoje = date(2026, 12, 19)
    ovos = {"titulo": "Porta Ovos Geladeira 20 a 30 Ovos Dispenser Rolante 4 Andares"}
    # mesmo produto 20 dias atrás: ainda barra; 35 dias atrás: libera
    assert pl.parecido_recente(ovos, [{"dia": "2026-11-29", "titulo": "Porta Ovos 4 Andares Rolante Geladeira Ovos Dispenser"}], hoje=hoje)
    assert not pl.parecido_recente(ovos, [{"dia": "2026-11-10", "titulo": "Porta Ovos 4 Andares Rolante Geladeira Ovos Dispenser"}], hoje=hoje)
    # mesmo tipo (redação diferente) barra em 14 dias, libera depois
    v = {"titulo": "10 Pcs Suporte Organizador De Vassouras E Rodos Mop"}
    r = "5 pcs Mop Suporte Vassoura Utensílios Multiuso Organizadores De Vassouras E Rodos"
    assert pl.parecido_recente(v, [{"dia": "2026-12-10", "titulo": r}], hoje=hoje)
    assert not pl.parecido_recente(v, [{"dia": "2026-11-10", "titulo": r}], hoje=hoje)   # passou dos 30 dias


def test_casa_barra_sutia_que_casou_por_suporte():
    import postar_carrossel as pc
    casa = pc.TEMAS["cat_casa"]
    assert not pc.serve_ao_tema({"titulo": "Sutiã Top Sem Alça Fecho Frontal Sem fio Suporte alto Perfeito para Conforto Diário"}, casa)
    assert pc.serve_ao_tema({"titulo": "Moderna Sapateira Multiuso 4 andares"}, casa)


def test_casa_nao_aceita_suporte_solto_de_ferramenta_ou_telefone():
    import postar_carrossel as pc
    casa = pc.TEMAS["cat_casa"]
    assert not pc.serve_ao_tema({"titulo": "Haste Eixo Suporte Adaptador Universal Disco De Corte Furadeira"}, casa)
    assert not pc.serve_ao_tema({"titulo": "Suporte De Ventosa De Silicone Para Telefone"}, casa)
    assert pc.serve_ao_tema({"titulo": "Kit 2 Suportes Porta Shampoo Organizador Banheiro"}, casa)
    assert pc.serve_ao_tema({"titulo": "Suporte de Parede Multifuncional Caixa de Armazenamento"}, casa)


def test_tipo_com_so_duas_palavras_em_comum_nao_barra():
    """Com 2 palavras o catálogo secava (casa 63 -> 6 candidatos); com 3 só bloqueia o mesmo tipo de verdade."""
    import pipeline as pl
    from datetime import date
    novo = {"titulo": "Suporte De Parede Para Vassouras Rodo"}
    rec = [{"dia": "2026-12-15", "titulo": "Kit Prateleira Banheiro Rodo Vassoura Grande Cozinha"}]
    assert not pl.parecido_recente(novo, rec, hoje=date(2026, 12, 19))


def test_categorias_novas_barram_o_que_nao_combina():
    import postar_carrossel as pc
    assert pc.serve_ao_tema({"titulo": "Kit Lencol Extra Macio 400 Fios Micropercal"}, pc.TEMAS["cat_cama_banho"])
    assert not pc.serve_ao_tema({"titulo": "Travesseiro Encosto Anatômico Pós Cirúrgico"}, pc.TEMAS["cat_cama_banho"])
    assert pc.serve_ao_tema({"titulo": "Kit De Ferramentas 46 Peças Jogo De Soquetes"}, pc.TEMAS["cat_ferramentas"])
    assert not pc.serve_ao_tema({"titulo": "Parafina Bronzeadora Morena Efeito Fita Isolante"}, pc.TEMAS["cat_ferramentas"])
    assert pc.serve_ao_tema({"titulo": "Agenda Executiva 2027 Caderno de Planejamento"}, pc.TEMAS["cat_escritorio"])
    assert not pc.serve_ao_tema({"titulo": "Caneta Lapis Henna Efeito Microblading Sobrancelhas"}, pc.TEMAS["cat_escritorio"])
    assert pc.serve_ao_tema({"titulo": "Kit 7 Pecas Bolsa Organizadoras Para Mala Viagem"}, pc.TEMAS["cat_viagem"])
    assert not pc.serve_ao_tema({"titulo": "Cadeado Bicicleta Corrente Reforçado"}, pc.TEMAS["cat_viagem"])
    assert pc.serve_ao_tema({"titulo": "Mangueira de Jardim Trançada 3 Camadas"}, pc.TEMAS["cat_jardim"])
    assert not pc.serve_ao_tema({"titulo": "Torneira de Cozinha Gourmet Mangueira Flexível"}, pc.TEMAS["cat_jardim"])
    assert len(pc.CATEGORIAS_ACHADOS) == 12


def test_ferramentas_sem_aplicador_de_botao_e_com_teto_menor():
    import postar_carrossel as pc
    f = pc.TEMAS["cat_ferramentas"]
    assert not pc.serve_ao_tema({"titulo": "Alicate Aplicador com 160 Botões de Pressão de Metal, Kit para Roupas"}, f)
    assert pc.serve_ao_tema({"titulo": "Alicate Universal Titanium Descascador Crimpador"}, f)
    assert f["max_preco"] == 60


def test_casa_barra_necessaire_de_maquiagem():
    import postar_carrossel as pc
    casa = pc.TEMAS["cat_casa"]
    assert not pc.serve_ao_tema({"titulo": "Necessaire Feminina Personalizada com Alça Porta Maquiagem Bolsa Viagem"}, casa)
    assert pc.serve_ao_tema({"titulo": "Caixa Organizadora 60 Litros Transparente Com Tampa"}, casa)


def test_anuncio_com_varias_opcoes_fica_de_fora():
    import postar_carrossel as pc
    f = pc.TEMAS["cat_ferramentas"]
    for titulo in ("Kit 6/12 Brocas 3 em 1", "1/2/3 Caneta Rejunte", "10/40/30/20 Fita Isolante"):
        assert not pc.serve_ao_tema({"titulo": titulo}, f, exigir=False), titulo
    assert pc.serve_ao_tema({"titulo": "Jogo Soquete Longo 1/2 Impacto 10 Peças"}, f, exigir=False)


def test_fita_isolante_nao_volta_em_poucos_dias():
    from datetime import date

    import pipeline as pl
    recentes = [{"dia": "2026-12-22", "titulo": "Fita Isolante Colorida Antichama"}]
    nova = {"titulo": "Fita isolante, 19 mm x 10 m, Branca VONDER"}
    assert pl.parecido_recente(nova, recentes, date(2026, 12, 26))
    assert not pl.parecido_recente(nova, recentes, date(2027, 1, 20))


def test_ferramentas_sem_tomada():
    import postar_carrossel as pc
    assert not pc.serve_ao_tema({"titulo": "Tomada Dupla De Parede Com Usb E Usb-c 10a"}, pc.TEMAS["cat_ferramentas"], exigir=False)


def test_casa_sem_pasta_de_documento_nem_opcoes_com_ou():
    import postar_carrossel as pc
    casa = pc.TEMAS["cat_casa"]
    assert not pc.serve_ao_tema({"titulo": "Porta Temperos Giratório 6, 9 ou 12 Potes de Vidro"}, casa, exigir=False)
    assert not pc.serve_ao_tema({"titulo": "Pasta Sanfonada Para Documento A4"}, casa, exigir=False)
    assert pc.serve_ao_tema({"titulo": "Kit Organizadores Com 14 Multiuso Gavetas"}, casa)


def test_adesivo_de_peito_nao_entra_na_cozinha():
    """29/12/2026: "em Forma de Manga" casava com "forma" e o adesivo de peito foi parar no carrossel de cozinha."""
    adesivo = {"titulo": "Adesivos Para O Peito Em Forma De Manga De Silicone Levantam Pétalas De Auto-Adesivas Sem Alças Tampa Invisível"}
    t = pc.TEMAS["cat_cozinha"]
    assert not pc.serve_ao_tema(adesivo, t)
    assert not pc.serve_ao_tema(adesivo, t, exigir=False)
    assert not pc.serve_ao_tema({"titulo": "Enfeite em forma de coração"}, t)
    assert pc.serve_ao_tema({"titulo": "Forma de silicone para bolo"}, t)


def test_beleza_sem_a_ia_nao_aceita_placa_sabao_nem_garrafa():
    """29/12/2026: a conferência da IA falhou e o filtro de palavras levou placa, sabão em pó e garrafa térmica para beleza."""
    t = pc.TEMAS["cat_beleza"]
    for titulo in ("Frase Qual A Cor De Hoje? Com Esmalte Para Salão Manicure",
                   "Sabão em Pó Premium 1,2,3 ou 4Kg | Limpeza Profunda e Perfume Duradouro",
                   "Garrafa Inox Térmica Com Capinha Protetora De Silicone"):
        assert not pc.serve_ao_tema({"titulo": titulo}, t), titulo
    assert pc.serve_ao_tema({"titulo": "NIVEA Loção Deo-Hidratante Corporal Milk 200ml"}, t)


def test_celular_e_pet_sem_a_ia_nao_aceitam_os_intrusos_de_30_12():
    """30/12/2026: sem a conferência da IA entraram vassoura e adaptador de tomada no de celular, pegador de gelo e bermudas no de pet."""
    for tema, titulo in (("cat_celular", "Suporte De Parede Vassoura Rodo Pá Organizador Inox Com Gancho"),
                         ("cat_celular", "Adaptador Tomada 20a P/ 10a Carregador Carro Elétrico Bivolt"),
                         ("cat_pet", "Pegador de Gelo em Aço Inox para Bar Bebidas e Drinks Petiscos"),
                         ("cat_pet", "Kit 4 Bermudas Masculinas Tactel Caminhada Academia Piscina Praia")):
        assert not pc.serve_ao_tema({"titulo": titulo}, pc.TEMAS[tema]), titulo
    for tema, titulo in (("cat_celular", "Suporte para Celular de Mesa Ajustável"),
                         ("cat_celular", "Carregador de Tomada Turbo 20W USB-C"),
                         ("cat_pet", "Cama Caminha Pet Suede com Zíper")):
        assert pc.serve_ao_tema({"titulo": titulo}, pc.TEMAS[tema]), titulo


def test_nao_repete_mop_limpa_vidros_nem_roupeiro_ja_postados():
    """30/12/2026: o dono reclamou de item repetido e já postado (mop 11 dias antes, limpa vidros 18, roupeiro 4)."""
    from datetime import date

    import pipeline as pl
    import postar_carrossel as pc
    recentes = [{"dia": "2026-12-12", "titulo": "Limpa Vidros Jimo Spray Aerossol 400ml"},
                {"dia": "2026-12-19", "titulo": "Esfregao Rodo Limpeza Triangulo Mop Giratorio 360"},
                {"dia": "2026-12-26", "titulo": "Guarda Roupa Dobrável Armário Roupeiro Cabideiro"}]
    for titulo in ("Limpa Vidros Magnético Dupla Face", "Cabo Mop Giratório Completo 140 Cm", "Roupeiro Cesto de Roupas Grande 72 Litros"):
        assert pl.parecido_recente({"titulo": titulo}, recentes, date(2026, 12, 30)), titulo
    for titulo in ("Kit Com 10 Cuecas Box Microfibra", "Esponja Silicone Escova Banho Lava Corpo"):
        assert not pc.serve_ao_tema({"titulo": titulo}, pc.TEMAS["cat_limpeza"]), titulo


def test_escritorio_sem_a_ia_nao_aceita_unha_maquiagem_nem_varias_cores():
    """30/12/2026: kit de unha, porta-maquiagem, bobina e lápis "12 / 24 / 36" (preço do menor) entraram no de escritório."""
    import postar_carrossel as pc
    t = pc.TEMAS["cat_escritorio"]
    for titulo in ("Lápis de Cor 12 / 24 / 36 / 48 Cores Escolar Sextavado",
                   "Papel Bobina Rolo Semi Kraft Pardo Embalagem",
                   "Kit Polygel + Lixadeira Caneta + Cabine Sun Mini",
                   "Caixa de Armazenamento Rotativa Para Pincéis e Maquiagens, Organizador de Mesa"):
        assert not pc.serve_ao_tema({"titulo": titulo}, t), titulo
    assert pc.serve_ao_tema({"titulo": "Caderno Tipo Moleskine Sketchbook Sem Pauta"}, t)


def test_casa_sem_a_ia_nao_aceita_canfora_nem_gancho_ja_postado():
    """30/12/2026: pastilha de cânfora entrou em organização por "gavetas", e gancho adesivo voltou 17 dias depois."""
    from datetime import date

    import pipeline as pl
    import postar_carrossel as pc
    assert not pc.serve_ao_tema({"titulo": "Pastilhas de Cânfora Antimofo para Armários e Gavetas"}, pc.TEMAS["cat_casa"])
    recentes = [{"dia": "2026-12-13", "titulo": "Gancho de Parede Cabide Auto Adesivo"}]
    assert pl.parecido_recente({"titulo": "15 PCS Ganchos De Parede Autocolantes"}, recentes, date(2026, 12, 30))


def test_nao_repete_kit_viagem_de_frascos():
    """30/12/2026: o kit de frascos de viagem voltou 17 dias depois de publicado (14/12)."""
    from datetime import date

    import pipeline as pl
    recentes = [{"dia": "2026-12-14", "titulo": "Kit Viagem 11 Peças Frascos para Shampoo, Creme e Sabonete Líquido"}]
    assert pl.parecido_recente({"titulo": "Kit Viagem para Cosméticos - Frascos de Spray, Loção e Perfume"}, recentes, date(2026, 12, 31))
