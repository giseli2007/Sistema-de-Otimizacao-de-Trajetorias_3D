import math
import random
from math import gcd

import pytest

from calclib.grid import Grid2D
from calclib.interp import bilinear
from model.cost import PesosOtimizacao, custo_segmento
from model.vehicle import PERFIS_VEICULOS
from planner.graph import GrafoGrade, deslocamentos
from planner.planejador import SemCaminhoError, normalizar_algoritmo, planejar
from terreno.synthetic import criar_plano, criar_rampa


def relevo_suave(n=90, d=30.0, semente=3):
    """Relevo realista: soma de gaussianas largas (declives de dezenas de %)."""
    rnd = random.Random(semente)
    gauss = [
        (rnd.uniform(0, n * d), rnd.uniform(0, n * d), rnd.uniform(250, 900), rnd.uniform(-120, 160))
        for _ in range(10)
    ]
    dados = [
        [
            600 + sum(h * math.exp(-((j * d - cx) ** 2 + (i * d - cy) ** 2) / (2 * r * r)) for cx, cy, r, h in gauss)
            for j in range(n)
        ]
        for i in range(n)
    ]
    return Grid2D(dados, d, d)


def pares_aleatorios(grade, quantidade, semente=11):
    rnd = random.Random(semente)
    largura = (grade.colunas - 1) * grade.dx
    altura = (grade.linhas - 1) * grade.dy
    pares = []
    while len(pares) < quantidade:
        a = (rnd.uniform(0.05, 0.95) * largura, rnd.uniform(0.05, 0.95) * altura)
        b = (rnd.uniform(0.05, 0.95) * largura, rnd.uniform(0.05, 0.95) * altura)
        if math.hypot(a[0] - b[0], a[1] - b[1]) > 4 * grade.dx:
            pares.append((a, b))
    return pares


# ----------------------------------------------------------------- vizinhança


def test_vizinhanca_tem_8_16_32_direcoes_primitivas():
    assert len(deslocamentos(8)) == 8
    assert len(deslocamentos(16)) == 16
    assert len(deslocamentos(32)) == 32

    for conectividade in (8, 16, 32):
        for di, dj in deslocamentos(conectividade):
            assert gcd(abs(di), abs(dj)) == 1


def test_conectividade_invalida():
    with pytest.raises(ValueError):
        deslocamentos(12)

    with pytest.raises(ValueError):
        GrafoGrade(criar_plano().grid, conectividade=4)


def test_criterio_invalido():
    with pytest.raises(ValueError):
        GrafoGrade(criar_plano().grid, criterio="rapido")


# ------------------------------------------------------------ custo das arestas


def test_custo_de_aresta_rapido_igual_ao_custo_geral_sobre_a_superficie():
    """`vizinhos` usa cortes pré-calculados; `custo_superficie` integra com bilinear. Têm de coincidir."""
    grade = relevo_suave()
    rnd = random.Random(5)

    for criterio in ("distancia", "esforco"):
        grafo = GrafoGrade(grade, 32, criterio)
        for _ in range(300):
            k = rnd.randrange(grafo.n_grade)
            for k2, custo in grafo.vizinhos(k)[:8]:
                geral = grafo.custo_superficie(grafo.posicao(k), grafo.posicao(k2))
                assert custo == pytest.approx(geral, rel=1e-12)


def test_custo_de_aresta_esforco_igual_ao_custo_segmento_do_modelo():
    """Para arestas sem cortes (horizontal, vertical, diagonal) o custo é o de model.cost.custo_segmento."""
    grade = relevo_suave()
    veiculo = PERFIS_VEICULOS["4x4"]
    pesos = PesosOtimizacao(peso_declividade=1.7)
    grafo = GrafoGrade(grade, 8, "esforco", veiculo=veiculo, pesos=pesos)
    rnd = random.Random(8)

    for _ in range(300):
        i, j = rnd.randrange(1, grade.linhas - 1), rnd.randrange(1, grade.colunas - 1)
        k = i * grade.colunas + j
        for k2, custo in grafo.vizinhos(k):
            i2, j2 = divmod(k2, grade.colunas)
            esperado = custo_segmento(grade, (i, j), (i2, j2), veiculo, pesos)
            assert custo == pytest.approx(esperado, rel=1e-10)


def test_arestas_longas_seguem_a_superficie_e_nao_a_corda():
    """Uma aresta (1,2) cruza uma linha da malha: o custo passa pela altitude interpolada ali."""
    # Cume ao longo da coluna j = 1 (altura 50): a corda direta de (0,0) a (1,2) "pularia" o cume.
    dados = [[0.0, 50.0, 0.0, 0.0] for _ in range(4)]
    grade = Grid2D(dados, 10.0, 10.0)
    grafo = GrafoGrade(grade, 16)
    custo = dict(grafo.vizinhos(0))[1 * grade.colunas + 2]   # de (0,0) para (1,2)

    corda = math.sqrt(10.0**2 + 20.0**2)   # corda reta (altitudes iguais nas pontas)
    assert custo > corda + 50   # passa por cima do cume (z = 25 no cruzamento da linha j=1)


