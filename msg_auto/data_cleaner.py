# -*- coding: utf-8 -*-
"""Reconhecimento e limpeza de dados numéricos copiados pelo usuário.

Remove os caracteres especiais (pontos, traços, barras, parênteses, espaços
e "+") de:

- CNPJ  (inclusive o CNPJ alfanumérico):   12.345.678/0001-90
- CPF:                                      123.456.789-09
- CEP:                                      89116-755  /  89.116-755
- Telefone (com DDD, com ou sem +55):       (47) 3318-0980, 47 98802-5500
- Chave de acesso de NF-e / DACTE (CT-e):   44 dígitos, em grupos de 4 ou não
- Número de nota fiscal: 111.111, 123.133.132, "123 ", NF123.313, nf456879,
  Nº 123.456, n° 123 ...  (fica só o número; prefixo NF / nº e pontos saem)

Os espaços e quebras de linha antes/depois do número também são removidos
("123 " vira "123").

Regra de segurança: o texto só é alterado quando TODO o conteúdo copiado é
um desses dados (um por linha, se forem vários). Datas, valores em dinheiro,
endereços, frases etc. nunca são modificados.
"""

import re
from typing import Optional

_SEP = r"[\s.\-]*"

_PADROES = (
    # CNPJ numérico ou alfanumérico (os 2 últimos caracteres são dígitos verificadores)
    ("CNPJ", re.compile(r"^[0-9A-Z]{2}\.?[0-9A-Z]{3}\.?[0-9A-Z]{3}/?[0-9A-Z]{4}-?\d{2}$")),
    ("CPF", re.compile(r"^\d{3}\.?\d{3}\.?\d{3}-?\d{2}$")),
    ("CEP", re.compile(r"^(?:\d{5}-\d{3}|\d{2}\.\d{3}-\d{3})$")),
    # DDD obrigatório (parênteses opcionais) + 8 ou 9 dígitos; +55 opcional
    ("TELEFONE", re.compile(rf"^(?:\+?55{_SEP})?\(?\d{{2}}\)?{_SEP}9?\d{{4}}{_SEP}\d{{4}}$")),
    # Celular sem DDD, no formato 99999-9999
    ("TELEFONE", re.compile(r"^9\d{4}-\d{4}$")),
)

# Chave de acesso (NF-e / CT-e): 44 dígitos, separados ou não por espaço, ponto, traço ou barra
_CHAVE_CARACTERES = re.compile(r"^[\d\s.\-/]+$")
_TAMANHO_CHAVE = 44

# Número de nota fiscal: prefixo opcional (NF, nf, nº, Nº, n°, N°), separadores
# opcionais depois do prefixo (espaço . : -) e o número, que pode ter pontos de
# milhar (grupos de exatamente 3 dígitos): 123456, 123.456, 123.133.132.
_PREFIXO_NF = r"(?:nf|n[º°])"
_APOS_PREFIXO = r"[\s.:\-]*"
_NUMERO_NF = r"(?:\d{1,3}(?:\.\d{3})+|\d+)"
_ITEM_NF = rf"(?:{_PREFIXO_NF}{_APOS_PREFIXO})+{_NUMERO_NF}"  # com prefixo (obrigatório)
_NF_UNICA = re.compile(rf"^(?:{_PREFIXO_NF}{_APOS_PREFIXO})*{_NUMERO_NF}$", re.IGNORECASE)
# Vários números na mesma linha, cada um COM prefixo: "NF123 nf456879", "NF1, NF2"
_NF_LISTA = re.compile(rf"^{_ITEM_NF}(?:[\s,;]+{_ITEM_NF})+$", re.IGNORECASE)
_ITEM_NF_RE = re.compile(_ITEM_NF, re.IGNORECASE)

_NAO_ALFANUMERICO = re.compile(r"[^0-9A-Za-z]")
_NAO_DIGITO = re.compile(r"\D")

# Textos muito grandes nunca são uma lista de documentos: ignora sem analisar.
_MAX_CARACTERES = 20000


class NumericDataCleaner:
    """Decide se um texto é um dado numérico conhecido e devolve a versão limpa."""

    def identificar(self, linha: str) -> Optional[str]:
        """Nome do tipo de dado se `linha` inteira for um deles; senão None."""
        linha = linha.strip()
        if not linha:
            return None
        for nome, padrao in _PADROES:
            if padrao.match(linha):
                return nome
        if _CHAVE_CARACTERES.match(linha) and len(_NAO_DIGITO.sub("", linha)) == _TAMANHO_CHAVE:
            return "CHAVE_44"
        if _NF_UNICA.match(linha):
            return "NF"
        if _NF_LISTA.match(linha):
            return "NF_LISTA"
        return None

    def limpar(self, texto: str) -> Optional[str]:
        """Devolve o texto limpo, ou None quando não há nada a fazer (não é
        um dado conhecido, ou já está exatamente como deveria ficar).

        Aceita um dado por linha; se alguma linha não for um dado conhecido,
        o texto inteiro é deixado como está.
        """
        if not texto or len(texto) > _MAX_CARACTERES:
            return None

        limpas = []
        for linha in texto.splitlines():
            linha = linha.strip()
            if not linha:
                continue
            limpa = self._limpar_linha(linha)
            if limpa is None:
                return None
            limpas.append(limpa)

        if not limpas:
            return None
        quebra = "\r\n" if "\r\n" in texto else "\n"
        resultado = quebra.join(limpas)
        return resultado if resultado != texto else None

    def _limpar_linha(self, linha: str) -> Optional[str]:
        tipo = self.identificar(linha)
        if tipo is None:
            return None
        if tipo == "NF":
            return _NAO_DIGITO.sub("", linha)
        if tipo == "NF_LISTA":
            return " ".join(_NAO_DIGITO.sub("", m.group()) for m in _ITEM_NF_RE.finditer(linha))
        return _NAO_ALFANUMERICO.sub("", linha)
