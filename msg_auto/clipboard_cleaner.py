# -*- coding: utf-8 -*-
"""Monitor da área de transferência que remove os caracteres especiais de
CNPJ, CPF, CEP, telefones e chaves de NF-e/DACTE assim que o usuário copia.

Funciona só enquanto estiver ATIVADO (alternado pela tecla Pause/Break) e
apenas para o que for copiado DEPOIS de ativar: o que já estava na área de
transferência no momento da ativação não é alterado.
"""

import logging
import sys
import threading
from typing import Callable, Optional

import pyperclip

from .data_cleaner import NumericDataCleaner

logger = logging.getLogger("sac11")


def _numero_de_sequencia_windows() -> Optional[int]:
    """Número que o Windows incrementa a CADA cópia (mesmo que o conteúdo
    seja idêntico ao anterior). None em outros sistemas ou se indisponível."""
    if sys.platform != "win32":
        return None
    try:
        import ctypes

        valor = ctypes.windll.user32.GetClipboardSequenceNumber()
        return valor or None  # 0 = sem acesso: usa a comparação de texto
    except Exception:
        return None


class ClipboardCleaner:
    def __init__(
        self,
        cleaner: NumericDataCleaner,
        lock: threading.Lock,
        intervalo: float = 0.25,
        sequence_fn: Callable[[], Optional[int]] = _numero_de_sequencia_windows,
        paste_fn: Optional[Callable[[], str]] = None,
        copy_fn: Optional[Callable[[str], None]] = None,
    ):
        self._cleaner = cleaner
        self._lock = lock  # o mesmo do ClipboardSender
        self._intervalo = intervalo
        self._sequence = sequence_fn
        self._paste = paste_fn or pyperclip.paste
        self._copy = copy_fn or pyperclip.copy

        self._enabled = False
        self._ultima_sequencia: Optional[int] = None
        self._ultimo_texto: Optional[str] = None
        self._parar = threading.Event()
        self._thread = threading.Thread(target=self._loop, daemon=True)

    # -------------------- estado --------------------
    @property
    def enabled(self) -> bool:
        return self._enabled

    def ativar(self) -> None:
        # Marca o conteúdo atual como "já visto": só o que for copiado
        # daqui em diante é limpo.
        self._ultima_sequencia = self._sequence()
        self._ultimo_texto = self._ler_seguro()
        self._enabled = True
        logger.info("Limpeza de números ATIVADA.")

    def desativar(self) -> None:
        self._enabled = False
        logger.info("Limpeza de números DESATIVADA.")

    def alternar(self) -> bool:
        """Liga se estiver desligada e vice-versa. Devolve o novo estado."""
        if self._enabled:
            self.desativar()
        else:
            self.ativar()
        return self._enabled

    # -------------------- thread --------------------
    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._parar.set()

    def _loop(self) -> None:
        while not self._parar.is_set():
            if self._enabled:
                try:
                    self.verificar()
                except Exception:
                    logger.exception("Erro na limpeza de números.")
            self._parar.wait(self._intervalo)

    # -------------------- núcleo --------------------
    def verificar(self) -> bool:
        """Confere se houve uma nova cópia e, se for um dado reconhecido,
        troca o conteúdo da área de transferência pela versão limpa.
        Devolve True se limpou."""
        with self._lock:
            sequencia = self._sequence()
            if sequencia is not None:
                if sequencia == self._ultima_sequencia:
                    return False
                self._ultima_sequencia = sequencia

            texto = self._ler_seguro()
            if sequencia is None:  # sem número de sequência: compara o texto
                if texto == self._ultimo_texto:
                    return False
            self._ultimo_texto = texto

            novo = self._cleaner.limpar(texto)
            if novo is None:
                return False

            try:
                self._copy(novo)
            except Exception:
                logger.warning("Não foi possível gravar o texto limpo na área de transferência.", exc_info=True)
                return False

            # Registra a nossa própria escrita para não reagir a ela.
            self._ultimo_texto = novo
            nova_sequencia = self._sequence()
            if nova_sequencia is not None:
                self._ultima_sequencia = nova_sequencia
            logger.info("Área de transferência limpa (%d caractere(s)).", len(novo))
            return True

    def _ler_seguro(self) -> str:
        try:
            texto = self._paste()
            return texto if isinstance(texto, str) else ""
        except Exception:  # área de transferência ocupada por outro programa
            return ""
