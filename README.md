<div align="center">

<img src="web/img/logo-sistema3dRelevo.png" alt="Logo do Sistema de Otimização de Trajetórias 3D" width="140">

# Sistema de Otimização de Trajetórias 3D

**Planejamento de trajetórias considerando as características topográficas do terreno**

Universidade Federal de Rondônia (UNIR) · Projeto de Cálculo III

![Python](https://img.shields.io/badge/Python-%3E%3D3.10-3776AB?style=for-the-badge&logo=python&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-ES%20Modules-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![MapLibre](https://img.shields.io/badge/MapLibre%20GL%20JS-5.16.0-396CB2?style=for-the-badge)
![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-green?style=for-the-badge)
![Status](https://img.shields.io/badge/status-em%20desenvolvimento-orange?style=for-the-badge)

</div>

---

##  Sobre o projeto

Em uma caminhada ou deslocamento terrestre, o caminho mais curto no mapa nem sempre é o mais adequado: ele pode atravessar uma encosta íngreme ou acumular grandes variações de altitude, e esses fatores passam despercebidos quando só a distância é considerada. A pergunta que orienta o projeto é: **como comparar trajetórias entre uma origem e um destino levando em conta a distância percorrida e as condições topográficas do caminho?**
 
O **diferencial** é usar a topografia como critério de decisão: o relevo não só aparece no mapa, ele entra no **cálculo do custo** dos caminhos. Ele é modelado como uma superfície $z = f(x, y)$, obtida de modelos digitais de elevação (DEM) públicos, e sobre ela **Dijkstra** e **A\*** encontram a trajetória de menor custo segundo dois critérios:
 
- **Menor distância:** comprimento mínimo sobre o relevo (aproximação de uma geodésica);
- **Menor esforço:** custo energético que penaliza subidas.
 
**Objetivo geral:** desenvolver um sistema de apoio ao planejamento de percursos que use dados geográficos e topográficos para avaliar caminhos entre dois pontos, mostrando em mapa 2D/3D a trajetória e as métricas que explicam suas características (distância, ganho e perda de altitude, inclinação).
 
O sistema é formado por uma **interface web** (MapLibre GL JS) e um **núcleo em Python** (cálculo numérico, custo, grafo e busca), ligados por uma API HTTP local.
 
---

##  Fundamentação teórica

**Gradiente e declividade.** O gradiente $\nabla f = (\partial f/\partial x,\ \partial f/\partial y)$ indica a direção de maior crescimento da altitude; a derivada direcional $D_{\mathbf{u}} f = \nabla f \cdot \mathbf{u}$ dá a variação ao longo de uma direção. Na malha, as derivadas são estimadas por diferenças finitas, e a declividade de um trecho é $i = \Delta z / d_{xy}$.

**Comprimento sobre a superfície.** O caminho mais curto minimiza o comprimento de arco:

$$L = \int \sqrt{1 + \left(\tfrac{dz}{ds}\right)^2}\, ds$$

**Custo de esforço.** Para um segmento de comprimento planimétrico $d$ e desnível $\Delta z$, com $i = \Delta z/d$:

$$C = \sqrt{d^2 + \Delta z^2}\cdot c_{base}\cdot f(i), \qquad
f(i)=\begin{cases}1 + k_{subida}\,i, & i \ge 0\\ 1-\min(0{,}5,\ k_{descida}\,|i|), & i<0\end{cases}$$

Subir custa mais; descer alivia, com piso de 50 %, o que mantém os custos positivos e preserva a otimalidade da busca.

**Busca em grafo.** Cada célula da malha é um nó; o custo de cada aresta é a integral de linha sobre a superfície bilinear. O **A\*** usa como heurística a distância reta 3D (admissível e consistente), então devolve o mesmo custo ótimo do Dijkstra expandindo menos nós.

**Precisão.** Mais direções por nó reduzem o erro de discretização:

| Conectividade | 8 | 16 | **32** (padrão) |
|:---:|:---:|:---:|:---:|
| Erro angular máximo | 8,2 % | 2,7 % | **0,5 %** |

Origem e destino entram no grafo nas coordenadas exatas, sem arredondar para a malha. O limite real de precisão é a resolução do DEM público (~30 m).

---

##  Arquitetura

<div align="center">
 
![Diagrama da arquitetura do sistema](docs/arquitetura.drawio.png)
 
<sub>Arquitetura do sistema: interface web, servidor local e núcleo Python.</sub>
 
</div>

Para cada requisição, o servidor define um referencial métrico local, delimita a caixa de busca (margem de 35 % da distância, mínimo de 300 m), escolhe a resolução da malha (10 a 30 m, até ~120 mil nós), baixa os tiles, executa a busca e calcula as métricas por integração numérica sobre a trajetória refinada.

---

##  Tecnologias

| Camada | Tecnologia | Uso |
|---|---|---|
| Núcleo | Python ≥ 3.10 | Cálculo numérico, custo, grafo, Dijkstra, A\*, métricas |
| Núcleo | Pillow | Decodificação dos tiles de elevação (Terrarium) |
| Servidor | `http.server` (biblioteca padrão) | Serve o `web/` e a API, sem cache |
| Interface | HTML, CSS e JavaScript (módulos ES) | Sem etapa de build |
| Interface | MapLibre GL JS 5.16.0 (em `web/lib/`) | Mapa 2D/3D, relevo sombreado |
| Dados | AWS Terrain Tiles e Mapterhorn | DEM global de ~30 m |
| Mapas base | OpenTopoMap, Esri, OpenStreetMap | Topográfico, satélite, ruas |
| Testes | pytest | Testes unitários e da API |

---

##  Estrutura

```text
├── calclib/     # derivadas, interpolação, integração, vetores, grade, heap
├── terreno/     # relevo: tiles Terrarium, grade em memória, terrenos sintéticos
├── model/       # perfis de veículo, função de custo, restrições
├── planner/     # grafo da malha, Dijkstra, A*, métricas, planejador
├── servidor/    # servidor local e rota da API
├── vias/, viz/  # (esqueleto) vias do OpenStreetMap e linha de comando
├── web/         # interface: index.html, css/, js/, lib/
└── tests/       # testes automatizados
```

---

##  Pré-requisitos e instalação

**Pré-requisitos:** Python 3.10+, navegador moderno com WebGL e conexão com a internet (para os tiles de relevo e mapas base). Funciona em Windows, Linux e macOS.

```bash
git clone https://github.com/giseli2007/Sistema-de-Otimizacao-de-Trajetorias_3D.git
cd Sistema-de-Otimizacao-de-Trajetorias_3D

python3 -m venv .venv                # Windows: py -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\Activate.ps1

pip install Pillow pytest            # pytest só é necessário para os testes
```

---

##  Como executar

Na raiz do projeto:

```bash
python3 servidor/servir.py           # Windows: py servidor/servir.py
```

Abra **http://localhost:8000** (encerre com `Ctrl + C`).

> Abrir o `index.html` direto no navegador mostra o mapa, mas o cálculo de trajetórias **não funciona**: ele depende da API servida pelo Python.


### Usando o núcleo em Python

```python
from terreno.synthetic import criar_colina
from planner.planejador import planejar

terreno = criar_colina(linhas=80, colunas=80, dx=10.0, dy=10.0, altura=50.0)
plano = planejar(terreno.grid, (50.0, 50.0), (700.0, 700.0),
                 algoritmo="a-star", criterio="esforco", conectividade=32)

m = plano.metricas
print(f"{m.comprimento_3d:.1f} m | +{m.ganho_altitude:.1f} / -{m.perda_altitude:.1f} m | "
      f"{plano.busca.nos_expandidos} nós expandidos")
```

---

##  API

`POST /api/planejar` (JSON)

| Campo | Valores | Padrão |
|---|---|---|
| `pontoInicial`, `pontoFinal` (obrigatórios) | `{latitude, longitude}` | — |
| `algoritmo` | `"dijkstra"` \| `"a-star"` | `"a-star"` |
| `criterio` | `"distancia"` \| `"esforco"` | `"distancia"` |
| `dem` | `"aws"` \| `"mapterhorn"` \| `"mapterhorn-alta"` | `"aws"` |
| `conectividade` | `8` \| `16` \| `32` | `32` |
| `veiculo` | `"padrao"` \| `"4x4"` \| `"pesado"` | `"padrao"` |
| `declividade_maxima` | razão m/m (ex.: `0.3` = 30 %) | sem limite |
| `resolucao_m` | 2 a 1000 | automática |

```bash
curl -X POST http://localhost:8000/api/planejar -H "Content-Type: application/json" \
  -d '{"pontoInicial":{"latitude":-22.380,"longitude":-44.650},
       "pontoFinal":{"latitude":-22.370,"longitude":-44.630},
       "criterio":"esforco"}'
```

A resposta traz a `trajetoria` (GeoJSON `LineString` com lon, lat, z), as `metricas`, os dados da `busca` e da `malha`. Erros: `400` parâmetros inválidos, `422` sem caminho possível, `502` falha ao baixar o relevo.

**Perfis de veículo** (`model/vehicle.py`): `padrao` (declividade máx. 20 %), `4x4` (45 %) e `pesado` (12 %), cada um com raio de curva, consumo base e fator de subida próprios.

---


## 📝 Licença

Licença **MIT**. Veja o arquivo [LICENSE](LICENSE).

## 👥 Autores

Projeto desenvolvido na **Universidade Federal de Rondônia (UNIR)**, na disciplina de **Cálculo III**.

| Nome |
|---|
|[Carlos Henrique Ribeiro Aranha](https://github.com/Caique-Afk)|
|[Clarice Thais Reyes Ortiz Pardo](https://github.com/claricethais300606-ops) |
|[Giseli de Oliveira Alves](https://github.com/gioalvs) |
|[Renato Ferreira Martins](https://github.com/Renafemarti) |
| [Samara da Silva Ramos](https://github.com/samarasilvaramos34-lgtm) |

**Docente:** Prof. Rodrigo Toledo

## 📚 Créditos e referências

- Relevo: [AWS Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) e [Mapterhorn](https://mapterhorn.com/attribution). Mapas: © OpenStreetMap, © OpenTopoMap (CC-BY-SA), © Esri. Biblioteca: [MapLibre GL JS](https://maplibre.org) (BSD-3).
- Dijkstra, E. W. (1959). *A note on two problems in connexion with graphs*. Numerische Mathematik, 1, 269–271.
- Hart, P. E.; Nilsson, N. J.; Raphael, B. (1968). *A formal basis for the heuristic determination of minimum cost paths*. IEEE Trans. Systems Science and Cybernetics, 4(2), 100–107.