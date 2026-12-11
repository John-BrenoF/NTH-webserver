import io
import os
import urllib.parse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from live_web.servidor.injetor import CAMINHO_EVENTO_DE_RECARGA, injetar_recarga

ARQUIVOS_INDICE = ("index.html", "index.htm")


class ManipuladorDeRequisicoes(SimpleHTTPRequestHandler):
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


class ServidorHttp(ThreadingHTTPServer):
    def __init__(self, endereco, raiz, estado_recarga):
        super().__init__(endereco, ManipuladorDeRequisicoes)
        self.raiz = raiz
        self.estado_recarga = estado_recarga
