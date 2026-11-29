# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import messagebox

from ..command_service import CommandAlreadyExistsError
from .message_form import MessageForm
from .window_utils import setup_window_keyboard
from .window_placement import abrir_na_posicao_da_principal


class RegisterWindow(tk.Toplevel):
    """Tela de cadastro de uma nova mensagem/comando."""

    def __init__(self, master, command_service, tema):
        super().__init__(master)
        tema.registrar(self, "janela")
        self.command_service = command_service

        self.title("Nova mensagem")
        self.geometry("440x640")
        abrir_na_posicao_da_principal(self)

        self.form = MessageForm(self, command_service, tema, on_save=self._salvar, on_cancel=self.destroy)
        self.form.pack(fill="both", expand=True)

        setup_window_keyboard(self, on_escape=self.destroy, focus_widget=self.form.cmd_entry)

    def _salvar(self, trigger: str, mensagem: str, saudacao: bool, assinatura: bool) -> None:
        try:
            self.command_service.criar(trigger, mensagem, saudacao, assinatura)
        except CommandAlreadyExistsError as e:
            messagebox.showerror("Erro", str(e))
            return

        messagebox.showinfo("Sucesso", f"Comando '{trigger}' cadastrado.")
        self.destroy()
