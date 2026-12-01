"""Dijkstra.

Busca de menor custo sem heurística (referência para comparar com o A*).

Expande os nós em ordem crescente de custo acumulado g(n). Com custos de aresta
não negativos, o primeiro momento em que o destino sai da fila é garantidamente o
caminho de menor custo. Sem heurística, a busca se espalha em todas as direções
(um "disco" ao redor da origem) até alcançar o destino.

Status: implementado.
"""

from time import perf_counter

from calclib.heap import MinHeap
from planner.graph import GrafoGrade, ResultadoBusca, reconstruir_caminho

INF = float("inf")


def dijkstra(grafo: GrafoGrade, origem: int, destino: int) -> ResultadoBusca:
    """Menor caminho de `origem` a `destino` no grafo. Ids de nó como em GrafoGrade."""
    inicio = perf_counter()

    n = grafo.n_nos
    dist = [INF] * n          # melhor custo conhecido até cada nó
    pai = [-1] * n            # nó anterior no melhor caminho
    dist[origem] = 0.0

    fila: MinHeap[int] = MinHeap()
    fila.push(0.0, origem)
    gerados = 1
    expandidos = 0

    while not fila.vazio():
        d, k = fila.pop()
        if d > dist[k]:
            continue          # entrada obsoleta: k já foi alcançado por um caminho melhor
        expandidos += 1
        if k == destino:
            break
        for k2, custo in grafo.vizinhos(k):
            novo = d + custo
            if novo < dist[k2]:
                dist[k2] = novo
                pai[k2] = k
                fila.push(novo, k2)
                gerados += 1

    achou = dist[destino] < INF
    return ResultadoBusca(
        algoritmo="dijkstra",
        caminho=reconstruir_caminho(pai, destino) if achou else None,
        custo=dist[destino],
        nos_expandidos=expandidos,
        nos_gerados=gerados,
        tempo_s=perf_counter() - inicio,
    )
