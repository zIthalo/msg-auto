# -*- coding: utf-8 -*-
"""Montagem do cabeçalho (assinatura + saudação) que antecede a mensagem."""


def compor_cabecalho(assinatura: str, saudacao: str) -> str:
    """Monta o cabeçalho no formato do WhatsApp (assinatura em negrito):

        assinatura + saudação -> "*Maria:* Bom dia."
        só assinatura         -> "*Maria:*"
        só saudação           -> "Bom dia."
        nenhuma               -> ""

    Nada é inserido entre o cabeçalho e o texto da mensagem: quem controla
    a separação (espaço, Enter, linha em branco) é o próprio texto.
    """
    partes = []
    if assinatura:
        partes.append(f"*{assinatura}:*")
    if saudacao:
        partes.append(saudacao)
    return " ".join(partes)
