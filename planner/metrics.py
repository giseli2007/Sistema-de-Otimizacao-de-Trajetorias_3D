"""Métricas da rota.

Distância, ganho/perda de altitude, declividade máxima e custo total.

As métricas NÃO usam os custos de aresta da busca (cordas entre nós da malha): a
poligonal do caminho é refinada em passos de ~1/4 de célula e a altitude de cada
ponto vem da interpolação bilinear z = f(x, y). A soma sobre a poligonal refinada
aproxima as integrais de linha ao longo da curva sobre a superfície:

    comprimento 3D = ∫ sqrt(1 + (dz/ds)²) ds        (ds = elemento de arco planimétrico)
    inclinação     = max |dz/ds|
    energia        = ∫ consumo · fator_rampa(dz/ds) · sqrt(1 + (dz/ds)²) ds

O erro da soma é O(passo²), então 1/4 de célula já deixa o erro numérico muito abaixo
do erro do próprio modelo digital de elevação.

Status: implementado.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

from calclib.grid import Grid2D
from calclib.integrate import comprimento_caminho
from calclib.interp import bilinear
from model.cost import PesosOtimizacao, criar_funcao_custo
from model.vehicle import PERFIS_VEICULOS, Vehicle

Ponto3D = tuple[float, float, float]


@dataclass(frozen=True)
class MetricasRota:
    """Resumo de uma rota (distâncias em m, inclinação em razão m/m)."""

    comprimento_3d: float       # comprimento real sobre o relevo
    comprimento_2d: float       # comprimento projetado no plano (como no mapa)
    ganho_altitude: float       # soma das subidas
    perda_altitude: float       # soma das descidas
    inclinacao_maxima: float    # maior |dz/ds| ao longo do percurso
    inclinacao_media: float     # ganho+perda sobre comprimento 2D (média de |dz/ds|)
    energia: float              # custo de esforço do veículo (unidades do modelo)
    altitude_min: float
    altitude_max: float

    @property
    def inclinacao_maxima_graus(self) -> float:
        return math.degrees(math.atan(self.inclinacao_maxima))


def z_na_grade(grid: Grid2D, x: float, y: float) -> float:
    """Altitude bilinear em (x, y); pontos ligeiramente fora (erro de arredondamento) são
    levados para dentro da malha."""
    x = min(max(x, grid.origem_x), grid.origem_x + (grid.colunas - 1) * grid.dx)
    y = min(max(y, grid.origem_y), grid.origem_y + (grid.linhas - 1) * grid.dy)
    return bilinear(grid, x, y)


def refinar_poligonal(
    grid: Grid2D,
    pontos_xy: Sequence[tuple[float, float]],
    passo: float | None = None,
) -> list[Ponto3D]:
    """Subdivide a poligonal (x, y) em passos <= `passo` e associa a altitude bilinear a cada ponto.

    `passo` padrão: 1/4 do menor lado da célula.
    """
    if passo is None:
        passo = min(grid.dx, grid.dy) / 4.0
    if passo <= 0:
        raise ValueError("O passo de refinamento deve ser positivo.")

    saida: list[Ponto3D] = []
    for n, (x1, y1) in enumerate(pontos_xy):
        if n == 0:
            saida.append((x1, y1, z_na_grade(grid, x1, y1)))
            continue
        x0, y0 = pontos_xy[n - 1]
        comprimento = math.hypot(x1 - x0, y1 - y0)
        partes = max(1, math.ceil(comprimento / passo))
        for m in range(1, partes + 1):
            t = m / partes
            x, y = x0 + t * (x1 - x0), y0 + t * (y1 - y0)
            saida.append((x, y, z_na_grade(grid, x, y)))
    return saida


def calcular_metricas(
    grid: Grid2D,
    pontos_xy: Sequence[tuple[float, float]],
    veiculo: Vehicle | None = None,
    pesos: PesosOtimizacao | None = None,
    passo: float | None = None,
) -> tuple[MetricasRota, list[Ponto3D]]:
    """Calcula as métricas da poligonal (x, y) sobre o relevo `grid`.

    Returns:
        (métricas, poligonal refinada em 3D)
    """
    if len(pontos_xy) < 2:
        raise ValueError("A rota precisa de pelo menos dois pontos.")

    veiculo = veiculo or PERFIS_VEICULOS["padrao"]
    custo = criar_funcao_custo(veiculo, pesos)
    fino = refinar_poligonal(grid, pontos_xy, passo)

    c2d = ganho = perda = energia = 0.0
    inc_max = 0.0
    for (x0, y0, z0), (x1, y1, z1) in zip(fino, fino[1:]):
        ds = math.hypot(x1 - x0, y1 - y0)
        if ds <= 1e-9:
            continue
        dz = z1 - z0
        c2d += ds
        if dz > 0:
            ganho += dz
        else:
            perda -= dz
        inc_max = max(inc_max, abs(dz) / ds)
        energia += custo(ds, dz)

    zs = [p[2] for p in fino]
    metricas = MetricasRota(
        comprimento_3d=comprimento_caminho(fino, usar_3d=True),
        comprimento_2d=c2d,
        ganho_altitude=ganho,
        perda_altitude=perda,
        inclinacao_maxima=inc_max,
        inclinacao_media=(ganho + perda) / c2d if c2d > 0 else 0.0,
        energia=energia,
        altitude_min=min(zs),
        altitude_max=max(zs),
    )
    return metricas, fino
