# -*- coding: utf-8 -*-
"""Configurações pessoais do usuário (hoje: a assinatura)."""

import logging
import threading

from . import fileio
from .config import SETTINGS_FILE

logger = logging.getLogger("sac11")


def sanitizar_assinatura(texto: str) -> str:
    """Normaliza a assinatura digitada pelo usuário.

    O sistema já coloca os asteriscos (negrito) e os dois-pontos, então
    qualquer `*` digitado é removido (um asterisco dentro do nome quebraria
    a formatação no WhatsApp), quebras de linha viram espaço e um ":" final
    é descartado.  "*Maria Silva:*" -> "Maria Silva".
    """
    texto = " ".join((texto or "").replace("*", "").split())
    return texto.rstrip(":").strip()


class UserSettings:
    """Configurações pessoais do usuário, em `configuracoes.json`:
    a assinatura e o tema (claro/escuro)."""

    TEMAS = ("claro", "escuro")

    def __init__(self, file_path: str = SETTINGS_FILE):
        self._file_path = file_path
        self._lock = threading.Lock()
        self._dados = self._carregar()

    @property
    def signature(self) -> str:
        return self._dados["signature"]

    @property
    def theme(self) -> str:
        return self._dados["theme"]

    def set_signature(self, valor: str) -> str:
        """Salva a assinatura (já normalizada) e a devolve. Se a gravação
        não for confirmada no disco, levanta OSError e nada é alterado."""
        limpo = sanitizar_assinatura(valor)
        self._gravar({**self._dados, "signature": limpo})
        logger.info("Assinatura atualizada (%d caractere(s)).", len(limpo))
        return limpo

    def set_theme(self, tema: str) -> None:
        if tema not in self.TEMAS:
            raise ValueError(f"Tema inválido: {tema!r}")
        self._gravar({**self._dados, "theme": tema})
        logger.info("Tema alterado para %s.", tema)

    def _gravar(self, novos: dict) -> None:
        with self._lock:
            fileio.gravar_json_atomico(self._file_path, novos)
            if fileio.ler_json(self._file_path) != novos:
                raise OSError(
                    f"A gravação não foi confirmada no disco em '{self._file_path}'. "
                    "Verifique se algum antivírus está bloqueando o programa."
                )
            self._dados = novos

    def _carregar(self) -> dict:
        dados = fileio.ler_json(self._file_path) or {}
        tema = dados.get("theme")
        return {
            "signature": sanitizar_assinatura(str(dados.get("signature", ""))),
            "theme": tema if tema in self.TEMAS else "claro",
        }
