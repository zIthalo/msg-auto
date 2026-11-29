# -*- coding: utf-8 -*-
"""Tema (claro/escuro) das janelas.

Todo widget é criado por uma das fábricas do `ThemeManager` (frame, label,
botao, entry, check, caixa...) com um "papel" (ex: "primario", "mutado").
O gerenciador guarda cada widget e, ao trocar o tema, reaplica as cores em
TODOS os que ainda existem - inclusive nas janelas que estão abertas.
"""

import tkinter as tk
from tkinter import ttk

from ..palette import (
    FONTE, FONTE_NEGRITO, Paleta, configuracao_widget, paleta_por_nome,
)
from ..settings import UserSettings

# Widgets de texto que aceitam a opção "font"
_COM_FONTE = (tk.Label, tk.Button, tk.Entry, tk.Text, tk.Checkbutton)


class ThemeManager:
    def __init__(self, settings: UserSettings):
        self._settings = settings
        self._itens = []      # (widget, papel)
        self._estilo = None   # ttk.Style (criado em iniciar())

    # -------------------- estado --------------------
    @property
    def modo(self) -> str:
        return self._settings.theme

    @property
    def paleta(self) -> Paleta:
        return paleta_por_nome(self._settings.theme)

    def alternar(self) -> str:
        """Troca claro <-> escuro, salva a escolha e reaplica as cores."""
        novo = "claro" if self.modo == "escuro" else "escuro"
        self._settings.set_theme(novo)  # se a gravação falhar, nada muda
        self.reaplicar()
        return novo

    # -------------------- registro / aplicação --------------------
    def iniciar(self, raiz: tk.Tk) -> None:
        """Prepara o estilo das listas (ttk) e registra a janela raiz."""
        self._estilo = ttk.Style(raiz)
        self._estilo.theme_use("clam")  # único tema do ttk que respeita as cores
        self.registrar(raiz, "janela")
        self._aplicar_ttk()

    def registrar(self, widget, papel: str):
        self._itens.append((widget, papel))
        self.aplicar(widget, papel)
        return widget

    def aplicar(self, widget, papel: str) -> None:
        p = self.paleta
        cfg = configuracao_widget(widget.winfo_class(), papel, p)
        if cfg:
            widget.configure(**cfg)
        gancho = getattr(widget, "aplicar_paleta", None)  # ex: cor do cabeçalho da mensagem
        if gancho:
            gancho(p)

    def reaplicar(self) -> None:
        vivos = []
        for widget, papel in self._itens:
            try:
                if not widget.winfo_exists():
                    continue
                self.aplicar(widget, papel)
                vivos.append((widget, papel))
            except tk.TclError:
                continue
        self._itens = vivos
        self._aplicar_ttk()

    def _aplicar_ttk(self) -> None:
        if self._estilo is None:
            return
        p = self.paleta
        e = self._estilo
        e.configure("Msg.Treeview", background=p.campo, fieldbackground=p.campo, foreground=p.texto,
                    bordercolor=p.borda, lightcolor=p.campo, darkcolor=p.campo, borderwidth=1,
                    rowheight=30, font=FONTE)
        e.map("Msg.Treeview", background=[("selected", p.linha_sel_bg)],
              foreground=[("selected", p.linha_sel_texto)])
        e.configure("Msg.Treeview.Heading", background=p.win, foreground=p.mutado, relief="flat",
                    borderwidth=0, font=FONTE_NEGRITO)
        e.map("Msg.Treeview.Heading", background=[("active", p.win)])
        e.configure("Msg.Vertical.TScrollbar", background=p.borda, troughcolor=p.campo,
                    bordercolor=p.campo, lightcolor=p.borda, darkcolor=p.borda, arrowcolor=p.texto)

    # -------------------- fábricas --------------------
    def criar(self, classe, master, papel: str, **opcoes):
        if issubclass(classe, _COM_FONTE):
            opcoes.setdefault("font", FONTE)
        return self.registrar(classe(master, **opcoes), papel)

    def frame(self, master, papel: str = "painel", **opcoes):
        return self.criar(tk.Frame, master, papel, **opcoes)

    def label(self, master, papel: str = "texto", **opcoes):
        return self.criar(tk.Label, master, papel, **opcoes)

    def botao(self, master, papel: str = "botao", **opcoes):
        return self.criar(tk.Button, master, papel, **opcoes)

    def entry(self, master, **opcoes):
        return self.criar(tk.Entry, master, "caixa", **opcoes)

    def check(self, master, **opcoes):
        return self.criar(tk.Checkbutton, master, "check", **opcoes)

    def caixa(self, master, classe=tk.Text, **opcoes):
        return self.criar(classe, master, "caixa", **opcoes)
