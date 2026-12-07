// Cliente do backend: o único lugar do web/ que faz fetch para /api/...

// POST /api/planejar. Devolve o JSON da resposta (trajetória GeoJSON + métricas + dados da busca)
// ou lança Error com a mensagem do servidor, pronta para mostrar na tela.
export async function planejar(dados) {
  let resposta;
  try {
    resposta = await fetch('/api/planejar', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(dados)
    });
  } catch {
    throw new Error('Não foi possível falar com o servidor. Ele está rodando? (py servidor/servir.py)');
  }

  let corpo = null;
  try { corpo = await resposta.json(); } catch { /* resposta sem JSON (ex.: servidor antigo, sem /api) */ }

  if (!resposta.ok || !corpo || corpo.ok === false) {
    throw new Error(corpo?.erro || `O servidor respondeu com erro (HTTP ${resposta.status}). Reinicie-o com a versão mais recente.`);
  }
  return corpo;
}
