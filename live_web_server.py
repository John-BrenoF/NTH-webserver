import io
import os
import threading
import urllib.parse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from live_web_reload_injector import CAMINHO_EVENTO_DE_RECARGA, injetar_recarga

HOST = "127.0.0.1"
TEMPO_ESPERA_EVENTO = 25.0
ARQUIVOS_INDICE = ("index.html", "index.htm")


class _EstadoDeRecarga:
    def __init__(self):
        self._condicao = threading.Condition()
        self._geracao = 0
        self._encerrado = False

    def notificar(self):
        with self._condicao:
            self._geracao += 1
            self._condicao.notify_all()

    def encerrar(self):
        with self._condicao:
            self._encerrado = True
            self._condicao.notify_all()

    def aguardar_evento(self) -> bool:
        with self._condicao:
            inicio = self._geracao
            self._condicao.wait_for(
                lambda: self._encerrado or self._geracao != inicio,
                TEMPO_ESPERA_EVENTO,
            )
            return not self._encerrado and self._geracao != inicio


class _ManipuladorDeRequisicoes(SimpleHTTPRequestHandler):
    def setup(self):
        self.directory = self.server.raiz
        super().setup()

    def log_message(self, formato, *argumentos):
        pass

    def do_GET(self):
        if urllib.parse.urlparse(self.path).path == CAMINHO_EVENTO_DE_RECARGA:
            self._servir_evento_de_recarga()
            return
        super().do_GET()

    def _servir_evento_de_recarga(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        if not self.server.estado_recarga.aguardar_evento():
            return
        try:
            self.wfile.write(b"data: reload\n\n")
            self.wfile.flush()
        except OSError:
            return

    def send_head(self):
        caminho = self._arquivo_html()
        if caminho is None:
            return super().send_head()
        try:
            with open(caminho, "rb") as arquivo:
                corpo = injetar_recarga(arquivo.read())
        except OSError:
            self.send_error(404, "File not found")
            return None
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        return io.BytesIO(corpo)

    def _arquivo_html(self):
        caminho = self.translate_path(self.path)
        if os.path.isdir(caminho):
            if not self.path.split("?")[0].endswith("/"):
                return None
            for nome in ARQUIVOS_INDICE:
                indice = os.path.join(caminho, nome)
                if os.path.isfile(indice):
                    return indice
            return None
        if not os.path.isfile(caminho):
            return None
        if self.guess_type(caminho) != "text/html":
            return None
        return caminho


class _ServidorHttp(ThreadingHTTPServer):
    def __init__(self, endereco, raiz, estado_recarga):
        super().__init__(endereco, _ManipuladorDeRequisicoes)
        self.raiz = raiz
        self.estado_recarga = estado_recarga


class LiveWebServer:
    def __init__(self, raiz, porta):
        self.porta = porta
        self._raiz = raiz
        self._http = None
        self._thread = None
        self._estado = _EstadoDeRecarga()

    @property
    def rodando(self) -> bool:
        return self._http is not None

    @property
    def raiz(self):
        return self._raiz

    @raiz.setter
    def raiz(self, valor):
        self._raiz = valor
        if self._http is not None:
            self._http.raiz = valor

    @property
    def url(self) -> str:
        return f"http://{HOST}:{self.porta}/"

    def iniciar(self):
        if self._http is not None:
            return
        self._estado = _EstadoDeRecarga()
        self._http = _ServidorHttp((HOST, self.porta), self._raiz, self._estado)
        self._thread = threading.Thread(
            target=self._http.serve_forever,
            kwargs={"poll_interval": 0.2},
            name="live-web-servidor",
            daemon=True,
        )
        self._thread.start()

    def parar(self):
        if self._http is None:
            return
        self._estado.encerrar()
        self._http.shutdown()
        self._http.server_close()
        self._http = None
        self._thread = None

    def notificar_recarregamento(self):
        self._estado.notificar()