# --------------------------------------------------------- heurística e otimalidade


def test_heuristica_consistente():
    """h(k) <= custo(k, k2) + h(k2) para toda aresta (e h(objetivo)=0) => admissível e A* ótimo."""
    grade = relevo_suave()
    rnd = random.Random(2)

    for criterio in ("distancia", "esforco"):
        grafo = GrafoGrade(grade, 32, criterio)
        objetivo = grafo.adicionar_destino(1234.5, 1500.5)
        h = grafo.heuristica_para(objetivo)
        assert h(objetivo) == 0.0

        for _ in range(400):
            k = rnd.randrange(grafo.n_grade)
            for k2, custo in grafo.vizinhos(k):
                assert h(k) <= custo + h(k2) + 1e-9


def test_astar_e_dijkstra_encontram_o_mesmo_custo_otimo():
    grade = relevo_suave()

    for criterio in ("distancia", "esforco"):
        for conectividade in (8, 16, 32):
            for origem, destino in pares_aleatorios(grade, 4, semente=conectividade):
                d = planejar(grade, origem, destino, "dijkstra", criterio, conectividade)
                a = planejar(grade, origem, destino, "a-star", criterio, conectividade)
                assert a.busca.custo == pytest.approx(d.busca.custo, rel=1e-9)


def test_astar_expande_menos_nos_que_dijkstra():
    grade = relevo_suave()
    total_d = total_a = 0

    for origem, destino in pares_aleatorios(grade, 6):
        d = planejar(grade, origem, destino, "dijkstra")
        a = planejar(grade, origem, destino, "a-star")
        assert a.busca.nos_expandidos <= d.busca.nos_expandidos
        total_d += d.busca.nos_expandidos
        total_a += a.busca.nos_expandidos

    assert total_a < total_d / 2


def test_custo_da_busca_coincide_com_o_comprimento_integrado():
    """Com arestas integradas sobre a superfície, o custo da busca é o comprimento 3D da trajetória."""
    grade = relevo_suave()

    for origem, destino in pares_aleatorios(grade, 5):
        plano = planejar(grade, origem, destino, "a-star", "distancia", 32)
        assert plano.metricas.comprimento_3d == pytest.approx(plano.busca.custo, rel=2e-4)


# ------------------------------------------------------------ precisão (analítica)


def test_plano_trajetoria_proxima_da_reta():
    """No plano a geodésica é a reta. Erro máximo teórico: 8,2 % / 2,7 % / 0,5 % (8/16/32 direções)."""
    grade = criar_plano(linhas=120, colunas=120, dx=25.0, dy=25.0).grid
    origem, destino = (100.37, 211.9), (2650.2, 1710.6)
    reta = math.hypot(destino[0] - origem[0], destino[1] - origem[1])
    limites = {8: 0.0825, 16: 0.0275, 32: 0.0055}

    for conectividade, limite in limites.items():
        for algoritmo in ("dijkstra", "a-star"):
            plano = planejar(grade, origem, destino, algoritmo, "distancia", conectividade)
            erro = plano.busca.custo / reta - 1.0
            assert 0.0 <= erro < limite


def test_mais_direcoes_nunca_piora_a_trajetoria():
    grade = relevo_suave()

    for origem, destino in pares_aleatorios(grade, 4):
        c8 = planejar(grade, origem, destino, "a-star", "distancia", 8).busca.custo
        c16 = planejar(grade, origem, destino, "a-star", "distancia", 16).busca.custo
        c32 = planejar(grade, origem, destino, "a-star", "distancia", 32).busca.custo
        assert c16 <= c8 + 1e-9
        assert c32 <= c16 + 1e-9


def test_rampa_ao_longo_da_inclinacao_comprimento_exato():
    """Numa rampa z = 0,3·x, indo de x=0 a x=1000 pela direção x: L = sqrt(1000² + 300²)."""
    grade = criar_rampa(linhas=20, colunas=60, dx=25.0, dy=25.0, inclinacao=0.3).grid
    origem, destino = (0.0, 250.0), (1000.0, 250.0)   # ambos exatamente sobre nós da malha
    esperado = math.hypot(1000.0, 300.0)

    for algoritmo in ("dijkstra", "a-star"):
        plano = planejar(grade, origem, destino, algoritmo, "distancia", 32)
        assert plano.busca.custo == pytest.approx(esperado, rel=1e-9)
        assert plano.metricas.comprimento_3d == pytest.approx(esperado, rel=1e-9)


def test_metricas_na_rampa():
    grade = criar_rampa(linhas=20, colunas=60, dx=25.0, dy=25.0, inclinacao=0.10).grid
    plano = planejar(grade, (0.0, 250.0), (1000.0, 250.0), "a-star")
    m = plano.metricas

    assert m.comprimento_2d == pytest.approx(1000.0, rel=1e-9)
    assert m.ganho_altitude == pytest.approx(100.0, rel=1e-9)
    assert m.perda_altitude == pytest.approx(0.0, abs=1e-9)
    assert m.inclinacao_maxima == pytest.approx(0.10, rel=1e-6)
    assert m.inclinacao_maxima_graus == pytest.approx(math.degrees(math.atan(0.10)), rel=1e-6)
    assert m.energia > m.comprimento_3d   # subir custa mais que andar no plano


