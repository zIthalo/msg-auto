# -*- coding: utf-8 -*-
"""Navegação por teclado entre os campos e botões de uma tela.

- Em `Entry`, `Checkbutton` e `Button`: ↑ / ↓ movem o foco para o widget
  anterior/seguinte da lista (dando a volta do último para o primeiro).
- Em `Text` (caixa de mensagem): ↑ ↓ ← → percorrem o texto normalmente, SEM
  nunca sair da caixa. Para passar a outro campo use Ctrl+↑ / Ctrl+↓
  (ou Ctrl+Tab).
"""

import tkinter as tk
from typing import List


def enable_arrow_navigation(widgets: List[tk.Widget]) -> None:
    n = len(widgets)
    if n < 2:
        return

    for i, widget in enumerate(widgets):
        anterior = widgets[i - 1]
        seguinte = widgets[(i + 1) % n]

        if isinstance(widget, tk.Text):
            widget.bind("<Control-Up>", lambda e, alvo=anterior: _focar(alvo))
            widget.bind("<Control-Down>", lambda e, alvo=seguinte: _focar(alvo))
        else:
            widget.bind("<Up>", lambda e, alvo=anterior: _focar(alvo))
            widget.bind("<Down>", lambda e, alvo=seguinte: _focar(alvo))


def _focar(widget: tk.Widget) -> str:
    widget.focus_set()
    return "break"
