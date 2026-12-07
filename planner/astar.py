"""A*.

Busca de menor custo com heurística.

Expande os nós em ordem crescente de f(n) = g(n) + h(n), onde g é o custo já
acumulado e h é uma estimativa do custo restante até o destino. Aqui h é a distância
reta 3D até o destino (vezes o menor custo unitário possível), que é admissível e
consistente (veja GrafoGrade.heuristica_para). Com isso o A* devolve exatamente o
mesmo custo ótimo do Dijkstra, mas a busca se concentra num corredor entre origem e
destino em vez de se espalhar em todas as direções.

Status: implementado.
"""

from time import perf_counter

from calclib.heap import MinHeap
from planner.graph import GrafoGrade, ResultadoBusca, reconstruir_caminho

INF = float("inf")


def astar(grafo: GrafoGrade, origem: int, destino: int) -> ResultadoBusca:
    """Menor caminho de `origem` a `destino` no grafo. Ids de nó como em GrafoGrade."""
    inicio = perf_counter()

    n = grafo.n_nos
    g = [INF] * n             # custo acumulado conhecido até cada nó
    pai = [-1] * n
    g[origem] = 0.0
    h = grafo.heuristica_para(destino)

    # Cada entrada da fila guarda (nó, g no momento da inserção) para detectar entradas obsoletas.
    fila: MinHeap[tuple[int, float]] = MinHeap()
    fila.push(h(origem), (origem, 0.0))
    gerados = 1
    expandidos = 0

    while not fila.vazio():
        _, (k, gk) = fila.pop()
        if gk > g[k]:
            continue          # obsoleta: existe um caminho melhor até k
        expandidos += 1
        if k == destino:
            break
        for k2, custo in grafo.vizinhos(k):
            novo = gk + custo
            if novo < g[k2]:
                g[k2] = novo
                pai[k2] = k
                fila.push(novo + h(k2), (k2, novo))
                gerados += 1

    achou = g[destino] < INF
    return ResultadoBusca(
        algoritmo="a-star",
        caminho=reconstruir_caminho(pai, destino) if achou else None,
        custo=g[destino],
        nos_expandidos=expandidos,
        nos_gerados=gerados,
        tempo_s=perf_counter() - inicio,
    )
