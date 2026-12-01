import json
import math
import threading
from functools import partial
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest
from PIL import Image

import servidor.rotas as rotas
from servidor.rotas import ErroApi, planejar_trajetoria
from servidor.servir import SemCache
from terreno.terrarium import TerrariumTerrain

# Ponto de referência dos testes (Serra da Mantiqueira, o local inicial do mapa)
LON0, LAT0 = -44.64, -22.38
R = TerrariumTerrain.RAIO_TERRA


def para_lonlat(x, y):
    """Metros (leste, norte) a partir do ponto de referência -> (lon, lat)."""
    return (
        LON0 + math.degrees(x / (R * math.cos(math.radians(LAT0)))),
        LAT0 + math.degrees(y / R),
    )


def para_metros(lon, lat):
    return (
        math.radians(lon - LON0) * R * math.cos(math.radians(LAT0)),
        math.radians(lat - LAT0) * R,
    )


def rampa(x, y):
    return 500.0 + 0.10 * x


def morro(x, y):
    return 700.0 + 400.0 * math.exp(-((x - 100.0) ** 2 + (y - 50.0) ** 2) / (2 * 700.0**2))


class TerrenoFalso(TerrariumTerrain):
    """Terrarium sem rede: cada tile é gerado a partir de uma função de elevação analítica."""

    funcao = staticmethod(rampa)

    def baixar_tile(self, tile_x, tile_y, zoom):
        chave = (tile_x, tile_y, zoom)
        if chave in self.cache:
            return self.cache[chave]

        n = 2**zoom
        tam = self.tamanho_tile
        pixels = []
        for py in range(tam):
            lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (tile_y + (py + 0.5) / tam) / n))))
            for px in range(tam):
                lon = (tile_x + (px + 0.5) / tam) / n * 360.0 - 180.0
                x, y = para_metros(lon, lat)
                v = self.funcao(x, y) + 32768.0
                r, resto = divmod(v, 256.0)
                g = int(resto)
                b = int((resto - g) * 256.0)
                pixels.append((int(r), g, b))
        imagem = Image.new("RGB", (tam, tam))
        imagem.putdata(pixels)
        self.cache[chave] = imagem
        return imagem


def fabrica(funcao):
    def criar(origem_lon, origem_lat, dem, resolucao_m):
        classe = type("TerrenoFalsoLocal", (TerrenoFalso,), {"funcao": staticmethod(funcao)})
        return classe(
            origem_lon=origem_lon,
            origem_lat=origem_lat,
            zoom=rotas._zoom_adequado("aws", origem_lat, resolucao_m),
        )

    return criar


def pedido(a_xy, b_xy, **extra):
    lon_a, lat_a = para_lonlat(*a_xy)
    lon_b, lat_b = para_lonlat(*b_xy)
    dados = {
        "pontoInicial": {"latitude": lat_a, "longitude": lon_a},
        "pontoFinal": {"latitude": lat_b, "longitude": lon_b},
    }
    dados.update(extra)
    return dados


# --------------------------------------------------------------------- /api/planejar


def test_rampa_trajetoria_precisa_e_extremos_exatos():
    """Numa rampa z = 500 + 0,1·x a geodésica é a reta 3D: L = sqrt(dx² + dy² + (0,1·dx)²)."""
    a, b = (-600.0, -300.0), (900.0, 450.0)
    esperado = math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 + (0.10 * (b[0] - a[0])) ** 2)

    r = planejar_trajetoria(pedido(a, b, algoritmo="a-star"), fabrica(rampa))

    assert r["ok"] is True
    coordenadas = r["trajetoria"]["geometry"]["coordinates"]
    lon_a, lat_a = para_lonlat(*a)
    lon_b, lat_b = para_lonlat(*b)
    assert coordenadas[0][0] == pytest.approx(lon_a, abs=1e-6)
    assert coordenadas[0][1] == pytest.approx(lat_a, abs=1e-6)
    assert coordenadas[-1][0] == pytest.approx(lon_b, abs=1e-6)
    assert coordenadas[-1][1] == pytest.approx(lat_b, abs=1e-6)

    comprimento = r["metricas"]["comprimento_3d_m"]
    assert esperado * 0.995 < comprimento < esperado * 1.012    # discretização + degraus de 1 pixel do DEM
    assert r["metricas"]["distancia_reta_m"] == pytest.approx(math.hypot(1500.0, 750.0), rel=1e-3)
    assert r["metricas"]["ganho_altitude_m"] == pytest.approx(150.0, abs=3.0)
    assert r["metricas"]["inclinacao_maxima"] >= 0.09
    assert r["malha"]["conectividade"] == 32


