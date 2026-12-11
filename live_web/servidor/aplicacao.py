import threading

from live_web.servidor.http import ServidorHttp
from live_web.servidor.recarga import EstadoDeRecarga

HOST = "127.0.0.1"


class LiveWebServer:
    def __init__(self, raiz, porta):
        self.porta = porta
        self._raiz = raiz
        self._http = None
        self._thread = None
        self._estado = EstadoDeRecarga()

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
        self._estado = EstadoDeRecarga()
        self._http = ServidorHttp((HOST, self.porta), self._raiz, self._estado)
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
