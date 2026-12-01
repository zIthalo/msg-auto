# -*- coding: utf-8 -*-
import logging
import tkinter as tk
import webbrowser
from tkinter import messagebox, ttk

from ..palette import FONTE_NEGRITO, FONTE_PEQUENA
from .focus_navigation import enable_arrow_navigation
from .window_placement import abrir_na_posicao_da_principal
from .window_utils import setup_window_keyboard

logger = logging.getLogger("sac11")

AVISO = ("O download abre no navegador. Para atualizar, feche o MSG Auto e substitua o "
         "arquivo antigo pelo novo. Suas mensagens e configurações são mantidas.")


class UpdateWindow(tk.Toplevel):
    """Avisa que há uma versão nova no GitHub e mostra as novidades."""

    def __init__(self, master, tema, info, versao_atual: str):
        super().__init__(master)
        tema.registrar(self, "janela")
        self.info = info

        self.title("Atualização disponível")
        self.geometry("520x430")
        self.minsize(380, 320)
        abrir_na_posicao_da_principal(self)

        tema.label(self, "titulo", text=f"Nova versão disponível: {info.tag}", font=FONTE_NEGRITO,
                   anchor="w").pack(fill="x", padx=16, pady=(16, 2))
        tema.label(self, "mutado", text=f"Você está usando a versão {versao_atual}.", anchor="w").pack(
            fill="x", padx=16)
        tema.label(self, "texto", text="Novidades:", font=FONTE_NEGRITO, anchor="w").pack(
            fill="x", padx=16, pady=(12, 4))

        quadro = tema.frame(self, "painel")
        quadro.pack(fill="both", expand=True, padx=16)
        self.notas = tema.caixa(quadro, wrap="word", height=8)
        rolagem = ttk.Scrollbar(quadro, orient="vertical", command=self.notas.yview,
                                style="Msg.Vertical.TScrollbar")
        self.notas.configure(yscrollcommand=rolagem.set)
        rolagem.pack(side="right", fill="y")
        self.notas.pack(side="left", fill="both", expand=True)
        self.notas.insert("1.0", info.notas or "(A release não traz notas de versão.)")
        self.notas.configure(state="disabled")

        self.aviso = tema.label(self, "mutado", text=AVISO, justify="left", anchor="w",
                                wraplength=480, font=FONTE_PEQUENA)
        self.aviso.pack(fill="x", padx=16, pady=(10, 0))
        self.bind("<Configure>", self._ajustar_texto, add="+")  # acompanha o redimensionamento

        botoes = tema.frame(self, "painel")
        botoes.pack(anchor="w", padx=16, pady=14)
        self.baixar_btn = tema.botao(botoes, "primario", text="Baixar atualização", command=self._baixar,
                                     padx=18, pady=5)
        self.baixar_btn.pack(side="left", padx=(0, 8))
        self.fechar_btn = tema.botao(botoes, "botao", text="Fechar (ESC)", command=self.destroy, padx=18, pady=5)
        self.fechar_btn.pack(side="left")
        for botao in (self.baixar_btn, self.fechar_btn):
            botao.bind("<Return>", lambda e: e.widget.invoke())

        enable_arrow_navigation([self.baixar_btn, self.fechar_btn])
        setup_window_keyboard(self, on_escape=self.destroy, focus_widget=self.baixar_btn)

    def _ajustar_texto(self, event) -> None:
        if event.widget is self:
            self.aviso.configure(wraplength=max(200, event.width - 32))

    def _baixar(self) -> None:
        try:
            aberto = webbrowser.open(self.info.url_download)
        except Exception:
            logger.exception("Falha ao abrir o navegador.")
            aberto = False
        if not aberto:
            messagebox.showerror(
                "Não foi possível abrir o navegador",
                f"Abra este endereço manualmente:\n\n{self.info.url_download}",
            )
            return
        self.destroy()