def test_esforco_evita_subida_quando_compensa():
    """Um paredão entre origem e destino: o critério 'esforco' contorna, o de 'distancia' também
    escolhe o mais curto, mas sobre o paredão o esforço é bem maior."""
    n = 60
    dados = [[100.0 + (150.0 if 20 <= j <= 24 and 8 <= i <= 51 else 0.0) for j in range(n)] for i in range(n)]
    grade = Grid2D(dados, 20.0, 20.0)
    origem, destino = (200.0, 600.0), (1000.0, 600.0)

    curto = planejar(grade, origem, destino, "a-star", "distancia", 32)
    esforco = planejar(grade, origem, destino, "a-star", "esforco", 32)

    assert esforco.metricas.energia <= curto.metricas.energia + 1e-9
    assert esforco.metricas.ganho_altitude < curto.metricas.ganho_altitude


# ----------------------------------------------------------- pontos de origem/destino


def test_origem_e_destino_exatos():
    grade = relevo_suave()
    origem, destino = (333.33, 487.71), (2012.9, 1888.4)

    plano = planejar(grade, origem, destino, "a-star")

    assert plano.pontos[0][:2] == origem
    assert plano.pontos[-1][:2] == destino
    assert plano.pontos[0][2] == pytest.approx(bilinear(grade, *origem))
    assert plano.pontos[-1][2] == pytest.approx(bilinear(grade, *destino))


def test_pontos_na_mesma_celula_ligam_direto():
    grade = criar_plano(linhas=10, colunas=10, dx=30.0, dy=30.0).grid
    origem, destino = (100.0, 100.0), (110.0, 118.0)

    for algoritmo in ("dijkstra", "a-star"):
        plano = planejar(grade, origem, destino, algoritmo)
        assert len(plano.pontos) == 2
        assert plano.busca.custo == pytest.approx(math.hypot(10.0, 18.0), rel=1e-12)


def test_origem_igual_ao_destino():
    grade = criar_plano(linhas=10, colunas=10).grid
    plano = planejar(grade, (50.0, 50.0), (50.0, 50.0), "dijkstra")

    assert plano.busca.custo == 0.0
    assert plano.metricas.comprimento_3d == 0.0


def test_ponto_fora_da_malha():
    grade = criar_plano(linhas=10, colunas=10, dx=10.0, dy=10.0).grid

    with pytest.raises(ValueError):
        planejar(grade, (-5.0, 20.0), (50.0, 50.0))

    with pytest.raises(ValueError):
        planejar(grade, (20.0, 20.0), (50.0, 5000.0))


# ------------------------------------------------------------------- restrições


def test_declividade_maxima_e_respeitada():
    grade = criar_rampa(linhas=40, colunas=40, dx=20.0, dy=20.0, inclinacao=0.30).grid
    origem, destino = (40.0, 400.0), (700.0, 400.0)
    limite = 0.20

    livre = planejar(grade, origem, destino, "a-star")
    restrito = planejar(grade, origem, destino, "a-star", declividade_maxima=limite)

    assert livre.metricas.inclinacao_maxima == pytest.approx(0.30, rel=1e-6)
    assert restrito.metricas.inclinacao_maxima <= limite + 1e-9
    assert restrito.busca.custo > livre.busca.custo   # precisou ziguezaguear


def test_declividade_maxima_igual_nos_dois_algoritmos():
    grade = criar_rampa(linhas=40, colunas=40, dx=20.0, dy=20.0, inclinacao=0.30).grid
    d = planejar(grade, (40.0, 400.0), (700.0, 400.0), "dijkstra", declividade_maxima=0.2)
    a = planejar(grade, (40.0, 400.0), (700.0, 400.0), "a-star", declividade_maxima=0.2)

    assert a.busca.custo == pytest.approx(d.busca.custo, rel=1e-9)


def test_sem_caminho_quando_a_declividade_impede():
    grade = criar_rampa(linhas=40, colunas=40, dx=20.0, dy=20.0, inclinacao=0.30).grid

    for algoritmo in ("dijkstra", "a-star"):
        with pytest.raises(SemCaminhoError):
            planejar(grade, (40.0, 400.0), (700.0, 400.0), algoritmo, declividade_maxima=0.02)


def test_declividade_maxima_invalida():
    with pytest.raises(ValueError):
        GrafoGrade(criar_plano().grid, declividade_maxima=0.0)


# ------------------------------------------------------------------- nomes


def test_nomes_de_algoritmo():
    assert normalizar_algoritmo("dijkstra") == "dijkstra"
    assert normalizar_algoritmo("a-star") == "a-star"
    assert normalizar_algoritmo("A*") == "a-star"
    assert normalizar_algoritmo("astar") == "a-star"

    with pytest.raises(ValueError):
        normalizar_algoritmo("bfs")
