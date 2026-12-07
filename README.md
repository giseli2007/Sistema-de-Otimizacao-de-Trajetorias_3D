# Otimização de trajetória 3D com restrições topográficas

Repositório único com duas partes que só conversam por HTTP:

- `web/`: visualização do mapa em plano/3D (pronta). Veja `web/README.md`.
- Núcleo Python: `calclib/`, `terreno/`, `model/` e `planner/` (Dijkstra e A*) implementados; `vias/` e `viz/` seguem como esqueleto.
- `servidor/`: serve o `web/` e expõe `POST /api/planejar` (`rotas.py`), que liga o mapa ao núcleo.

## Rodar a visualização
    py servidor/servir.py  
    
    #ou python3 servidor/servir.py
    
    #abrir http://localhost:8000


## Planejar uma trajetória (Dijkstra / A*)
No mapa, abra o painel ⌁, clique em dois pontos, escolha o algoritmo e o critério e clique em **Calcular trajetória**.
O servidor baixa o relevo da região (precisa de internet), monta a malha, roda a busca e devolve a linha, que é
desenhada sobre o relevo. Estradas/vias NÃO entram no cálculo: só o relevo.

- **Critério "Menor distância"**: minimiza o comprimento sobre a superfície z = f(x, y), ou seja, aproxima a geodésica
  L = ∫ √(1 + (dz/ds)²) ds. **"Menor esforço"** usa o custo de `model/cost.py` (penaliza subidas).
- **Precisão**: arestas integradas sobre a superfície bilinear, vizinhança de 32 direções (erro de discretização
  ≤ 0,5 %), origem/destino exatos (não arredondados para a malha) e métricas por integração numérica refinada.
  O limite real é a resolução do relevo público (~30 m).
- **A\* = Dijkstra em custo**: a heurística (distância reta 3D) é admissível e consistente; o A* só expande menos nós.
- Detalhes do modelo e da API: docstrings de `planner/graph.py` e `servidor/rotas.py`.

## Testes
    pip install pytest
    pytest
