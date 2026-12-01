# -*- coding: utf-8 -*-
"""Verificação de atualizações pelo GitHub Releases.

Consulta a API pública `releases/latest` do repositório (sem login e sem
bibliotecas externas) e compara a tag da release com a versão em execução.
A consulta roda em uma thread, para nunca travar a interface; qualquer falha
(sem internet, limite da API, repositório sem releases) é tratada e nunca
impede o uso do programa.
"""

import json
import logging
import re
import threading
import urllib.error
import urllib.request
from dataclasses import dataclass
from enum import Enum
from typing import Callable, Optional, Tuple

logger = logging.getLogger("sac11")

_REPOSITORIO_VALIDO = re.compile(r"^[A-Za-z0-9_.\-]+/[A-Za-z0-9_.\-]+$")
_VERSAO = re.compile(r"^\s*[vV]?(\d+)(?:\.(\d+))?(?:\.(\d+))?")
_LIMITE_RESPOSTA = 1_000_000          # bytes
_LIMITE_NOTAS = 4000                  # caracteres das notas da versão
_PREFIXO_URL_SEGURA = "https://github.com/"
TIMEOUT = 8.0                         # segundos


class Status(Enum):
    NAO_CONFIGURADO = "nao_configurado"
    ATUALIZADO = "atualizado"
    DISPONIVEL = "disponivel"
    SEM_VERSOES = "sem_versoes"
    ERRO = "erro"


@dataclass(frozen=True)
class InfoAtualizacao:
    tag: str            # ex: "v1.1.0"
    url_pagina: str     # página da release no GitHub
    url_download: str   # arquivo (.exe/.zip) da release, ou a página se não houver
    notas: str          # texto da release


@dataclass(frozen=True)
class ResultadoVerificacao:
    status: Status
    info: Optional[InfoAtualizacao] = None
    mensagem: str = ""


class ErroConsulta(Exception):
    def __init__(self, mensagem: str, codigo: Optional[int] = None):
        super().__init__(mensagem)
        self.codigo = codigo


def parse_versao(texto: str) -> Optional[Tuple[int, int, int]]:
    """"v1.2.3" / "1.2" / "2.0.1-beta" -> (1, 2, 3) / (1, 2, 0) / (2, 0, 1)."""
    m = _VERSAO.match(texto or "")
    if not m:
        return None
    return tuple(int(g) if g else 0 for g in m.groups())  # type: ignore[return-value]


def versao_mais_nova(remota: str, atual: str) -> bool:
    r, a = parse_versao(remota), parse_versao(atual)
    return r is not None and a is not None and r > a


def _url_segura(url) -> bool:
    return isinstance(url, str) and url.startswith(_PREFIXO_URL_SEGURA)


def _buscar_json(url: str, versao: str) -> dict:
    """GET na API do GitHub. Levanta ErroConsulta com mensagem amigável."""
    requisicao = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": f"MSG-Auto/{versao}",  # o GitHub exige um User-Agent
    })
    try:
        with urllib.request.urlopen(requisicao, timeout=TIMEOUT) as resposta:
            corpo = resposta.read(_LIMITE_RESPOSTA + 1)
    except urllib.error.HTTPError as e:
        raise ErroConsulta(f"O GitHub respondeu com o erro {e.code}.", e.code) from e
    except (urllib.error.URLError, OSError) as e:  # inclui timeout
        raise ErroConsulta("Sem conexão com a internet ou o GitHub não respondeu.") from e
    if len(corpo) > _LIMITE_RESPOSTA:
        raise ErroConsulta("Resposta do GitHub grande demais.")
    try:
        dados = json.loads(corpo.decode("utf-8"))
    except ValueError as e:
        raise ErroConsulta("Resposta inválida do GitHub.") from e
    if not isinstance(dados, dict):
        raise ErroConsulta("Resposta inválida do GitHub.")
    return dados