def test_dijkstra_e_astar_dao_o_mesmo_custo_e_astar_expande_menos():
    a, b = (-1500.0, -900.0), (1700.0, 1100.0)
    fab = fabrica(morro)

    d = planejar_trajetoria(pedido(a, b, algoritmo="dijkstra"), fab)
    s = planejar_trajetoria(pedido(a, b, algoritmo="a-star"), fab)

    assert s["busca"]["custo"] == pytest.approx(d["busca"]["custo"], rel=1e-9)
    assert s["busca"]["nos_expandidos"] < d["busca"]["nos_expandidos"]
    assert d["algoritmo"] == "dijkstra"
    assert s["algoritmo"] == "a-star"
    assert d["metricas"]["comprimento_3d_m"] >= d["metricas"]["distancia_reta_m"]


def test_criterio_esforco():
    a, b = (-1500.0, -900.0), (1700.0, 1100.0)
    fab = fabrica(morro)

    curto = planejar_trajetoria(pedido(a, b, criterio="distancia"), fab)
    esforco = planejar_trajetoria(pedido(a, b, criterio="esforco"), fab)

    assert esforco["criterio"] == "esforco"
    assert esforco["metricas"]["energia"] <= curto["metricas"]["energia"] * (1 + 1e-9)


def test_sem_caminho_vira_422():
    with pytest.raises(ErroApi) as erro:
        planejar_trajetoria(pedido((-600.0, 0.0), (900.0, 0.0), declividade_maxima=0.005), fabrica(rampa))

    assert erro.value.status == 422


def test_falha_de_download_vira_502():
    def fabrica_quebrada(lon, lat, dem, res):
        terreno = fabrica(rampa)(lon, lat, dem, res)

        def falha(*args, **kwargs):
            raise RuntimeError("Não foi possível baixar ou interpretar o tile")

        terreno.baixar_tile = falha
        return terreno

    with pytest.raises(ErroApi) as erro:
        planejar_trajetoria(pedido((-600.0, 0.0), (900.0, 0.0)), fabrica_quebrada)

    assert erro.value.status == 502


def test_entradas_invalidas_viram_400():
    valido = pedido((-600.0, 0.0), (900.0, 0.0))
    fab = fabrica(rampa)

    ruins = [
        [],                                                         # não é objeto
        {"pontoFinal": valido["pontoFinal"]},                        # falta o ponto inicial
        {**valido, "pontoInicial": {"latitude": 95.0, "longitude": 0.0}},
        {**valido, "pontoInicial": {"latitude": "a", "longitude": 0.0}},
        {**valido, "pontoInicial": {"latitude": True, "longitude": 0.0}},
        {**valido, "algoritmo": "bfs"},
        {**valido, "criterio": "barato"},
        {**valido, "conectividade": 12},
        {**valido, "veiculo": "foguete"},
        {**valido, "dem": "lua"},
        {**valido, "declividade_maxima": -1},
        {**valido, "resolucao_m": 0.1},
        {**valido, "pontoFinal": valido["pontoInicial"]},            # pontos coincidentes
    ]

    for dados in ruins:
        with pytest.raises(ErroApi) as erro:
            planejar_trajetoria(dados, fab)
        assert erro.value.status == 400


