# -*- coding: utf-8 -*-
"""Tecla Pause/Break: alterna (liga/desliga) a limpeza de números."""

import logging
import time
from typing import Callable

import keyboard

logger = logging.getLogger("sac11")


class ToggleKeyListener:
    # Nomes com que a biblioteca `keyboard` pode identificar a tecla
    # Pause/Break (Ctrl+Pause chega como "control-break processing").
    NOMES = {"pause", "break", "pause break", "control-break processing", "cancel"}

    # Autorrepetição: enquanto a tecla é mantida pressionada, o sistema envia
    # "down" várias vezes; só o primeiro conta.
    JANELA_REPETICAO = 1.0

    def __init__(self, ao_pressionar: Callable[[], None]):
        self._ao_pressionar = ao_pressionar
        self._hook = None
        self._pressionada = False
        self._ultimo_evento = 0.0

    def start(self) -> None:
        self._hook = keyboard.hook(self._on_event)

    def stop(self) -> None:
        if self._hook:
            keyboard.unhook(self._hook)
            self._hook = None

    def _on_event(self, event) -> None:
        if (getattr(event, "name", None) or "").lower() not in self.NOMES:
            return

        if event.event_type == "up":
            self._pressionada = False
            return

        agora = time.monotonic()
        repeticao = self._pressionada and (agora - self._ultimo_evento) < self.JANELA_REPETICAO
        self._pressionada = True
        self._ultimo_evento = agora
        if repeticao:
            return
        try:
            self._ao_pressionar()
        except Exception:
            logger.exception("Erro ao alternar a limpeza de números.")
