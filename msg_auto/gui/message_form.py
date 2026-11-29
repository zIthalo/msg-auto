# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import messagebox
from typing import Callable, Optional

from ..palette import FONTE_NEGRITO, FONTE_PEQUENA
from .focus_navigation import enable_arrow_navigation
from .header_text import HeaderText
from .text_shortcuts import enable_edit_shortcuts

DICA = (
    "Tudo o que for digitado (espaços, Enter, símbolos) é enviado exatamente como está. "
    "O trecho destacado no início (assinatura e/ou saudação) é acrescentado automaticamente e "
    "não pode ser editado. Setas percorrem o texto; Ctrl+↑ / Ctrl+↓ passam para outro campo."
)


class MessageForm(tk.Frame):
    """Formulário compartilhado pelas telas de cadastro e de edição:
    comando, mensagem, saudação e assinatura.

    A caixa de mensagem mostra, destacado, o cabeçalho (assinatura em negrito
    e/ou saudação) exatamente como será enviado, e se atualiza ao marcar ou
    desmarcar as opções. Um comando pode ter só o cabeçalho (mensagem vazia).
    """

    def __init__(
        self,
        master,
        command_service,
        tema,
        on_save: Callable[[str, str, bool, bool], None],
        on_cancel: Callable[[], None],
        *,
        trigger: str = "",
        message: str = "",
        greeting: bool = True,
        signature: bool = False,
        nota: Optional[str] = None,
    ):
        super().__init__(master)
        tema.registrar(self, "painel")
        self.command_service = command_service
        self._on_save = on_save

        tema.label(self, "texto", text="Comando (ex: //9, **a, --z)", font=FONTE_NEGRITO).pack(
            anchor="w", padx=12, pady=(12, 4))
        self.cmd_entry = tema.entry(self)
        self.cmd_entry.insert(0, trigger)
        self.cmd_entry.pack(fill="x", padx=12, ipady=4)
        enable_edit_shortcuts(self.cmd_entry)

        tema.label(self, "texto", text="Mensagem", font=FONTE_NEGRITO).pack(anchor="w", padx=12, pady=(12, 2))
        tema.label(self, "mutado", text=DICA, wraplength=380, justify="left", font=FONTE_PEQUENA).pack(
            anchor="w", padx=12)
        self.msg_text = tema.caixa(self, classe=HeaderText, height=12)
        self.msg_text.pack(fill="both", expand=True, padx=12, pady=(6, 0))
        enable_edit_shortcuts(self.msg_text)

        self.greeting_var = tk.BooleanVar(value=greeting)
        self.greeting_check = tema.check(
            self, text="Iniciar com saudação (Bom dia / Boa tarde / Boa noite)",
            variable=self.greeting_var, command=self._atualizar_cabecalho)
        self.greeting_check.pack(anchor="w", padx=12, pady=(10, 0))

        self.signature_var = tk.BooleanVar(value=signature)
        self.signature_check = tema.check(
            self, text="Iniciar com assinatura (em negrito)",
            variable=self.signature_var, command=self._ao_alternar_assinatura)
        self.signature_check.pack(anchor="w", padx=12)

        if nota:
            tema.label(self, "mutado", text=nota, font=FONTE_PEQUENA).pack(anchor="w", padx=12, pady=(4, 0))

        botoes = tema.frame(self, "painel")
        botoes.pack(anchor="w", padx=12, pady=12)
        self.salvar_btn = tema.botao(botoes, "primario", text="Salvar", command=self._salvar, padx=18, pady=5)
        self.salvar_btn.pack(side="left", padx=(0, 8))
        self.cancelar_btn = tema.botao(botoes, "botao", text="Cancelar (ESC)", command=on_cancel, padx=18, pady=5)
        self.cancelar_btn.pack(side="left")

        # Ordem importa: primeiro o cabeçalho, depois o texto do usuário.
        self._atualizar_cabecalho()
        self.msg_text.set_body(message)
        self.msg_text.edit_reset()

        enable_arrow_navigation(
            [self.cmd_entry, self.msg_text, self.greeting_check, self.signature_check,
             self.salvar_btn, self.cancelar_btn]
        )

    # -------------------- cabeçalho --------------------
    def _cabecalho(self) -> str:
        return self.command_service.montar_cabecalho(self.greeting_var.get(), self.signature_var.get())

    def _atualizar_cabecalho(self) -> None:
        self.msg_text.set_header(self._cabecalho())

    def _ao_alternar_assinatura(self) -> None:
        if self.signature_var.get() and not self.command_service.assinatura:
            messagebox.showwarning(
                "Assinatura não definida",
                "Você ainda não definiu a sua assinatura.\n\n"
                "Clique em \"Assinatura\" no menu lateral (ou pressione 2), informe o seu nome e "
                "salve. Depois, marque esta opção novamente.",
            )
            self.signature_var.set(False)
        self._atualizar_cabecalho()

    # -------------------- salvar --------------------
    def _salvar(self) -> None:
        trigger = self.cmd_entry.get().strip()
        # Somente o texto do usuário (sem o cabeçalho), exatamente como digitado.
        mensagem = self.msg_text.get_body()

        # A mensagem pode ficar vazia, desde que exista cabeçalho (assinatura
        # e/ou saudação) para ser enviado.
        if not trigger or (not mensagem.strip() and not self._cabecalho()):
            messagebox.showwarning(
                "Atenção",
                "Preencha o comando e a mensagem (ou marque saudação/assinatura).",
            )
            return

        self._on_save(trigger, mensagem, self.greeting_var.get(), self.signature_var.get())
