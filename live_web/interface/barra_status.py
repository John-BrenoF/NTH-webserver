if __name__ == "__main__":
    from pathlib import Path
    import runpy

    runpy.run_path(str(Path(__file__).resolve().parents[2] / "aviso.py"), run_name="__main__")
    raise SystemExit(1)

import customtkinter as ctk
from notohiis_core import THEME_CHANGED

COR_ATIVA = "#98c379"
COR_INATIVA_PADRAO = "#9da5b4"
HOVER_PADRAO = "#2c313a"


class LiveWebStatusButton:
    def __init__(self, ctx, ao_clicar):
        self.ctx = ctx
        self.ao_clicar = ao_clicar
        self.botao = None
        self.ativo = False
        self.cor_inativa = COR_INATIVA_PADRAO

    def montar(self):
        barra = getattr(self.ctx, "status_bar", None)
        if self.botao is not None or not isinstance(barra, ctk.CTkFrame):
            return
        tema = self._tema_da_barra()
        self.cor_inativa = tema.get("fg", COR_INATIVA_PADRAO)
        self.botao = ctk.CTkButton(
            barra,
            text="go live",
            width=0,
            height=17,
            corner_radius=6,
            fg_color="transparent",
            hover_color=tema.get("hover", HOVER_PADRAO),
            text_color=self.cor_inativa,
            font=("Segoe UI", 10, "bold"),
            command=self.ao_clicar,
        )
        self.botao.pack(side="right", padx=(10, 2))
        self.ctx.events.on(THEME_CHANGED, self.aplicar_tema)

    def definir_ativo(self, ativo: bool):
        self.ativo = ativo
        if self.botao is None:
            return
        self.botao.configure(text_color=COR_ATIVA if ativo else self.cor_inativa)

    def aplicar_tema(self, *_argumentos):
        tema = self._tema_da_barra()
        self.cor_inativa = tema.get("fg", COR_INATIVA_PADRAO)
        if self.botao is None:
            return
        self.botao.configure(
            hover_color=tema.get("hover", HOVER_PADRAO),
            text_color=COR_ATIVA if self.ativo else self.cor_inativa,
        )

    def _tema_da_barra(self):
        tema = getattr(self.ctx, "theme", {})
        return tema.get("status_bar", {}) if isinstance(tema, dict) else {}
