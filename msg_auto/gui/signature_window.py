# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import messagebox

from ..composer import compor_cabecalho
from ..greeting import GreetingService
from ..palette import FONTE_NEGRITO
from ..settings import sanitizar_assinatura
from .focus_navigation import enable_arrow_navigation
from .text_shortcuts import enable_edit_shortcuts
from .window_placement import abrir_na_posicao_da_principal
from .window_utils import setup_window_keyboard


class SignatureWindow(tk.Toplevel):
    """Define a assinatura do usuário. Nas mensagens com a opção "Iniciar com
    assinatura", ela sai em negrito antes da saudação: *Nome:* Bom dia."""

    def __init__(self, master, settings, tema):
        super().__init__(master)
        tema.registrar(self, "janela")
        self.settings = settings

        self.title("Minha assinatura")
        self.geometry("440x270")
        abrir_na_posicao_da_principal(self)

        tema.label(self, "texto", text="Seu nome (a assinatura):", font=FONTE_NEGRITO).pack(
            anchor="w", padx=16, pady=(18, 4))
        self.entry = tema.entry(self)
        self.entry.insert(0, settings.signature)
        self.entry.pack(fill="x", padx=16, ipady=4)
        enable_edit_shortcuts(self.entry)
        self.entry.bind("<KeyRelease>", lambda e: self._atualizar_previa(), add="+")
        self.entry.bind("<Return>", lambda e: self._salvar())
        self.entry.bind("<KP_Enter>", lambda e: self._salvar())

        tema.label(self, "mutado", text="Como vai sair (no WhatsApp o nome fica em negrito):").pack(
            anchor="w", padx=16, pady=(16, 4))
        self.previa = tema.label(self, "previa", text="", justify="left", wraplength=400, anchor="w", padx=8, pady=6)
        self.previa.pack(fill="x", padx=16)

        botoes = tema.frame(self, "painel")
        botoes.pack(anchor="w", padx=16, pady=16)
        self.salvar_btn = tema.botao(botoes, "primario", text="Salvar", command=self._salvar, padx=18, pady=5)
        self.salvar_btn.pack(side="left", padx=(0, 8))
        self.cancelar_btn = tema.botao(botoes, "botao", text="Cancelar (ESC)", command=self.destroy, padx=18, pady=5)
        self.cancelar_btn.pack(side="left")

        enable_arrow_navigation([self.entry, self.salvar_btn, self.cancelar_btn])
        setup_window_keyboard(self, on_escape=self.destroy, focus_widget=self.entry)
        self._atualizar_previa()

    def _atualizar_previa(self) -> None:
        assinatura = sanitizar_assinatura(self.entry.get())
        if not assinatura:
            self.previa.config(text="(sem assinatura)")
            return
        self.previa.config(text=compor_cabecalho(assinatura, GreetingService.obter_saudacao()) + " Texto da mensagem")

    def _salvar(self) -> None:
        salva = self.settings.set_signature(self.entry.get())
        messagebox.showinfo("Sucesso", f"Assinatura salva: {salva}" if salva else "Assinatura removida.")
        self.destroy()
