# Servidor local SEM cache que serve a pasta web/ e a API em /api/... (POST /api/planejar).
# Uso, a partir da raiz do projeto:  py servidor/servir.py  (Windows)  |  python3 servidor/servir.py
# Depois abra http://localhost:8000
# (Com "python -m http.server" o navegador pode reaproveitar módulos JS antigos e quebrar o mapa.)
import json
import pathlib
import sys
import traceback
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

RAIZ = pathlib.Path(__file__).resolve().parent.parent
WEB = RAIZ / 'web'
if str(RAIZ) not in sys.path:      # rodando "py servidor/servir.py", só servidor/ estaria no caminho de imports
    sys.path.insert(0, str(RAIZ))

from servidor.rotas import ErroApi, planejar_trajetoria  # noqa: E402

LIMITE_CORPO = 64 * 1024   # bytes: a requisição é só um JSON pequeno
ROTAS_POST = {'/api/planejar': planejar_trajetoria}


class SemCache(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def log_message(self, fmt, *args):
        # esconde pedidos automáticos do DevTools do navegador (inofensivos, mas poluem o log)
        if '.well-known' in self.path or self.path.endswith('.map'):
            return
        super().log_message(fmt, *args)

    # ---- API ----
    def _json(self, status, objeto):
        corpo = json.dumps(objeto, ensure_ascii=False, allow_nan=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def _erro(self, status, mensagem):
        self._json(status, {'ok': False, 'erro': mensagem})

    def do_GET(self):
        if self.path.startswith('/api/'):
            return self._erro(405, 'Use POST nesta rota.')
        super().do_GET()

    def do_POST(self):
        rota = ROTAS_POST.get(self.path.split('?')[0])
        if rota is None:
            return self._erro(404, 'Rota não encontrada.')

        try:
            tamanho = int(self.headers.get('Content-Length') or 0)
        except ValueError:
            tamanho = 0
        if tamanho <= 0:
            return self._erro(400, 'Corpo da requisição vazio.')
        if tamanho > LIMITE_CORPO:
            return self._erro(413, 'Requisição grande demais.')

        try:
            dados = json.loads(self.rfile.read(tamanho).decode('utf-8'))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return self._erro(400, 'JSON inválido.')

        try:
            self._json(200, rota(dados))
        except ErroApi as erro:
            self._erro(erro.status, erro.mensagem)
        except Exception:          # bug inesperado: registra no terminal e responde sem vazar detalhes
            traceback.print_exc()
            self._erro(500, 'Erro interno ao planejar a trajetória. Veja o terminal do servidor.')


if __name__ == '__main__':
    if not WEB.is_dir():
        sys.exit(f'Pasta do site não encontrada: {WEB}')
    servidor = ThreadingHTTPServer(('127.0.0.1', 8000), partial(SemCache, directory=str(WEB)))
    print('Abra http://localhost:8000  (Ctrl+C para encerrar)')
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print('\nServidor encerrado.')
    finally:
        servidor.server_close()
