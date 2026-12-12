if __name__ == "__main__":
    from pathlib import Path
    import runpy

    runpy.run_path(str(Path(__file__).resolve().parent / "aviso.py"), run_name="__main__")
    raise SystemExit(1)

import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from notohiis_core import ActivityLog
from tkinter import messagebox

from live_web.configuracao import LiveWebConfig
from live_web.interface.barra_status import LiveWebStatusButton
from live_web.interface.janela_configuracoes import LiveWebSettingsWindow
from live_web.navegador import abrir_no_navegador
from live_web.servidor.aplicacao import LiveWebServer
from live_web.vigia.arquivos import LiveWebFileWatcher

ATALHO_CONFIGURACOES = ("<Control-period>",)


class LiveWebPlugin:
    def __init__(self, ctx):
        self.ctx = ctx
        self.config = LiveWebConfig()
        self.config.carregar()
        self.servidor = LiveWebServer(self.raiz_do_projeto(), self.config.porta)
        self.vigia = None
        self.botao = LiveWebStatusButton(ctx, self.alternar)
        self.janela_config = LiveWebSettingsWindow(
            ctx, self.config, self.salvar_configuracoes
        )
        self.botao.montar()
        self._vincular_atalho()

    def raiz_do_projeto(self):
        raiz = getattr(self.ctx, "project_root", None)
        if raiz and os.path.isdir(raiz):
            return raiz
        return os.getcwd()

    def alternar(self):
        if self.servidor.rodando:
            self.parar()
        else:
            self.iniciar()

    def iniciar(self):
        try:
            self.servidor.porta = self.config.porta
            self.servidor.raiz = self.raiz_do_projeto()
            self.servidor.iniciar()
        except OSError as erro:
            ActivityLog.record(
                "falha", "erro", 0.0, f"live-web porta {self.config.porta}: {erro}", "!"
            )
            self._avisar(
                f"Não foi possível abrir a porta {self.config.porta} do live-web."
            )
            return
        ActivityLog.record(
            "abriu", "okay", 0.0, f"live-web porta {self.config.porta}", "+"
        )
        self.botao.definir_ativo(True)
        if self.config.atualizar_ao_salvar:
            self.vigia = LiveWebFileWatcher(
                self.servidor,
                self.raiz_do_projeto,
                self.config.intervalo_varredura_ms,
            )
            self.vigia.iniciar()
        if self.config.abrir_navegador:
            abrir_no_navegador(self.servidor.url)

    def parar(self):
        if self.vigia is not None:
            self.vigia.parar()
            self.vigia = None
        self.servidor.parar()
        self.botao.definir_ativo(False)
        ActivityLog.record("saiu", "infor", 0.0, "live-web", "-")

    def reiniciar(self):
        self.parar()
        self.iniciar()

    def abrir_configuracoes(self, event=None):
        ActivityLog.record("exibiu", "infor", 0.0, "configurações live-web", "+")
        self.janela_config.abrir()
        return "break"

    def salvar_configuracoes(self, campos):
        self.config.aplicar(campos)
        ActivityLog.record(
            "configurando", "okay", 0.0, f"live-web porta {campos['porta']}", "~"
        )
        if self.servidor.rodando:
            self.reiniciar()

    def _vincular_atalho(self):
        janela = getattr(self.ctx, "window", None)
        if janela is None:
            return
        for atalho in ATALHO_CONFIGURACOES:
            janela.bind_all(atalho, self.abrir_configuracoes, add="+")

    def _avisar(self, texto):
        janela = getattr(self.ctx, "window", None)
        if janela is None:
            print(f"[live-web] {texto}")
            return
        messagebox.showwarning("live-web", texto, parent=janela)


def setup(ctx):
    plugin = LiveWebPlugin(ctx)
    ctx.external_plugins.append(plugin)