def test_resolucao_respeita_o_limite_de_nos():
    # trajeto curto: malha fina; trajeto longo: a resolução cresce para caber em LIMITE_NOS
    assert rotas._escolher_resolucao(1000.0, 1000.0, 500.0, None) == pytest.approx(25.0)
    assert rotas._escolher_resolucao(1000.0, 1000.0, 100.0, None) == pytest.approx(10.0)

    res = rotas._escolher_resolucao(80_000.0, 60_000.0, 50_000.0, None)
    assert (80_000.0 / res + 1) * (60_000.0 / res + 1) <= rotas.LIMITE_NOS
    assert res > rotas.RESOLUCAO_PADRAO_MAX

    res = rotas._escolher_resolucao(800.0, 800.0, 400.0, 3.0)       # resolução pedida, ainda dentro do limite
    assert res == pytest.approx(3.0)

    res = rotas._escolher_resolucao(2000.0, 2000.0, 1000.0, 3.0)    # pedida fina demais: ~446 mil nós, então aumenta
    assert res > 3.0
    assert (2000.0 / res + 1) * (2000.0 / res + 1) <= rotas.LIMITE_NOS


def test_zoom_acompanha_a_resolucao():
    fino = rotas._zoom_adequado("aws", -22.4, 10.0)
    grosso = rotas._zoom_adequado("aws", -22.4, 80.0)

    assert fino > grosso
    assert fino <= TerrariumTerrain.FONTES["aws"]["maxzoom"]
    assert rotas._zoom_adequado("mapterhorn", -22.4, 1.0) == TerrariumTerrain.FONTES["mapterhorn"]["maxzoom"]


def test_terrarium_coordenadas_geograficas_inverso_das_metricas():
    terreno = TerrariumTerrain(origem_lon=LON0, origem_lat=LAT0)

    for x, y in [(0.0, 0.0), (1234.5, -987.6), (-5000.0, 7000.0)]:
        lon, lat = terreno.coordenadas_geograficas(x, y)
        x2, y2 = terreno.coordenadas_metricas(lon, lat)
        assert x2 == pytest.approx(x, abs=1e-6)
        assert y2 == pytest.approx(y, abs=1e-6)


# --------------------------------------------------------------------- servidor HTTP


def _servidor():
    servidor = ThreadingHTTPServer(("127.0.0.1", 0), partial(SemCache, directory="web"))
    threading.Thread(target=servidor.serve_forever, daemon=True).start()
    return servidor


def _post(porta, caminho, corpo, bruto=False):
    dados = corpo if bruto else json.dumps(corpo).encode("utf-8")
    req = Request(f"http://127.0.0.1:{porta}{caminho}", data=dados, headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=60) as resposta:
            return resposta.status, json.loads(resposta.read())
    except HTTPError as erro:
        return erro.code, json.loads(erro.read())


def test_servidor_http_planejar(monkeypatch):
    monkeypatch.setattr(rotas, "criar_terreno_real", fabrica(morro))
    servidor = _servidor()
    porta = servidor.server_address[1]

    try:
        status, corpo = _post(porta, "/api/planejar", pedido((-1500.0, -900.0), (1700.0, 1100.0), algoritmo="a-star"))
        assert status == 200
        assert corpo["ok"] is True
        assert corpo["trajetoria"]["geometry"]["type"] == "LineString"
        assert len(corpo["trajetoria"]["geometry"]["coordinates"]) >= 2

        status, corpo = _post(porta, "/api/planejar", pedido((0.0, 0.0), (0.0, 0.0)))
        assert status == 400
        assert corpo["ok"] is False and "erro" in corpo

        status, corpo = _post(porta, "/api/planejar", b"isto nao e json", bruto=True)
        assert status == 400

        status, corpo = _post(porta, "/api/inexistente", {})
        assert status == 404

        with pytest.raises(HTTPError) as erro:
            urlopen(f"http://127.0.0.1:{porta}/api/planejar", timeout=10)
        assert erro.value.code == 405

        with urlopen(f"http://127.0.0.1:{porta}/index.html", timeout=10) as resposta:   # estático segue funcionando
            assert resposta.status == 200
    finally:
        servidor.shutdown()
        servidor.server_close()
