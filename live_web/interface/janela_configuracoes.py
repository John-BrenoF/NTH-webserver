if __name__ == "__main__":
    from pathlib import Path
    import runpy

    runpy.run_path(str(Path(__file__).resolve().parents[2] / "aviso.py"), run_name="__main__")
    raise SystemExit(1)

import customtkinter as ctk
from notohiis_core import THEME_CHANGED

from live_web.configuracao import INTERVALO_VARREDURA_PADRAO, INTERVALOS_VARREDURA

LARGURA_ROTULO = 200
COR_ERRO = "#e06c75"
FONTE_TITULO = ("Segoe UI", 16, "bold")
FONTE_SECAO = ("Segoe UI", 10, "bold")
FONTE_TEXTO = ("Segoe UI", 12)
FONTE_DETALHE = ("Segoe UI", 11)


class LiveWebSettingsWindow:
    def __init__(self, ctx, config, ao_salvar):
        self.ctx = ctx
        self.config = config
        self.ao_salvar = ao_salvar
        self.janela = None
        self.ponto = None
        self.titulo = None
        self.subtitulo = None
        self.cartoes = []
        self.secoes = []
        self.rotulos = []
        self.campo_porta = None
        self.texto_endereco = None
        self.interruptor_salvar = None
        self.interruptor_navegador = None
        self.menu_intervalo = None
        self.aviso = None
        self.botao_cancelar = None
        self.botao_salvar = None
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
        janela.resizable(False, False)
        janela.protocol("WM_DELETE_WINDOW", self._fechar)
        janela.bind("<Return>", lambda _evento: self._salvar())
        janela.bind("<Escape>", lambda _evento: self._fechar())
        self.janela = janela
        self.cartoes = []
        self.secoes = []
        self.rotulos = []

        cabecalho = ctk.CTkFrame(janela, fg_color="transparent")
        cabecalho.pack(fill="x", padx=20, pady=(20, 14))

        self.ponto = ctk.CTkLabel(cabecalho, text="●", font=("Segoe UI", 15))
        self.ponto.pack(side="left", anchor="n", pady=(4, 0))

        textos = ctk.CTkFrame(cabecalho, fg_color="transparent")
        textos.pack(side="left", padx=(9, 0))

        self.titulo = ctk.CTkLabel(
            textos, text="live-web", font=FONTE_TITULO, anchor="w"
        )
        self.titulo.pack(anchor="w")

        self.subtitulo = ctk.CTkLabel(
            textos, text="servidor local do projeto", font=FONTE_DETALHE, anchor="w"
        )
        self.subtitulo.pack(anchor="w")

        cartao_servidor = self._cartao("SERVIDOR")

        linha_porta = self._linha(cartao_servidor, "Porta")
        self.campo_porta = ctk.CTkEntry(
            linha_porta, width=110, height=30, font=FONTE_TEXTO, justify="center"
        )
        self.campo_porta.pack(side="right")
        self.campo_porta.insert(0, str(self.config.porta))
        self.campo_porta.bind("<KeyRelease>", self._atualizar_endereco)

        linha_endereco = self._linha(cartao_servidor, "Endereço")
        self.texto_endereco = ctk.CTkLabel(
            linha_endereco, text="", font=FONTE_DETALHE, anchor="e"
        )
        self.texto_endereco.pack(side="right")

        linha_navegador = self._linha(cartao_servidor, "Abrir navegador ao iniciar")
        self.interruptor_navegador = self._interruptor(linha_navegador)
        self.interruptor_navegador.pack(side="right")
        if self.config.abrir_navegador:
            self.interruptor_navegador.select()

        cartao_atualizacao = self._cartao("ATUALIZAÇÃO")

        linha_salvar = self._linha(cartao_atualizacao, "Atualizar ao salvar")
        self.interruptor_salvar = self._interruptor(linha_salvar)
        self.interruptor_salvar.pack(side="right")
        if self.config.atualizar_ao_salvar:
            self.interruptor_salvar.select()

        linha_intervalo = self._linha(cartao_atualizacao, "Intervalo da varredura")
        self.menu_intervalo = ctk.CTkOptionMenu(
            linha_intervalo,
            values=[str(valor) for valor in INTERVALOS_VARREDURA],
            width=110,
            height=30,
            dynamic_resizing=False,
        )
        self.menu_intervalo.pack(side="right")
        self.menu_intervalo.set(self._intervalo_visivel())

        rodape = ctk.CTkFrame(janela, fg_color="transparent")
        rodape.pack(fill="x", padx=20, pady=(2, 20))

        self.aviso = ctk.CTkLabel(
            rodape,
            text="",
            font=FONTE_DETALHE,
            anchor="w",
            justify="left",
            wraplength=210,
        )
        self.aviso.pack(side="left", fill="x", expand=True)

        botoes = ctk.CTkFrame(rodape, fg_color="transparent")
        botoes.pack(side="right")

        self.botao_cancelar = ctk.CTkButton(
            botoes,
            text="Cancelar",
            width=90,
            height=32,
            command=self._fechar,
        )
        self.botao_cancelar.pack(side="left", padx=(0, 8))

        self.botao_salvar = ctk.CTkButton(
            botoes, text="Salvar", width=110, height=32, command=self._salvar
        )
        self.botao_salvar.pack(side="left")

        self.aplicar_tema()
        self._atualizar_endereco()

        janela.update_idletasks()
        largura = janela.winfo_reqwidth()
        altura = janela.winfo_reqheight()
        x = mae.winfo_rootx() + max(0, (mae.winfo_width() - largura) // 2)
        y = mae.winfo_rooty() + max(0, (mae.winfo_height() - altura) // 2)
        janela.geometry(f"+{x}+{y}")

    def aplicar_tema(self, *_argumentos):
        if self.janela is None or not self.janela.winfo_exists():
            return
        cores = self._cores()
        self.janela.configure(fg_color=cores["fundo"])
        self.ponto.configure(text_color=cores["destaque"])
        self.titulo.configure(text_color=cores["texto"])
        self.subtitulo.configure(text_color=cores["dim"])
        for cartao in self.cartoes:
            cartao.configure(fg_color=cores["cartao"])
        for secao in self.secoes:
            secao.configure(text_color=cores["rotulo"])
        for rotulo in self.rotulos:
            rotulo.configure(text_color=cores["texto"])
        self.campo_porta.configure(
            fg_color=cores["campo"],
            text_color=cores["texto"],
            border_width=0,
        )
        self.texto_endereco.configure(text_color=cores["dim"])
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
            button_color=cores["rotulo"],
            button_hover_color=cores["dim"],
            dropdown_fg_color=cores["campo"],
            dropdown_text_color=cores["texto"],
            dropdown_hover_color=cores["cartao"],
        )
        self.aviso.configure(text_color=COR_ERRO)
        self.botao_cancelar.configure(
            fg_color="transparent",
            text_color=cores["dim"],
            hover_color=cores["campo"],
        )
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
        self._fechar()

    def _fechar(self):
        if self.janela is not None and self.janela.winfo_exists():
            self.janela.destroy()
        self.janela = None

    def _atualizar_endereco(self, _evento=None):
        if self.texto_endereco is None:
            return
        texto = self.campo_porta.get().strip()
        if texto.isdigit() and 1 <= int(texto) <= 65535:
            self.texto_endereco.configure(text=f"http://127.0.0.1:{texto}/")
        else:
            self.texto_endereco.configure(text="porta inválida")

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
            "campo": editor.get("bg", "#181a1f"),
            "texto": editor.get("fg", "#abb2bf"),
            "dim": sidebar.get("fg", "#868d9a"),
            "rotulo": sidebar.get("label", "#5c6370"),
            "cartao": sidebar.get("hover", "#21252b"),
            "destaque": syntax.get("builtin", "#efcf93"),
            "destaque_hover": syntax.get("keyword", "#d55fde"),
        }

    def _cartao(self, titulo):
        cartao = ctk.CTkFrame(self.janela, corner_radius=12)
        cartao.pack(fill="x", padx=20, pady=(0, 12))
        self.cartoes.append(cartao)
        secao = ctk.CTkLabel(cartao, text=titulo, font=FONTE_SECAO, anchor="w")
        secao.pack(fill="x", padx=16, pady=(14, 2))
        self.secoes.append(secao)
        return cartao

    def _linha(self, pai, texto):
        linha = ctk.CTkFrame(pai, fg_color="transparent")
        linha.pack(fill="x", padx=16, pady=6)
        rotulo = ctk.CTkLabel(
            linha, text=texto, font=FONTE_TEXTO, anchor="w", width=LARGURA_ROTULO
        )
        rotulo.pack(side="left")
        self.rotulos.append(rotulo)
        return linha

    @staticmethod
    def _interruptor(pai):
        return ctk.CTkSwitch(pai, text="", onvalue=True, offvalue=False, width=46)
