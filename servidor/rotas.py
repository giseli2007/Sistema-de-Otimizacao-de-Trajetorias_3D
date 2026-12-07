"""Rotas da API.

/api/planejar, /api/terreno e /api/vias: ligam o web/ ao núcleo Python.

Implementado: POST /api/planejar. (/api/terreno e /api/vias seguem como esqueleto.)

POST /api/planejar
    Corpo JSON:
        pontoInicial: {latitude, longitude}        (obrigatório)
        pontoFinal:   {latitude, longitude}        (obrigatório)
        algoritmo:    "dijkstra" | "a-star"        (padrão "a-star")
        criterio:     "distancia" | "esforco"      (padrão "distancia")
        dem:          "aws" | "mapterhorn" | "mapterhorn-alta"   (padrão "aws"; mesma fonte do mapa)
        conectividade: 8 | 16 | 32                 (padrão 32; mais direções = caminho mais exato)
        resolucao_m:  número opcional (m) para a malha
        veiculo:      nome do perfil em model.vehicle (padrão "padrao")
        declividade_maxima: razão m/m opcional (ex.: 0.3 = 30 %); sem ela, não há limite

    Resposta: ver `planejar_trajetoria`.

Status: /api/planejar implementado; demais rotas esqueleto.
"""

from __future__ import annotations

import math

from model.vehicle import PERFIS_VEICULOS
from planner.planejador import SemCaminhoError, normalizar_algoritmo, planejar
from terreno.terrarium import TerrariumTerrain

# Malha: no máximo ~120 mil nós (mantém a busca em Python na casa de poucos segundos).
LIMITE_NOS = 120_000
RESOLUCAO_PADRAO_MAX = 30.0     # m: o relevo público (SRTM/Copernicus) tem ~30 m; abaixo disso só interpola
RESOLUCAO_PADRAO_MIN = 10.0     # m: para trajetos curtos
CELULAS_NO_TRAJETO = 20         # trajetos curtos: pelo menos ~20 células entre origem e destino
MARGEM_FRACAO = 0.35            # folga da caixa de busca, como fração da distância origem-destino
MARGEM_MINIMA = 300.0           # m
LIMITE_CACHE_TILES = 96

# DEM do mapa -> fonte do TerrariumTerrain (a "alta resolução" só existe onde há cobertura; usa a global)
_FONTES_DEM = {"aws": "aws", "mapterhorn": "mapterhorn", "mapterhorn-alta": "mapterhorn"}
_CACHES_TILES: dict[str, dict] = {"aws": {}, "mapterhorn": {}}   # compartilhado entre requisições


class ErroApi(Exception):
    """Erro com código HTTP, para o servidor responder em JSON."""

    def __init__(self, status: int, mensagem: str) -> None:
        super().__init__(mensagem)
        self.status = status
        self.mensagem = mensagem


# --------------------------------------------------------------------------- entrada

def _numero(valor, nome: str, minimo: float | None = None, maximo: float | None = None) -> float:
    if isinstance(valor, bool) or not isinstance(valor, (int, float)) or not math.isfinite(valor):
        raise ValueError(f"'{nome}' deve ser um número.")
    if minimo is not None and valor < minimo or maximo is not None and valor > maximo:
        raise ValueError(f"'{nome}' fora do intervalo permitido.")
    return float(valor)


def _ponto(dados: dict, chave: str) -> tuple[float, float]:
    p = dados.get(chave)
    if not isinstance(p, dict):
        raise ValueError(f"Informe '{chave}' com latitude e longitude.")
    lon = _numero(p.get("longitude"), f"{chave}.longitude", -180.0, 180.0)
    lat = _numero(p.get("latitude"), f"{chave}.latitude", -85.0, 85.0)
    return lon, lat


# ------------------------------------------------------------------------ terreno

def _zoom_adequado(fonte: str, lat: float, resolucao_m: float) -> int:
    """Menor zoom cujo pixel do tile é <= 75 % da resolução da malha (evita amostragem grosseira)."""
    cfg = TerrariumTerrain.FONTES[fonte]
    circunferencia = 2.0 * math.pi * TerrariumTerrain.RAIO_TERRA
    for z in range(6, cfg["maxzoom"] + 1):
        pixel = circunferencia * math.cos(math.radians(lat)) / (cfg["tile_size"] * 2 ** z)
        if pixel <= 0.75 * resolucao_m:
            return z
    return cfg["maxzoom"]


def criar_terreno_real(origem_lon: float, origem_lat: float, dem: str, resolucao_m: float) -> TerrariumTerrain:
    """Terreno que baixa os tiles de elevação (Terrarium), com cache compartilhado entre requisições."""
    fonte = _FONTES_DEM.get(dem)
    if fonte is None:
        raise ValueError(f"DEM desconhecido: '{dem}'.")
    terreno = TerrariumTerrain(
        origem_lon=origem_lon,
        origem_lat=origem_lat,
        fonte=fonte,
        zoom=_zoom_adequado(fonte, origem_lat, resolucao_m),
    )
    cache = _CACHES_TILES[fonte]
    if len(cache) > LIMITE_CACHE_TILES:
        cache.clear()
    terreno.cache = cache
    return terreno


def _escolher_resolucao(largura: float, altura: float, distancia: float, pedida: float | None) -> float:
    """Resolução da malha: a pedida (ou a padrão pela distância), aumentada se passar do limite de nós."""
    if pedida is None:
        pedida = min(RESOLUCAO_PADRAO_MAX, max(RESOLUCAO_PADRAO_MIN, distancia / CELULAS_NO_TRAJETO))
    res = pedida
    while (largura / res + 1.0) * (altura / res + 1.0) > LIMITE_NOS:
        res *= 1.05
    return res


