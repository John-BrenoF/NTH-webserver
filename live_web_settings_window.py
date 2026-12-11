import customtkinter as ctk

from live_web_config import INTERVALO_VARREDURA_PADRAO, INTERVALOS_VARREDURA

LARGURA_ROTULO = 170
COR_ERRO = "#e06c75"
DESLOCAMENTO_DA_JANELA = 90


class LiveWebSettingsWindow:
    def __init__(self, ctx, config, ao_salvar):
        self.ctx = ctx
        self.config = config
        self.ao_salvar = ao_salvar
        self.janela = None
        self.campo_porta = None
        self.interruptor_salvar = None
        self.interruptor_navegador = None
        self.menu_intervalo = None
        self.aviso = None

    def abrir(self):
        mae = getattr(self.ctx, "window", None)
        if mae is None:
            return
        if self.janela is not None and self.janela.winfo_exists():
            self.janela.lift()
            self.janela.focus_force()
            return

        janela = ctk.CTkToplevel(mae)
        janela.title("live-web")
        janela.transient(mae)
        self.janela = janela

        conteudo = ctk.CTkFrame(janela, fg_color="transparent")
        conteudo.pack(fill="both", expand=True, padx=18, pady=16)

        self.campo_porta = ctk.CTkEntry(conteudo, width=90)
        self._linha(conteudo, "Porta", self.campo_porta)
        self.campo_porta.insert(0, str(self.config.porta))

        self.interruptor_salvar = self._interruptor(conteudo)
        self._linha(conteudo, "Atualizar ao salvar", self.interruptor_salvar)
        if self.config.atualizar_ao_salvar:
            self.interruptor_salvar.select()

        self.interruptor_navegador = self._interruptor(conteudo)
        self._linha(conteudo, "Abrir navegador ao iniciar", self.interruptor_navegador)
        if self.config.abrir_navegador:
            self.interruptor_navegador.select()

        self.menu_intervalo = ctk.CTkOptionMenu(
            conteudo,
            values=[str(valor) for valor in INTERVALOS_VARREDURA],
            width=90,
            dynamic_resizing=False,
        )
        self._linha(conteudo, "Varredura (ms)", self.menu_intervalo)
        self.menu_intervalo.set(self._intervalo_visivel())

        self.aviso = ctk.CTkLabel(conteudo, text="", text_color=COR_ERRO)
        self.aviso.pack(fill="x", pady=(8, 0))

        ctk.CTkButton(
            conteudo, text="Salvar", width=100, command=self._salvar
        ).pack(anchor="e", pady=(14, 0))

        janela.update_idletasks()
        janela.geometry(
            f"+{mae.winfo_rootx() + DESLOCAMENTO_DA_JANELA}"
            f"+{mae.winfo_rooty() + DESLOCAMENTO_DA_JANELA}"
        )

    def _salvar(self):
        texto_da_porta = self.campo_porta.get().strip()
        if not texto_da_porta.isdigit() or not 1 <= int(texto_da_porta) <= 65535:
            self.aviso.configure(text="Porta inválida: use um número de 1 a 65535")
            return
        campos = {
            "porta": int(texto_da_porta),
            "atualizar_ao_salvar": bool(self.interruptor_salvar.get()),
            "abrir_navegador": bool(self.interruptor_navegador.get()),
            "intervalo_varredura_ms": int(self.menu_intervalo.get()),
        }
        self.ao_salvar(campos)
        self.janela.destroy()
        self.janela = None

    def _intervalo_visivel(self) -> str:
        intervalo = str(self.config.intervalo_varredura_ms)
        if intervalo in [str(valor) for valor in INTERVALOS_VARREDURA]:
            return intervalo
        return str(INTERVALO_VARREDURA_PADRAO)

    @staticmethod
    def _linha(pai, rotulo, widget):
        linha = ctk.CTkFrame(pai, fg_color="transparent")
        linha.pack(fill="x", pady=5)
        ctk.CTkLabel(
            linha, text=rotulo, anchor="w", width=LARGURA_ROTULO
        ).pack(side="left")
        widget.pack(side="right")

    @staticmethod
    def _interruptor(pai):
        return ctk.CTkSwitch(pai, text="", onvalue=True, offvalue=False, width=46)
