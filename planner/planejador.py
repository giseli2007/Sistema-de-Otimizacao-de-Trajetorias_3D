"""Planejador.

Junta malha de elevação + grafo + algoritmo de busca + métricas: dado um relevo (Grid2D)
e dois pontos (x, y) em metros, devolve a trajetória de menor custo entre eles.

Não conhece latitude/longitude nem rede: isso fica em servidor/rotas.py.

Status: implementado.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from calclib.grid import Grid2D
from model.cost import PesosOtimizacao
from model.vehicle import Vehicle
from planner.astar import astar
from planner.dijkstra import dijkstra
from planner.graph import CRITERIOS, GrafoGrade, ResultadoBusca
from planner.metrics import MetricasRota, calcular_metricas

ALGORITMOS = {
    "dijkstra": dijkstra,
    "a-star": astar,
}
_APELIDOS = {"astar": "a-star", "a*": "a-star", "a_star": "a-star"}


class SemCaminhoError(ValueError):
    """Não existe caminho entre os pontos com as restrições pedidas."""


@dataclass(frozen=True)
class Plano:
    """Resultado do planejamento.

    Attributes:
        pontos: poligonal da busca (origem exata, nós da malha, destino exato), em (x, y, z) m.
        pontos_refinados: a mesma poligonal subdividida, com z bilinear (usada nas métricas).
        busca: dados da busca (custo, nós expandidos, tempo).
    """

    algoritmo: str
    criterio: str
    conectividade: int
    pontos: list[tuple[float, float, float]]
    pontos_refinados: list[tuple[float, float, float]]
    busca: ResultadoBusca
    metricas: MetricasRota
    linhas: int
    colunas: int
    dx: float
    dy: float


def normalizar_algoritmo(nome: str) -> str:
    chave = str(nome).strip().lower()
    chave = _APELIDOS.get(chave, chave)
    if chave not in ALGORITMOS:
        raise ValueError(f"Algoritmo desconhecido: '{nome}'. Use 'dijkstra' ou 'a-star'.")
    return chave


def planejar(
    grid: Grid2D,
    origem_xy: tuple[float, float],
    destino_xy: tuple[float, float],
    algoritmo: str = "a-star",
    criterio: str = "distancia",
    conectividade: int = 32,
    veiculo: Vehicle | None = None,
    pesos: PesosOtimizacao | None = None,
    declividade_maxima: float | None = None,
) -> Plano:
    """Calcula a trajetória de menor custo entre dois pontos sobre o relevo.

    Args:
        grid: malha de elevação (metros).
        origem_xy, destino_xy: coordenadas (x, y) em metros, no mesmo referencial da malha.
        algoritmo: 'dijkstra' ou 'a-star'.
        criterio: 'distancia' (menor comprimento sobre o relevo) ou 'esforco' (menor custo
            de energia do veículo, que penaliza subidas).
        conectividade: 8, 16 ou 32 direções por nó (mais direções = caminho mais exato).
        declividade_maxima: se informada (m/m), arestas mais íngremes que isso são proibidas.

    Raises:
        SemCaminhoError: o destino não é alcançável.
        ValueError: parâmetros inválidos ou pontos fora da malha.
    """
    nome = normalizar_algoritmo(algoritmo)
    if criterio not in CRITERIOS:
        raise ValueError(f"Critério inválido: '{criterio}'. Use 'distancia' ou 'esforco'.")

    grafo = GrafoGrade(
        grid,
        conectividade=conectividade,
        criterio=criterio,
        veiculo=veiculo,
        pesos=pesos,
        declividade_maxima=declividade_maxima,
    )
    no_origem = grafo.adicionar_origem(*origem_xy)
    no_destino = grafo.adicionar_destino(*destino_xy)

    busca = ALGORITMOS[nome](grafo, no_origem, no_destino)
    if busca.caminho is None:
        raise SemCaminhoError(
            "Não existe caminho entre os pontos com a declividade máxima permitida."
            if declividade_maxima is not None
            else "Não existe caminho entre os pontos."
        )

    pontos = _sem_repetidos([grafo.posicao(k) for k in busca.caminho])
    if len(pontos) < 2:   # origem e destino coincidem
        pontos = [pontos[0], pontos[0]]
    metricas, refinados = calcular_metricas(
        grid, [(p[0], p[1]) for p in pontos], grafo.veiculo, grafo.pesos
    )

    return Plano(
        algoritmo=nome,
        criterio=criterio,
        conectividade=conectividade,
        pontos=pontos,
        pontos_refinados=refinados,
        busca=busca,
        metricas=metricas,
        linhas=grid.linhas,
        colunas=grid.colunas,
        dx=grid.dx,
        dy=grid.dy,
    )


def _sem_repetidos(pontos: Sequence[tuple[float, float, float]]) -> list[tuple[float, float, float]]:
    """Remove pontos consecutivos com o mesmo (x, y) (ex.: origem exatamente sobre um nó)."""
    saida: list[tuple[float, float, float]] = []
    for p in pontos:
        if saida and abs(p[0] - saida[-1][0]) < 1e-9 and abs(p[1] - saida[-1][1]) < 1e-9:
            continue
        saida.append(p)
    return saida
