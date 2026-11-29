# -*- coding: utf-8 -*-
"""Leitura/gravação segura de arquivos JSON pequenos (configurações)."""

import json
import logging
import os
from typing import Optional

logger = logging.getLogger("sac11")


def gravar_json_atomico(caminho: str, dados: dict) -> None:
    """Grava `dados` em `caminho` sem nunca deixar o arquivo pela metade:
    escreve em um temporário, força a gravação física (fsync) e só então
    substitui o definitivo com uma operação atômica."""
    tmp = caminho + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=2, ensure_ascii=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, caminho)


def ler_json(caminho: str) -> Optional[dict]:
    """Devolve o conteúdo do JSON, ou None se não existir/estiver inválido."""
    if not os.path.exists(caminho):
        return None
    try:
        with open(caminho, "r", encoding="utf-8") as f:
            dados = json.load(f)
        return dados if isinstance(dados, dict) else None
    except (OSError, ValueError):
        logger.warning("Falha ao ler %s", caminho, exc_info=True)
        return None
