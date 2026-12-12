if __name__ == "__main__":
    from pathlib import Path
    import runpy

    runpy.run_path(str(Path(__file__).resolve().parents[2] / "aviso.py"), run_name="__main__")
    raise SystemExit(1)

import os
import threading

from notohiis_core import IGNORED_DIRS, ActivityLog


class LiveWebFileWatcher:
    def __init__(self, servidor, resolver_raiz, intervalo_ms):
        self.servidor = servidor
        self.resolver_raiz = resolver_raiz
        self.intervalo_ms = intervalo_ms
        self._parado = threading.Event()
        self._thread = None

    @property
    def rodando(self) -> bool:
        return self._thread is not None

    def iniciar(self):
        if self._thread is not None:
            return
        self._parado.clear()
        self._thread = threading.Thread(
            target=self._varrer_projeto,
            name="live-web-vigia",
            daemon=True,
        )
        self._thread.start()

    def parar(self):
        if self._thread is None:
            return
        self._parado.set()
        self._thread.join(timeout=2.0)
        self._thread = None

    def _varrer_projeto(self):
        raiz_anterior = None
        arquivos_anteriores = None
        while not self._parado.is_set():
            raiz = self.resolver_raiz()
            if raiz and raiz != raiz_anterior:
                self.servidor.raiz = raiz
                if raiz_anterior is not None:
                    self._recarregar("projeto trocado")
                raiz_anterior = raiz
                arquivos_anteriores = None
            arquivos = self._arquivos_do_projeto(raiz)
            if arquivos_anteriores is not None and arquivos != arquivos_anteriores:
                self._recarregar("arquivo salvo")
            arquivos_anteriores = arquivos
            self._parado.wait(self.intervalo_ms / 1000)

    def _recarregar(self, motivo):
        self.servidor.notificar_recarregamento()
        ActivityLog.record("alterou", "infor", 0.0, f"live-web {motivo}", "~")

    @staticmethod
    def _arquivos_do_projeto(raiz):
        if not raiz or not os.path.isdir(raiz):
            return {}
        arquivos = {}
        for caminho, pastas, nomes in os.walk(raiz):
            pastas[:] = [nome for nome in pastas if nome not in IGNORED_DIRS]
            for nome in nomes:
                completo = os.path.join(caminho, nome)
                try:
                    info = os.stat(completo)
                except OSError:
                    continue
                arquivos[completo] = (info.st_mtime_ns, info.st_size)
        return arquivos
