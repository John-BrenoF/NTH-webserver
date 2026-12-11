import customtkinter as ctk
from notohiis_core import THEME_CHANGED

from live_web.configuracao import INTERVALO_VARREDURA_PADRAO, INTERVALOS_VARREDURA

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
        self.botao_salvar = None
        self.rotulos = []
        self.ctx.events.on(THEME_CHANGED, self.aplicar_tema)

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
        self.rotulos = []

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

        self.aviso = ctk.CTkLabel(conteudo, text="")
        self.aviso.pack(fill="x", pady=(8, 0))

        self.botao_salvar = ctk.CTkButton(
            conteudo, text="Salvar", width=100, command=self._salvar
        )
        self.botao_salvar.pack(anchor="e", pady=(14, 0))

        self.aplicar_tema()

        janela.update_idletasks()
        janela.geometry(
            f"+{mae.winfo_rootx() + DESLOCAMENTO_DA_JANELA}"
            f"+{mae.winfo_rooty() + DESLOCAMENTO_DA_JANELA}"
        )

    def aplicar_tema(self, *_argumentos):
        if self.janela is None or not self.janela.winfo_exists():
            return
        cores = self._cores()
        self.janela.configure(fg_color=cores["fundo"])
        for rotulo in self.rotulos:
            rotulo.configure(text_color=cores["rotulo"])
        self.campo_porta.configure(
            fg_color=cores["campo"],
            text_color=cores["texto"],
            border_width=1,
            border_color=cores["borda"],
        )
        for interruptor in (self.interruptor_salvar, self.interruptor_navegador):
            interruptor.configure(
                fg_color=cores["campo"],
                progress_color=cores["destaque"],
                button_color=cores["destaque"],
                button_hover_color=cores["destaque_hover"],
                text_color=cores["texto"],
            )
        self.menu_intervalo.configure(
            fg_color=cores["campo"],
            text_color=cores["texto"],
            button_color=cores["borda"],
            button_hover_color=cores["rotulo"],
            dropdown_fg_color=cores["campo"],
            dropdown_text_color=cores["texto"],
            dropdown_hover_color=cores["borda"],
        )
        self.aviso.configure(text_color=COR_ERRO)
        self.botao_salvar.configure(
            fg_color=cores["destaque"],
            hover_color=cores["destaque_hover"],
            text_color=cores["fundo"],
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

    def _cores(self):
        tema = getattr(self.ctx, "theme", {})
        if not isinstance(tema, dict):
            tema = {}
        editor = tema.get("editor", {})
        sidebar = tema.get("sidebar", {})
        syntax = tema.get("syntax", {})
        return {
            "fundo": editor.get("bg", "#181a1f"),
            "texto": editor.get("fg", "#abb2bf"),
            "rotulo": sidebar.get("label", "#5c6370"),
            "campo": sidebar.get("bg", "#181a1f"),
            "borda": sidebar.get("hover", "#2d2d2d"),
            "destaque": syntax.get("builtin", "#efcf93"),
            "destaque_hover": syntax.get("keyword", "#d55fde"),
        }

    def _linha(self, pai, rotulo, widget):
        linha = ctk.CTkFrame(pai, fg_color="transparent")
        linha.pack(fill="x", pady=5)
        rotulo_label = ctk.CTkLabel(linha, text=rotulo, anchor="w", width=LARGURA_ROTULO)
        rotulo_label.pack(side="left")
        self.rotulos.append(rotulo_label)
        widget.pack(side="right")

    @staticmethod
    def _interruptor(pai):
        return ctk.CTkSwitch(pai, text="", onvalue=True, offvalue=False, width=46)