class UpdateChecker:
    def __init__(self, repositorio: str, versao_atual: str,
                 fetch: Optional[Callable[[str], dict]] = None):
        self._repositorio = (repositorio or "").strip()
        self._versao_atual = versao_atual
        self._fetch = fetch or (lambda url: _buscar_json(url, versao_atual))

    def verificar(self) -> ResultadoVerificacao:
        if not self._repositorio:
            return ResultadoVerificacao(Status.NAO_CONFIGURADO, mensagem="Verificação de atualizações não configurada.")
        if (not _REPOSITORIO_VALIDO.match(self._repositorio)
                or any(parte in (".", "..") for parte in self._repositorio.split("/"))):
            return ResultadoVerificacao(Status.NAO_CONFIGURADO, mensagem="Repositório do GitHub inválido.")

        url = f"https://api.github.com/repos/{self._repositorio}/releases/latest"
        try:
            dados = self._fetch(url)
        except ErroConsulta as e:
            if e.codigo == 404:  # sem releases (ou repositório privado/inexistente)
                return ResultadoVerificacao(Status.SEM_VERSOES, mensagem="Nenhuma versão publicada no GitHub.")
            if e.codigo in (403, 429):
                return ResultadoVerificacao(Status.ERRO, mensagem="Limite de consultas do GitHub atingido.")
            return ResultadoVerificacao(Status.ERRO, mensagem=str(e))
        except Exception as e:  # nunca deixa a verificação derrubar o programa
            logger.exception("Erro inesperado ao verificar atualizações.")
            return ResultadoVerificacao(Status.ERRO, mensagem=str(e))

        info = self._extrair(dados)
        if info is None:
            return ResultadoVerificacao(Status.ERRO, mensagem="A release do GitHub não tem uma versão reconhecível.")
        if versao_mais_nova(info.tag, self._versao_atual):
            return ResultadoVerificacao(Status.DISPONIVEL, info=info)
        return ResultadoVerificacao(Status.ATUALIZADO, info=info)

    def _extrair(self, dados: dict) -> Optional[InfoAtualizacao]:
        tag = str(dados.get("tag_name") or "")
        if parse_versao(tag) is None:
            return None
        pagina = dados.get("html_url")
        if not _url_segura(pagina):
            pagina = f"{_PREFIXO_URL_SEGURA}{self._repositorio}/releases/latest"
        download = pagina
        assets = dados.get("assets")
        for extensao in (".exe", ".zip"):  # prefere o executável
            for asset in assets if isinstance(assets, list) else []:
                if (isinstance(asset, dict) and str(asset.get("name", "")).lower().endswith(extensao)
                        and _url_segura(asset.get("browser_download_url"))):
                    download = asset["browser_download_url"]
                    break
            else:
                continue
            break
        notas = str(dados.get("body") or "").strip()[:_LIMITE_NOTAS]
        return InfoAtualizacao(tag=tag, url_pagina=pagina, url_download=download, notas=notas)


class UpdateService:
    """Executa a verificação em segundo plano e guarda o resultado para a
    interface ler (o Tkinter só pode ser alterado pela thread principal)."""

    def __init__(self, checker: UpdateChecker):
        self._checker = checker
        self._lock = threading.Lock()
        self._thread: Optional[threading.Thread] = None
        self._pendente: Optional[ResultadoVerificacao] = None
        self._disponivel: Optional[InfoAtualizacao] = None

    def verificar(self) -> bool:
        """Inicia a consulta. Devolve False se já houver uma em andamento."""
        with self._lock:
            if self._thread is not None and self._thread.is_alive():
                return False
            self._thread = threading.Thread(target=self._executar, daemon=True)
            self._thread.start()
            return True

    def aguardar(self, timeout: Optional[float] = None) -> None:
        thread = self._thread
        if thread is not None:
            thread.join(timeout)

    @property
    def atualizacao_disponivel(self) -> Optional[InfoAtualizacao]:
        return self._disponivel

    def consumir_resultado(self) -> Optional[ResultadoVerificacao]:
        """Devolve o resultado da última consulta uma única vez (None se não
        houver resultado novo)."""
        with self._lock:
            resultado, self._pendente = self._pendente, None
            return resultado

    def _executar(self) -> None:
        resultado = self._checker.verificar()
        logger.info("Verificação de atualizações: %s%s", resultado.status.value,
                    f" ({resultado.info.tag})" if resultado.info else "")
        with self._lock:
            if resultado.status == Status.DISPONIVEL:
                self._disponivel = resultado.info
            elif resultado.status == Status.ATUALIZADO:
                self._disponivel = None
            self._pendente = resultado
