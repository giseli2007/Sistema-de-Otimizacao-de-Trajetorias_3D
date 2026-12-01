// Liga o painel de planejamento ao núcleo Python (Dijkstra / A*): seleção de dois pontos,
// chamada a /api/planejar, desenho da trajetória no mapa e preenchimento dos resultados.
import { planejar } from './api.js';

const ID_FONTE_LINHA = 'trajetoria';
const NOMES_ALGORITMO = { 'dijkstra': 'Dijkstra', 'a-star': 'A*' };
const vazio = { type: 'FeatureCollection', features: [] };

const nf = (v, casas = 0) =>
  v.toLocaleString('pt-BR', { minimumFractionDigits: casas, maximumFractionDigits: casas });
const fmtDistancia = m => (m >= 1000 ? `${nf(m / 1000, 3)} km` : `${nf(m, 1)} m`);

export function iniciarTrajetoria(map) {

  // BOTÕES DA INTERFACE
  const botaoPlanejamento = document.getElementById("iniciarPlanejamento");
  const botaoCamadas = document.getElementById("camadas");
  const botaoRelevo = document.getElementById("controleRelevo");
  const botaoLimpar = document.getElementById("limparTrajetoria");
  const botaoFechar = document.getElementById("fecharPlanejamento");
  const botaoCalcular = document.getElementById("calcularTrajetoria");

  // MENUS
  const painelPlanejamento = document.getElementById("painelPlanejamento");
  const menuCamadas = document.getElementById("menuCamadas");
  const menuRelevo = document.getElementById("menuRelevo");

  const menus = [
    painelPlanejamento,
    menuCamadas,
    menuRelevo
  ];

  // INFORMAÇÕES DOS PONTOS
  const coordenadaInicial = document.getElementById("coordenadaInicial");
  const coordenadaFinal = document.getElementById("coordenadaFinal");
  const status = document.getElementById("statusTrajetoria");

  // RESULTADOS
  const comprimento = document.getElementById("comprimentoTrajetoria");
  const inclinacao = document.getElementById("inclinacaoMaxima");
  const energia = document.getElementById("energiaEstimada");
  const nosExpandidos = document.getElementById("nosExpandidos");
  const ganhoPerda = document.getElementById("ganhoPerda");
  const tempoBusca = document.getElementById("tempoBusca");
  const tituloResultados = document.querySelector("#resultadosTrajetoria .subtitulo");
  const cartaoResultados = document.getElementById("resultadosTrajetoria");
  const botaoMinimizar = document.getElementById("minimizarResultados");

  // ESTADO DA SELEÇÃO
  let pontoInicial = null;
  let pontoFinal = null;
  let marcadorInicial = null;
  let marcadorFinal = null;
  let selecionandoPontos = false;
  let execucao = 0;   // identifica o cálculo em andamento (cálculos antigos são descartados)

  // FECHA TODOS OS MENUS
  function fecharMenus() {
    menus.forEach(menu => menu.classList.remove("aberto"));
  }
  // Fecha os menus pelos botões com data-fechar
  document.querySelectorAll("[data-fechar]").forEach(botao => {
    botao.addEventListener("click", () => {
      const idMenu = botao.dataset.fechar;
      const menu = document.getElementById(idMenu);

      if (menu) {
        menu.classList.remove("aberto");
      }
    });
  });
  // ABRE UM MENU E FECHA OS OUTROS
  function alternarMenu(menuSelecionado) {
    const estavaAberto = menuSelecionado.classList.contains("aberto");

    fecharMenus();

    if (!estavaAberto) {
      menuSelecionado.classList.add("aberto");
    }
  }

  // ABRE O PLANEJAMENTO
  botaoPlanejamento.addEventListener("click", () => {
    alternarMenu(painelPlanejamento);

    selecionandoPontos =
      painelPlanejamento.classList.contains("aberto") &&
      !pontoFinal;

    if (selecionandoPontos) {
      status.textContent = pontoInicial
        ? "Clique no mapa para escolher o destino."
        : "Clique no mapa para escolher o ponto inicial.";
    }
  });
  // Minimiza ou restaura o cartão de resultados
  botaoMinimizar.addEventListener("click", () => {
    cartaoResultados.classList.toggle("minimizado");

    const minimizado =
      cartaoResultados.classList.contains("minimizado");

    botaoMinimizar.textContent = minimizado ? "+" : "−";

    botaoMinimizar.title = minimizado
      ? "Restaurar resultados"
      : "Minimizar resultados";
  });

  // ABRE O MENU DE CAMADAS
  botaoCamadas.addEventListener("click", () => {
    alternarMenu(menuCamadas);
    selecionandoPontos = false;
  });

  // ABRE O MENU DE RELEVO
  botaoRelevo.addEventListener("click", () => {
    alternarMenu(menuRelevo);
    selecionandoPontos = false;
  });

  // FECHA O PAINEL DE PLANEJAMENTO
  botaoFechar.addEventListener("click", () => {
    fecharMenus();
    selecionandoPontos = false;
  });

  // CRIA UM MARCADOR
  function criarMarcador(coordenadas, tipo) {
    const elemento = document.createElement("div");
    elemento.className = `marcadorTrajetoria ${tipo}`;

    return new maplibregl.Marker({
      element: elemento
    })
      .setLngLat(coordenadas)
      .addTo(map);
  }

  // RECEBE OS CLIQUES NO MAPA
  map.on("click", (evento) => {

    if (!selecionandoPontos) return;

    const coordenadas = [
      evento.lngLat.lng,
      evento.lngLat.lat
    ];

    // PRIMEIRO CLIQUE: PONTO INICIAL
    if (!pontoInicial) {
      pontoInicial = coordenadas;

      marcadorInicial = criarMarcador(
        coordenadas,
        "marcadorInicial"
      );

      coordenadaInicial.textContent =
        `${coordenadas[1].toFixed(6)}, ${coordenadas[0].toFixed(6)}`;

      status.textContent =
        "Ponto inicial definido. Agora escolha o destino.";

      return;
    }

    // SEGUNDO CLIQUE: PONTO FINAL
    if (!pontoFinal) {

      if (
        coordenadas[0] === pontoInicial[0] &&
        coordenadas[1] === pontoInicial[1]
      ) {
        status.textContent =
          "Escolha um destino diferente do ponto inicial.";
        return;
      }

      pontoFinal = coordenadas;

      marcadorFinal = criarMarcador(
        coordenadas,
        "marcadorFinal"
      );

      coordenadaFinal.textContent =
        `${coordenadas[1].toFixed(6)}, ${coordenadas[0].toFixed(6)}`;

      botaoCalcular.disabled = false;
      selecionandoPontos = false;

      status.textContent =
        "Pontos definidos! Você já pode calcular a trajetória.";
    }
  });

  // LIMPA OS RESULTADOS
  function limparResultados() {
    comprimento.textContent = "—";
    inclinacao.textContent = "—";
    energia.textContent = "—";
    nosExpandidos.textContent = "—";
    ganhoPerda.textContent = "—";
    tempoBusca.textContent = "—";
    tituloResultados.textContent = "ANÁLISE DO PERCURSO";

    cartaoResultados.classList.remove("visivel");
  }

  // LINHA DA TRAJETÓRIA NO MAPA (camadas criadas na primeira vez que são necessárias)
  function garantirCamadaLinha() {
    if (map.getSource(ID_FONTE_LINHA)) return;

    map.addSource(ID_FONTE_LINHA, { type: "geojson", data: vazio });

    const forma = { "line-join": "round", "line-cap": "round" };

    map.addLayer({
      id: "trajetoria-contorno",
      type: "line",
      source: ID_FONTE_LINHA,
      layout: forma,
      paint: { "line-color": "#ffffff", "line-width": 7, "line-opacity": 0.9 }
    });

    map.addLayer({
      id: "trajetoria-linha",
      type: "line",
      source: ID_FONTE_LINHA,
      layout: forma,
      paint: { "line-color": "#3979e8", "line-width": 4 }
    });
  }

  function desenharLinha(feature) {
    garantirCamadaLinha();
    map.getSource(ID_FONTE_LINHA).setData(feature);
  }

  function removerLinha() {
    const fonte = map.getSource(ID_FONTE_LINHA);
    if (fonte) fonte.setData(vazio);
  }

  // LIMPA OS PONTOS E REINICIA A SELEÇÃO
  function limparTrajetoria() {

    if (marcadorInicial) marcadorInicial.remove();
    if (marcadorFinal) marcadorFinal.remove();

    marcadorInicial = null;
    marcadorFinal = null;

    pontoInicial = null;
    pontoFinal = null;

    coordenadaInicial.textContent = "Aguardando seleção";
    coordenadaFinal.textContent = "Aguardando seleção";

    botaoCalcular.disabled = true;

    execucao++;            // descarta qualquer cálculo ainda em andamento
    removerLinha();
    limparResultados();

    fecharMenus();
    painelPlanejamento.classList.add("aberto");

    selecionandoPontos = true;

    status.textContent =
      "Clique no mapa para escolher o ponto inicial.";
  }

  botaoLimpar.addEventListener("click", limparTrajetoria);

  // CALCULA A TRAJETÓRIA (Dijkstra ou A*, no servidor Python)
  botaoCalcular.addEventListener("click", async () => {

    if (!pontoInicial || !pontoFinal) {
      status.textContent =
        "Selecione os dois pontos antes de calcular.";
      return;
    }

    const algoritmo = document.getElementById("algoritmo").value;
    const criterio = document.getElementById("criterio").value;

    const dados = {
      pontoInicial: {
        latitude: pontoInicial[1],
        longitude: pontoInicial[0]
      },

      pontoFinal: {
        latitude: pontoFinal[1],
        longitude: pontoFinal[0]
      },

      algoritmo,
      criterio,
      dem: document.getElementById("dem").value   // mesma fonte de relevo mostrada no mapa
    };

    const minhaExecucao = ++execucao;

    removerLinha();
    limparResultados();

    botaoCalcular.disabled = true;
    status.textContent =
      `Calculando com ${NOMES_ALGORITMO[algoritmo]}… (baixa o relevo e busca o menor caminho; pode levar alguns segundos)`;

    try {
      const r = await planejar(dados);

      if (minhaExecucao !== execucao) return;   // o usuário limpou ou recalculou nesse meio-tempo

      desenharLinha(r.trajetoria);
      mostrarResultados(r);
    } catch (erro) {
      if (minhaExecucao !== execucao) return;
      status.textContent = erro.message;
    } finally {
      if (minhaExecucao === execucao) botaoCalcular.disabled = false;
    }
  });

  // PREENCHE O CARTÃO DE RESULTADOS E O STATUS
  function mostrarResultados(r) {
    const m = r.metricas;
    const nome = NOMES_ALGORITMO[r.algoritmo];

    tituloResultados.textContent = `ANÁLISE DO PERCURSO · ${nome.toUpperCase()}`;
    comprimento.textContent = fmtDistancia(m.comprimento_3d_m);
    inclinacao.textContent = `${nf(m.inclinacao_maxima * 100, 1)} % (${nf(m.inclinacao_maxima_graus, 1)}°)`;
    energia.textContent = `${nf(m.energia)} un.`;
    nosExpandidos.textContent = nf(r.busca.nos_expandidos);
    ganhoPerda.textContent = `+${nf(m.ganho_altitude_m)} m / −${nf(m.perda_altitude_m)} m`;
    tempoBusca.textContent = `${nf(r.busca.tempo_s, 2)} s`;

    cartaoResultados.classList.add("visivel");
    cartaoResultados.classList.remove("minimizado");
    botaoMinimizar.textContent = "−";

    const malha = r.malha;
    const critTexto = r.criterio === "esforco" ? "menor esforço" : "menor distância";
    status.textContent =
      `${nome} · ${critTexto}. Reta no plano: ${fmtDistancia(m.distancia_reta_m)}; ` +
      `trajetória sobre o relevo: ${fmtDistancia(m.comprimento_3d_m)}. ` +
      `Malha ${malha.linhas}×${malha.colunas} (${nf(malha.resolucao_m, 1)} m, ${malha.conectividade} direções).`;
  }

}
