"""Grafo de navegação.

Constrói o grafo a partir do terreno (e das vias, quando houver).

Modelo matemático
-----------------
O relevo é a superfície z = f(x, y) obtida por interpolação bilinear da malha de
elevação (calclib.interp). O melhor caminho entre dois pontos sobre essa superfície
é uma geodésica: minimiza o comprimento de arco

    L = ∫ sqrt(dx² + dy² + dz²) = ∫ sqrt(1 + (dz/ds)²) ds

Para aproximar essa geodésica com Dijkstra/A*, cada célula da malha é um nó e cada
aresta é um segmento reto em (x, y) entre dois nós. O custo da aresta é a integral de
linha sobre a superfície bilinear: o segmento é quebrado em cada ponto onde cruza uma
linha da malha (ali a altitude é exatamente a interpolação linear dos dois nós da linha)
e soma-se o custo de cada pedaço — comprimento 3D no critério "distancia", ou o custo
de esforço do veículo (model.cost) no critério "esforco". Para arestas curtas
(horizontal, vertical, diagonal) isso coincide com a corda entre os dois nós.

Precisão da discretização
-------------------------
Com vizinhança de 8 direções o caminho pode ficar até 8,2 % maior que a linha reta
(1/cos 22,5° - 1). Por isso o grafo aceita vizinhanças maiores, com todos os
deslocamentos (di, dj) de módulo <= raio e mdc(|di|, |dj|) = 1 (deslocamentos
múltiplos passariam "por cima" de um nó da malha e ignorariam a altitude dele):

    conectividade   raio   erro angular máx. (pior caso)
         8           1        8,2 %
        16           2        2,7 %
        32           3        0,5 %

Origem e destino entram no grafo como nós extras posicionados exatamente nas
coordenadas pedidas (não são "arredondados" para o nó mais próximo), ligados aos nós
vizinhos da célula onde caem.

Status: implementado.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from math import gcd, sqrt

from calclib.grid import Grid2D
from calclib.interp import bilinear
from model.cost import PesosOtimizacao, criar_funcao_custo, custo_unitario_minimo
from model.vehicle import PERFIS_VEICULOS, Vehicle

CRITERIOS = ("distancia", "esforco")
_RAIO_POR_CONECTIVIDADE = {8: 1, 16: 2, 32: 3}


@dataclass(frozen=True)
class ResultadoBusca:
    """Saída comum de Dijkstra e A*.

    Attributes:
        algoritmo: 'dijkstra' ou 'a-star'.
        caminho: ids dos nós da origem ao destino, ou None se o destino é inalcançável.
        custo: custo total do caminho no critério escolhido (inf se não há caminho).
        nos_expandidos: nós retirados da fila e processados (medida de esforço da busca).
        nos_gerados: nós inseridos na fila (inclui entradas que depois ficaram obsoletas).
        tempo_s: tempo de relógio da busca, em segundos.
    """

    algoritmo: str
    caminho: list[int] | None
    custo: float
    nos_expandidos: int
    nos_gerados: int
    tempo_s: float


def reconstruir_caminho(pai: list[int], destino: int) -> list[int]:
    """Segue os ponteiros 'pai' do destino até a origem e devolve origem -> destino."""
    caminho = [destino]
    while pai[caminho[-1]] != -1:
        caminho.append(pai[caminho[-1]])
    caminho.reverse()
    return caminho


def deslocamentos(conectividade: int) -> list[tuple[int, int]]:
    """Deslocamentos (di, dj) da vizinhança: |di|,|dj| <= raio e mdc(|di|,|dj|) = 1."""
    if conectividade not in _RAIO_POR_CONECTIVIDADE:
        raise ValueError(f"Conectividade inválida: {conectividade}. Use 8, 16 ou 32.")
    raio = _RAIO_POR_CONECTIVIDADE[conectividade]
    return [
        (di, dj)
        for di in range(-raio, raio + 1)
        for dj in range(-raio, raio + 1)
        if (di, dj) != (0, 0) and gcd(abs(di), abs(dj)) == 1
    ]


class GrafoGrade:
    """Grafo (implícito) sobre uma Grid2D. Os nós 0..n_grade-1 são as células (id = i*colunas + j).

    Nós com id >= n_grade são pontos livres (origem/destino exatos), criados por
    `adicionar_origem` e `adicionar_destino`.
    """

    def __init__(
        self,
        grid: Grid2D,
        conectividade: int = 32,
        criterio: str = "distancia",
        veiculo: Vehicle | None = None,
        pesos: PesosOtimizacao | None = None,
        declividade_maxima: float | None = None,
    ) -> None:
        if criterio not in CRITERIOS:
            raise ValueError(f"Critério inválido: '{criterio}'. Use 'distancia' ou 'esforco'.")
        if declividade_maxima is not None and declividade_maxima <= 0:
            raise ValueError("A declividade máxima deve ser maior que zero.")
        if conectividade not in _RAIO_POR_CONECTIVIDADE:
            raise ValueError(f"Conectividade inválida: {conectividade}. Use 8, 16 ou 32.")

        self.grid = grid
        self.conectividade = conectividade
        self.criterio = criterio
        self.declividade_maxima = declividade_maxima
        self.veiculo = veiculo or PERFIS_VEICULOS["padrao"]
        self.pesos = pesos or PesosOtimizacao()

        self.linhas = grid.linhas
        self.colunas = grid.colunas
        self.n_grade = grid.linhas * grid.colunas
        self.raio = _RAIO_POR_CONECTIVIDADE[conectividade]

        # Altitudes em lista plana: z[k] com k = i*colunas + j (acesso mais rápido que z[i][j]).
        self.z: list[float] = [v for linha in grid.dados for v in linha]

        # (di, dj, dk, cortes, comp_final): dk = deslocamento no id plano; `cortes` lista os pontos onde
        # a aresta cruza linhas da malha; comp_final = comprimento (x-y, m) do último pedaço.
        self._deslocamentos = [
            (di, dj, di * self.colunas + dj, *self._cortes_da_aresta(di, dj))
            for di, dj in deslocamentos(conectividade)
        ]

        # Custo de uma aresta, como função de (distância planimétrica, dz).
        if criterio == "distancia":
            self._custo = lambda d_plano, dz: sqrt(d_plano * d_plano + dz * dz)
            self._fator_heuristica = 1.0
        else:
            self._custo = criar_funcao_custo(self.veiculo, self.pesos)
            self._fator_heuristica = custo_unitario_minimo(self.veiculo, self.pesos)

        self._posicao_extra: dict[int, tuple[float, float, float]] = {}
        self._origens: list[int] = []
        self._destinos: list[int] = []
        self._saida_extra: dict[int, list[tuple[int, float]]] = {}    # arestas que SAEM de um nó livre
        self._entrada_extra: dict[int, list[tuple[int, float]]] = {}  # arestas de nós da malha PARA um nó livre


    def _cortes_da_aresta(self, di: int, dj: int):
        """Pré-calcula como quebrar a aresta (di, dj) nos cruzamentos com as linhas da malha.

        Sai: (cortes, comp_final). Cada corte é (comp, a, b, w): `comp` é o comprimento (x-y, m)
        do pedaço que termina nesse ponto; a altitude do ponto é w·z[k+a] + (1-w)·z[k+b], pois ele
        está sobre uma linha da malha, entre os nós de offsets `a` e `b` (ids planos relativos a k).
        Como (di, dj) são coprimos, nenhum corte cai exatamente sobre um nó.
        """
        colunas, dy, dx = self.colunas, self.grid.dy, self.grid.dx
        d_plano = math.hypot(di * dy, dj * dx)
        pontos = []   # (t, a, b, w), com t em (0, 1)
        passo_i = 1 if di > 0 else -1
        for m in range(passo_i, di, passo_i):          # cruza as linhas i = m
            vf = (m * dj) // di
            s = (m * dj - vf * di) / di                # parte fracionária de m·dj/di, em (0, 1)
            pontos.append((m / di, m * colunas + vf, m * colunas + vf + 1, 1.0 - s))
        passo_j = 1 if dj > 0 else -1
        for n in range(passo_j, dj, passo_j):          # cruza as colunas j = n
            uf = (n * di) // dj
            s = (n * di - uf * dj) / dj
            pontos.append((n / dj, uf * colunas + n, (uf + 1) * colunas + n, 1.0 - s))
        pontos.sort()

        cortes, t_ant = [], 0.0
        for t, a, b, w in pontos:
            cortes.append(((t - t_ant) * d_plano, a, b, w))
            t_ant = t
        return tuple(cortes), (1.0 - t_ant) * d_plano

    # ------------------------------------------------------------------ nós

    @property
    def n_nos(self) -> int:
        """Total de nós (malha + pontos livres)."""
        return self.n_grade + len(self._posicao_extra)

    def posicao(self, k: int) -> tuple[float, float, float]:
        """Coordenadas (x, y, z) do nó k, em metros."""
        if k >= self.n_grade:
            return self._posicao_extra[k]
        i, j = divmod(k, self.colunas)
        x, y = self.grid.indice_para_coord(i, j)
        return (x, y, self.z[k])

    def dentro_da_malha(self, x: float, y: float) -> bool:
        fi, fj = self.grid.coord_para_indice_continuo(x, y)
        return 0.0 <= fi <= self.linhas - 1 and 0.0 <= fj <= self.colunas - 1

    def custo_superficie(
        self, p1: tuple[float, float, float], p2: tuple[float, float, float]
    ) -> float | None:
        """Custo (no critério do grafo) do segmento reto em (x, y) de p1 a p2 sobre a superfície bilinear.

        O segmento é quebrado em cada cruzamento com uma linha da malha e a altitude de cada ponto
        vem de calclib.interp.bilinear. Devolve None se algum pedaço excede a declividade máxima.
        Versão geral (qualquer p1, p2), usada para ligar origem/destino; as arestas entre nós
        usam uma versão pré-calculada em `vizinhos`, equivalente a esta.
        """
        grid = self.grid
        fi1, fj1 = grid.coord_para_indice_continuo(p1[0], p1[1])
        fi2, fj2 = grid.coord_para_indice_continuo(p2[0], p2[1])
        d_plano = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
        if d_plano < 1e-9:
            return abs(p2[2] - p1[2])

        ts = {0.0, 1.0}
        for f1, f2 in ((fi1, fi2), (fj1, fj2)):
            if f1 == f2:
                continue
            lo, hi = (f1, f2) if f1 < f2 else (f2, f1)
            for c in range(math.floor(lo) + 1, math.ceil(hi)):
                t = (c - f1) / (f2 - f1)
                if 0.0 < t < 1.0:
                    ts.add(t)
        ts = sorted(ts)

        total = 0.0
        x_ant, y_ant, z_ant = p1
        for t in ts[1:]:
            if t == 1.0:
                x, y, z = p2
            else:
                x = p1[0] + t * (p2[0] - p1[0])
                y = p1[1] + t * (p2[1] - p1[1])
                z = bilinear(grid, min(max(x, grid.origem_x), grid.origem_x + (self.colunas - 1) * grid.dx),
                             min(max(y, grid.origem_y), grid.origem_y + (self.linhas - 1) * grid.dy))
            comp = math.hypot(x - x_ant, y - y_ant)
            dz = z - z_ant
            if comp > 1e-9:
                if self.declividade_maxima is not None and abs(dz) > self.declividade_maxima * comp:
                    return None
                total += self._custo(comp, dz)
            else:
                total += abs(dz)
            x_ant, y_ant, z_ant = x, y, z
        return total

    # ------------------------------------------------- pontos livres (origem/destino)

    def _nos_da_janela(self, x: float, y: float) -> list[int]:
        """Nós da malha ao redor de (x, y): janela de 2·raio × 2·raio nós centrada na célula."""
        fi, fj = self.grid.coord_para_indice_continuo(x, y)
        i0 = min(int(math.floor(fi)), self.linhas - 2)
        j0 = min(int(math.floor(fj)), self.colunas - 2)
        nos = []
        for i in range(i0 - self.raio + 1, i0 + self.raio + 1):
            for j in range(j0 - self.raio + 1, j0 + self.raio + 1):
                if 0 <= i < self.linhas and 0 <= j < self.colunas:
                    nos.append(i * self.colunas + j)
        return nos

    def _novo_ponto(self, x: float, y: float) -> int:
        if not self.dentro_da_malha(x, y):
            raise ValueError(f"O ponto ({x:.1f}, {y:.1f}) está fora da malha de elevação.")
        k = self.n_nos
        self._posicao_extra[k] = (x, y, bilinear(self.grid, x, y))
        return k

    def _ligar_direto(self, origem: int, destino: int) -> None:
        """Aresta reta origem -> destino quando os dois pontos estão a poucas células de distância
        (por exemplo, dentro da mesma célula): evita um desvio artificial pelos nós da malha."""
        p1, p2 = self._posicao_extra[origem], self._posicao_extra[destino]
        limite = self.raio * max(self.grid.dx, self.grid.dy)
        if math.hypot(p2[0] - p1[0], p2[1] - p1[1]) <= limite:
            c = self.custo_superficie(p1, p2)
            if c is not None:
                self._saida_extra[origem].append((destino, c))

    def adicionar_origem(self, x: float, y: float) -> int:
        """Cria o nó de origem em (x, y), com arestas de saída para os nós vizinhos da malha."""
        k = self._novo_ponto(x, y)
        p = self._posicao_extra[k]
        arestas = []
        for v in self._nos_da_janela(x, y):
            c = self.custo_superficie(p, self.posicao(v))
            if c is not None:
                arestas.append((v, c))
        self._saida_extra[k] = arestas
        self._origens.append(k)
        for d in self._destinos:
            self._ligar_direto(k, d)
        return k

    def adicionar_destino(self, x: float, y: float) -> int:
        """Cria o nó de destino em (x, y), com arestas de chegada vindas dos nós vizinhos da malha."""
        k = self._novo_ponto(x, y)
        p = self._posicao_extra[k]
        for v in self._nos_da_janela(x, y):
            c = self.custo_superficie(self.posicao(v), p)
            if c is not None:
                self._entrada_extra.setdefault(v, []).append((k, c))
        self._destinos.append(k)
        for o in self._origens:
            self._ligar_direto(o, k)
        return k

    # ---------------------------------------------------------------- arestas

    def vizinhos(self, k: int) -> list[tuple[int, float]]:
        """Lista de (nó vizinho, custo da aresta) que saem de k."""
        if k >= self.n_grade:
            return self._saida_extra.get(k, [])

        colunas, linhas = self.colunas, self.linhas
        i, j = divmod(k, colunas)
        z = self.z
        zk = z[k]
        custo = self._custo
        limite_inc = self.declividade_maxima

        resultado: list[tuple[int, float]] = []
        for di, dj, dk, cortes, comp_final in self._deslocamentos:
            ni = i + di
            if ni < 0 or ni >= linhas:
                continue
            nj = j + dj
            if nj < 0 or nj >= colunas:
                continue
            k2 = k + dk

            total = 0.0
            z_ant = zk
            valida = True
            for comp, a, b, w in cortes:
                z_c = w * z[k + a] + (1.0 - w) * z[k + b]
                dz = z_c - z_ant
                if limite_inc is not None and abs(dz) > limite_inc * comp:
                    valida = False
                    break
                total += custo(comp, dz)
                z_ant = z_c
            if not valida:
                continue
            dz = z[k2] - z_ant
            if limite_inc is not None and abs(dz) > limite_inc * comp_final:
                continue
            resultado.append((k2, total + custo(comp_final, dz)))

        extra = self._entrada_extra.get(k)
        if extra:
            resultado.extend(extra)
        return resultado

    # -------------------------------------------------------------- heurística

    def heuristica_para(self, objetivo: int):
        """Devolve h(k): limite inferior do custo restante de k até o objetivo.

        h(k) = fator · |P_k - P_objetivo| (distância reta 3D). É ADMISSÍVEL e CONSISTENTE:
        todo caminho é uma poligonal, e pela desigualdade triangular a poligonal é pelo
        menos tão longa quanto o segmento reto entre as extremidades; e cada aresta custa
        pelo menos `fator` vezes o seu comprimento 3D (fator = 1 no critério 'distancia';
        no 'esforco', o menor fator de rampa possível, ver model.cost.custo_unitario_minimo).
        Logo o A* devolve o mesmo caminho ótimo do Dijkstra, expandindo menos nós.
        """
        gx, gy, gz = self.posicao(objetivo)
        fator = self._fator_heuristica
        x0, y0 = self.grid.origem_x, self.grid.origem_y
        dx, dy = self.grid.dx, self.grid.dy
        colunas, n_grade, z = self.colunas, self.n_grade, self.z
        extra = self._posicao_extra

        def h(k: int) -> float:
            if k < n_grade:
                i, j = divmod(k, colunas)
                x, y, zz = x0 + j * dx, y0 + i * dy, z[k]
            else:
                x, y, zz = extra[k]
            return fator * sqrt((x - gx) ** 2 + (y - gy) ** 2 + (zz - gz) ** 2)

        return h
