import threading

TEMPO_ESPERA_EVENTO = 25.0


class EstadoDeRecarga:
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
