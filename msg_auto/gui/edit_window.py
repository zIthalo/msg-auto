# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import messagebox

from ..command_service import CommandAlreadyExistsError, CommandNotFoundError
from .message_form import MessageForm
from .window_utils import setup_window_keyboard
from .window_placement import abrir_na_posicao_da_principal


class EditWindow(tk.Toplevel):
    """Edição de um comando: comando, mensagem, saudação e assinatura, com a
    mesma caixa de mensagem da tela de cadastro."""

    def __init__(self, master, command_service, tema, cmd):
        super().__init__(master)
        tema.registrar(self, "janela")
        self.command_service = command_service
        self.trigger_atual = cmd.trigger

        self.title(f"Editando {cmd.trigger}")
        self.geometry("440x660")
        abrir_na_posicao_da_principal(self)

        self.form = MessageForm(
            self, command_service, tema,
            on_save=self._salvar, on_cancel=self.destroy,
            trigger=cmd.trigger, message=cmd.message,
            greeting=cmd.greeting, signature=cmd.signature,
            nota="Este é um comando padrão de fábrica." if cmd.is_default else None,
        )
        self.form.pack(fill="both", expand=True)

        setup_window_keyboard(self, on_escape=self.destroy, focus_widget=self.form.cmd_entry)

    def _salvar(self, novo_trigger: str, mensagem: str, saudacao: bool, assinatura: bool) -> None:
        try:
            self.command_service.editar(self.trigger_atual, novo_trigger, mensagem, saudacao, assinatura)
        except (CommandAlreadyExistsError, CommandNotFoundError) as e:
            messagebox.showerror("Erro", str(e))
            return

        messagebox.showinfo("Sucesso", "Comando atualizado.")
        self.destroy()
