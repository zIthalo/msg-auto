# -*- coding: utf-8 -*-
"""Aviso sonoro curto, para o usuário saber o novo estado de uma função
mesmo sem ver a janela do programa (ex: ao apertar Pause/Break no WhatsApp)."""

import threading


def avisar_estado(ativado: bool) -> None:
    """Beep agudo = ativado; grave = desativado. Só toca no Windows."""
    try:
        import winsound
    except ImportError:
        return
    frequencia = 1400 if ativado else 700
    # Em outra thread: o beep bloqueia por ~150 ms e não pode travar o teclado.
    threading.Thread(target=winsound.Beep, args=(frequencia, 150), daemon=True).start()
