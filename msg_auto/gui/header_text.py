# -*- coding: utf-8 -*-
"""Caixa de texto cujo início é um cabeçalho somente leitura.

Usada nas telas de cadastro/edição para mostrar, dentro da própria caixa
de mensagem, como o texto sairá: o cabeçalho (assinatura em negrito e/ou
saudação) aparece em azul logo antes do texto digitado pelo usuário, na
mesma linha em que o texto começa - exatamente como será enviado.

Como funciona: o comando Tcl do widget é "interceptado" (mesma técnica do
IDLE) para que NENHUMA alteração - digitação, Backspace, Delete, colar,
recortar, Ctrl+Backspace... - consiga modificar o cabeçalho. Tudo que o
usuário digita vai sempre para o "corpo", que começa na marca
`corpo_inicio`.

- `set_header(texto)` troca o cabeçalho (mantém o texto do usuário).
- `get_body()` / `set_body(texto)` leem/gravam só o texto do usuário.
"""

import tkinter as tk
from typing import Optional, Tuple

Posicao = Tuple[int, int]


class HeaderText(tk.Text):
    TAG = "cabecalho"
    MARK = "corpo_inicio"

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self._header = ""
        self._permitir = False  # True só enquanto o próprio widget troca o cabeçalho
        self._orig = f"{self._w}_orig"
        self.tk.call("rename", self._w, self._orig)
        self.tk.createcommand(self._w, self._dispatch)

        self.tag_configure(self.TAG, foreground="#1a4d8f", background="#e8f0fe")
        self.mark_set(self.MARK, "1.0")
        # gravidade "left": o que for digitado no início do corpo fica DEPOIS da marca
        self.mark_gravity(self.MARK, "left")

    # -------------------- API --------------------
    def aplicar_paleta(self, paleta) -> None:
        """Chamado pelo ThemeManager: o cabeçalho acompanha o tema."""
        self.tag_configure(self.TAG, foreground=paleta.cab_texto, background=paleta.cab_bg)

    def set_header(self, texto: str) -> None:
        """Troca o cabeçalho, preservando o texto do usuário. O histórico de
        desfazer (Ctrl+Z) é zerado, pois as posições mudam."""
        if texto == self._header:
            return
        self._permitir = True
        try:
            self.delete("1.0", self.MARK)
            if texto:
                # gravidade "right" só durante a inserção: a marca termina
                # DEPOIS do cabeçalho recém-inserido (sem cálculo de offsets).
                self.mark_gravity(self.MARK, "right")
                self.insert(self.MARK, texto, (self.TAG,))
                self.mark_gravity(self.MARK, "left")
        finally:
            self._permitir = False
        self._header = texto
        self.edit_reset()

    def get_body(self) -> str:
        """Texto digitado pelo usuário, exatamente como está (sem o cabeçalho)."""
        return self.get(self.MARK, "end-1c")

    def set_body(self, texto: str) -> None:
        self.delete(self.MARK, "end")
        self.insert(self.MARK, texto)

    def destroy(self) -> None:
        try:
            self.tk.deletecommand(self._w)  # remove o comando que criamos
        except tk.TclError:
            pass
        super().destroy()

    # -------------------- interceptação --------------------
    def _dispatch(self, operacao, *args):
        try:
            if not self._permitir and operacao in ("insert", "delete", "replace"):
                args = self._proteger(operacao, args)
                if args is None:
                    return ""
            return self.tk.call(self._orig, operacao, *args)
        except tk.TclError:
            return ""

    def _proteger(self, operacao: str, args: tuple) -> Optional[tuple]:
        """Ajusta (ou bloqueia, devolvendo None) uma alteração que atingiria
        o cabeçalho."""
        inicio_corpo = self._pos(self.MARK)

        if operacao == "insert":
            if len(args) < 2:
                return args
            if self._pos(args[0]) < inicio_corpo:
                # Cursor dentro do cabeçalho: o texto vai para o começo do corpo
                # e o cursor vai junto (senão as letras sairiam invertidas).
                self.tk.call(self._orig, "mark", "set", "insert", self.MARK)
                args = (self.MARK,) + tuple(args[1:])
            if len(args) == 2:
                # sem tag explícita: o texto do usuário nunca herda a cor do cabeçalho
                args = tuple(args) + ("",)
            return args

        if operacao == "replace":
            if len(args) >= 2 and self._pos(args[0]) < inicio_corpo:
                return None
            return args

        # delete: pares (início, fim); com um só índice apaga 1 caractere
        pares = []
        i = 0
        while i < len(args):
            inicio = args[i]
            fim = args[i + 1] if i + 1 < len(args) else f"{inicio} +1c"
            i += 2
            p_ini, p_fim = self._pos(inicio), self._pos(fim)
            if p_fim <= p_ini:
                continue
            if p_ini < inicio_corpo:  # a parte que cai no cabeçalho é descartada
                inicio, p_ini = self.MARK, inicio_corpo
                if p_fim <= p_ini:
                    continue
            pares += [inicio, fim]
        return tuple(pares) or None

    def _pos(self, expressao: str) -> Posicao:
        linha, coluna = str(self.tk.call(self._orig, "index", expressao)).split(".")
        return int(linha), int(coluna)