# ---------------------------------------------------------------------- /api/planejar

def planejar_trajetoria(dados: dict, fabrica_terreno=None) -> dict:
    """Executa /api/planejar. `fabrica_terreno(origem_lon, origem_lat, dem, resolucao_m)` é injetável (testes);
    por padrão usa criar_terreno_real (que baixa os tiles de elevação)."""
    try:
        return _planejar_trajetoria(dados, fabrica_terreno or criar_terreno_real)
    except SemCaminhoError as erro:
        raise ErroApi(422, str(erro)) from erro
    except ValueError as erro:
        raise ErroApi(400, str(erro)) from erro
    except RuntimeError as erro:     # falha ao baixar o relevo
        raise ErroApi(502, f"{erro}") from erro


def _planejar_trajetoria(dados: dict, fabrica_terreno) -> dict:
    if not isinstance(dados, dict):
        raise ValueError("O corpo da requisição deve ser um objeto JSON.")

    lon_a, lat_a = _ponto(dados, "pontoInicial")
    lon_b, lat_b = _ponto(dados, "pontoFinal")
    algoritmo = normalizar_algoritmo(dados.get("algoritmo", "a-star"))
    criterio = dados.get("criterio", "distancia")
    dem = dados.get("dem", "aws")
    if dem not in _FONTES_DEM:
        raise ValueError(f"DEM desconhecido: '{dem}'.")
    if criterio not in ("distancia", "esforco"):
        raise ValueError("'criterio' deve ser 'distancia' ou 'esforco'.")
    conectividade = dados.get("conectividade", 32)
    if conectividade not in (8, 16, 32) or isinstance(conectividade, bool):
        raise ValueError("'conectividade' deve ser 8, 16 ou 32.")
    nome_veiculo = dados.get("veiculo", "padrao")
    if nome_veiculo not in PERFIS_VEICULOS:
        raise ValueError(f"Veículo desconhecido: '{nome_veiculo}'.")
    declividade_maxima = dados.get("declividade_maxima")
    if declividade_maxima is not None:
        declividade_maxima = _numero(declividade_maxima, "declividade_maxima", 1e-6, 10.0)
    resolucao_pedida = dados.get("resolucao_m")
    if resolucao_pedida is not None:
        resolucao_pedida = _numero(resolucao_pedida, "resolucao_m", 2.0, 1000.0)

    # Referencial métrico local centrado no meio dos dois pontos (distorção desprezível: ~0,03 %
    # numa caixa de 10 km a 22° de latitude).
    lon0, lat0 = (lon_a + lon_b) / 2.0, (lat_a + lat_b) / 2.0
    ref = fabrica_terreno(lon0, lat0, dem, 30.0)          # só para converter coordenadas
    xa, ya = ref.coordenadas_metricas(lon_a, lat_a)
    xb, yb = ref.coordenadas_metricas(lon_b, lat_b)
    distancia = math.hypot(xb - xa, yb - ya)
    if distancia < 1.0:
        raise ValueError("Os pontos estão a menos de 1 m de distância. Escolha pontos mais afastados.")

    margem = max(MARGEM_FRACAO * distancia, MARGEM_MINIMA)
    x_min, x_max = min(xa, xb) - margem, max(xa, xb) + margem
    y_min, y_max = min(ya, yb) - margem, max(ya, yb) + margem
    resolucao = _escolher_resolucao(x_max - x_min, y_max - y_min, distancia, resolucao_pedida)

    terreno = fabrica_terreno(lon0, lat0, dem, resolucao)
    lon_min, lat_min = terreno.coordenadas_geograficas(x_min, y_min)
    lon_max, lat_max = terreno.coordenadas_geograficas(x_max, y_max)
    grade = terreno.obter_grade((lon_min, lat_min, lon_max, lat_max), resolucao)

    plano = planejar(
        grade,
        (xa, ya),
        (xb, yb),
        algoritmo=algoritmo,
        criterio=criterio,
        conectividade=conectividade,
        veiculo=PERFIS_VEICULOS[nome_veiculo],
        declividade_maxima=declividade_maxima,
    )

    coordenadas = []
    for x, y, z in plano.pontos:
        lon, lat = terreno.coordenadas_geograficas(x, y)
        coordenadas.append([round(lon, 7), round(lat, 7), round(z, 2)])

    m = plano.metricas
    return {
        "ok": True,
        "algoritmo": plano.algoritmo,
        "criterio": plano.criterio,
        "trajetoria": {
            "type": "Feature",
            "properties": {"algoritmo": plano.algoritmo, "criterio": plano.criterio},
            "geometry": {"type": "LineString", "coordinates": coordenadas},
        },
        "metricas": {
            "comprimento_3d_m": m.comprimento_3d,
            "comprimento_2d_m": m.comprimento_2d,
            "distancia_reta_m": distancia,
            "ganho_altitude_m": m.ganho_altitude,
            "perda_altitude_m": m.perda_altitude,
            "inclinacao_maxima": m.inclinacao_maxima,
            "inclinacao_maxima_graus": m.inclinacao_maxima_graus,
            "inclinacao_media": m.inclinacao_media,
            "energia": m.energia,
            "altitude_min_m": m.altitude_min,
            "altitude_max_m": m.altitude_max,
        },
        "busca": {
            "custo": plano.busca.custo,
            "nos_expandidos": plano.busca.nos_expandidos,
            "nos_gerados": plano.busca.nos_gerados,
            "tempo_s": plano.busca.tempo_s,
        },
        "malha": {
            "linhas": plano.linhas,
            "colunas": plano.colunas,
            "resolucao_m": resolucao,
            "conectividade": plano.conectividade,
            "zoom_relevo": getattr(terreno, "zoom", None),
            "dem": dem,
        },
    }
