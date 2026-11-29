# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import ttk

from ..palette import FONTE_NEGRITO
from .edit_window import EditWindow
from .window_placement import abrir_na_posicao_da_principal
from .window_utils import setup_window_keyboard


class BlocosText(tk.Text):
    """Texto somente leitura cujas cores de comando/separador seguem o tema."""

    def aplicar_paleta(self, p) -> None:
        self.tag_configure("cab", foreground=p.chip_texto, font=FONTE_NEGRITO)
        self.tag_configure("sep", foreground=p.borda)


class ListWindow(tk.Toplevel):
    """Todas as mensagens em blocos (comando, origem e texto como será
    enviado). Dois cliques em um bloco abrem a edição daquela mensagem."""

    def __init__(self, master, command_service, tema):
        super().__init__(master)
        tema.registrar(self, "janela")
        self.command_service = command_service
        self.tema = tema
        self._blocos = {}  # nome da tag do bloco -> comando

        self.title("Todas as mensagens")
        self.geometry("620x620")
        abrir_na_posicao_da_principal(self)

        tema.label(self, "mutado", text="Dê dois cliques em um bloco para editar a mensagem.").pack(
            anchor="w", padx=12, pady=(12, 0))

        quadro = tema.frame(self, "painel")
        quadro.pack(fill="both", expand=True, padx=12, pady=8)
        self.texto = tema.caixa(quadro, classe=BlocosText, wrap="word", cursor="arrow")
        rolagem = ttk.Scrollbar(quadro, orient="vertical", command=self.texto.yview,
                                style="Msg.Vertical.TScrollbar")
        self.texto.configure(yscrollcommand=rolagem.set)
        rolagem.pack(side="right", fill="y")
        self.texto.pack(side="left", fill="both", expand=True)
        self.texto.bind("<Double-Button-1>", self._duplo_clique)

        tema.botao(self, "botao", text="Voltar (ESC)", command=self.destroy, padx=18, pady=5).pack(
            anchor="w", padx=12, pady=(0, 12))

        self.command_service.adicionar_observador(self._montar)
        self._montar()
        setup_window_keyboard(self, on_escape=self.destroy, focus_widget=self.texto)

    def destroy(self) -> None:
        self.command_service.remover_observador(self._montar)
        super().destroy()

    def _montar(self) -> None:
        t = self.texto
        t.configure(state="normal")
        t.delete("1.0", "end")
        for nome in list(t.tag_names()):
            if nome.startswith("bloco"):
                t.tag_delete(nome)
        self._blocos = {}

        for i, cmd in enumerate(self.command_service.get_all()):
            nome = f"bloco{i}"
            inicio = t.index("end-1c")
            origem = "Padrão" if cmd.is_default else "Personalizado"
            extras = (" · Saudação" if cmd.greeting else "") + (" · Assinatura" if cmd.signature else "")
            t.insert("end", f"{cmd.trigger}   |   {origem}{extras}\n", ("cab",))
            t.insert("end", self.command_service.texto_final(cmd) + "\n")
            t.insert("end", "─" * 48 + "\n\n", ("sep",))
            t.tag_add(nome, inicio, "end-1c")
            self._blocos[nome] = cmd.trigger
        t.configure(state="disabled")

    def _duplo_clique(self, event) -> str:
        indice = self.texto.index(f"@{event.x},{event.y}")
        for nome in self.texto.tag_names(indice):
            trigger = self._blocos.get(nome)
            if trigger:
                cmd = self.command_service.get(trigger)
                if cmd:
                    EditWindow(self, self.command_service, self.tema, cmd)
                break
        return "break"
