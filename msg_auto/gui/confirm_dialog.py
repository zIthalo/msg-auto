# -*- coding: utf-8 -*-
"""Janela de confirmação Sim/Não, totalmente navegável pelo teclado.

Usada para operações destrutivas (excluir, restaurar padrões). Enquanto está
aberta captura o foco de teclado: ESC e as teclas atuam sobre ela primeiro.
"""

import tkinter as tk
from typing import Callable

from ..palette import FONTE_NEGRITO
from .keyboard_menu import KeyboardMenu
from .window_placement import abrir_na_posicao_da_principal


class ConfirmDialog(tk.Toplevel):
    def __init__(self, master, tema, mensagem: str, on_confirm: Callable[[bool], None]):
        super().__init__(master)
        self.on_confirm = on_confirm
        tema.registrar(self, "janela")

        self.title("Confirmação")
        self.geometry("360x210")
        abrir_na_posicao_da_principal(self)
        self.resizable(False, False)
        self.transient(master)

        tema.label(self, "texto", text=mensagem, wraplength=320, justify="center",
                   font=FONTE_NEGRITO).pack(pady=(22, 10), padx=15)

        self.menu = KeyboardMenu(
            self,
            options=[("Sim", self._confirmar_sim), ("Não", self._confirmar_nao)],
            tema=tema,
            on_escape=self._confirmar_nao,
            button_width=22,
        )
        self.menu.pack(pady=5)

        self.protocol("WM_DELETE_WINDOW", self._confirmar_nao)
        self.grab_set()
        self.after(10, self.focus_force)

    def _confirmar_sim(self) -> None:
        self.grab_release()
        self.destroy()
        self.on_confirm(True)

    def _confirmar_nao(self) -> None:
        self.grab_release()
        self.destroy()
        self.on_confirm(False)
