# -*- coding: utf-8 -*-
"""Prévia de uma linha só de uma mensagem (usada nas listas)."""

import re


def resumir(texto: str, limite: int = 90) -> str:
    """Junta as linhas do texto em uma só (separadas por " · "), sem espaços
    repetidos, e corta com "…" se passar de `limite` caracteres."""
    partes = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"[\r\n]+", texto)]
    plano = " · ".join(p for p in partes if p)
    if len(plano) <= limite:
        return plano
    return plano[: limite - 1].rstrip() + "…"
