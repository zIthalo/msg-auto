# -*- coding: utf-8 -*-
"""Menu de opções numeradas, totalmente navegável pelo teclado (usado nas
confirmações Sim/Não). Suporta:

- ↑ / ↓: move o foco entre as opções (a opção em foco fica destacada).
- Enter (inclusive o do teclado numérico): confirma a opção em foco.
- Teclas numéricas 1-9 (linha superior ou numpad com NumLock): acessam a
  opção correspondente direto. A tecla 0 aciona a 10ª opção, se existir.
- ESC: chama `on_escape`, se informado.
"""

import tkinter as tk
from typing import Callable, List, Optional, Tuple


class KeyboardMenu:
    def __init__(
        self,
        master: tk.Widget,
        options: List[Tuple[str, Callable[[], None]]],
        tema,
        on_escape: Optional[Callable[[], None]] = None,
        button_width: int = 32,
    ):
        self.master = master
        self.tema = tema
        self._options = options
        self._buttons: List[tk.Button] = []
        self._index = 0

        self.frame = tema.frame(master, "painel")

        for i, (label, _callback) in enumerate(options, start=1):
            numero = i if i <= 9 else (0 if i == 10 else None)
            texto = f"{numero} - {label}" if numero is not None else label
            btn = tema.botao(
                self.frame, "botao", text=texto, width=button_width, anchor="w",
                command=self._make_activator(i - 1), padx=10, pady=6,
            )
            btn.pack(pady=3, fill="x", padx=4)
            self._buttons.append(btn)

        top = master.winfo_toplevel()
        top.bind("<Up>", self._mover_cima, add="+")
        top.bind("<Down>", self._mover_baixo, add="+")
        top.bind("<Return>", self._confirmar, add="+")
        top.bind("<KP_Enter>", self._confirmar, add="+")
        top.bind("<Key>", self._tecla_numerica, add="+")
        if on_escape is not None:
            top.bind("<Escape>", lambda e: on_escape(), add="+")

        if self._buttons:
            self.frame.after(10, lambda: self._focar(0))

    def pack(self, **kwargs) -> None:
        self.frame.pack(**kwargs)

    def _make_activator(self, idx: int):
        def _ativar():
            self._focar(idx)
            self._options[idx][1]()
        return _ativar

    def _focar(self, idx: int) -> None:
        if not self._buttons:
            return
        idx = max(0, min(idx, len(self._buttons) - 1))
        for i, btn in enumerate(self._buttons):
            # a opção em foco usa o visual do botão principal
            self.tema.aplicar(btn, "primario" if i == idx else "botao")
        self._index = idx
        self._buttons[idx].focus_set()

    def _mover_cima(self, event) -> str:
        self._focar((self._index - 1) % len(self._buttons))
        return "break"

    def _mover_baixo(self, event) -> str:
        self._focar((self._index + 1) % len(self._buttons))
        return "break"

    def _confirmar(self, event) -> str:
        self._make_activator(self._index)()
        return "break"

    def _tecla_numerica(self, event) -> Optional[str]:
        ch = event.char
        if not ch or not ch.isdigit():
            return None
        n = int(ch)
        idx = 9 if n == 0 else n - 1
        if 0 <= idx < len(self._buttons):
            self._make_activator(idx)()
            return "break"
        return None
