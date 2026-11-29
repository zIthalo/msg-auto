# -*- coding: utf-8 -*-
"""Ícone do programa nas janelas (barra de título e barra de tarefas).

O `--icon` do PyInstaller define só o ícone do arquivo .exe no Explorador.
Para as janelas do Tkinter também usarem o ícone, ele é aplicado aqui. Funciona
tanto rodando `python main.py` quanto no executável gerado pelo PyInstaller
(que extrai os arquivos de `--add-data` para `sys._MEIPASS`).
"""

import logging
import os
import sys

logger = logging.getLogger("sac11")


def caminho_recurso(relativo: str) -> str:
    """Caminho de um arquivo de recursos (ex: "assets/icone.ico"), no projeto
    ou dentro do executável do PyInstaller."""
    raiz = getattr(sys, "_MEIPASS", None) or os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    )
    return os.path.join(raiz, relativo)


def aplicar_icone(root) -> None:
    """Usa assets/icone.ico como ícone padrão da janela principal e de todas
    as janelas criadas depois dela. Qualquer falha só é registrada no log: a
    falta do ícone nunca impede o programa de abrir."""
    if sys.platform != "win32":
        return
    try:
        root.iconbitmap(default=caminho_recurso(os.path.join("assets", "icone.ico")))
    except Exception:
        logger.warning("Não foi possível aplicar o ícone do programa.", exc_info=True)
