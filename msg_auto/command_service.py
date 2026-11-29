# -*- coding: utf-8 -*-
"""Camada de serviço: regras de negócio de cadastro, edição, exclusão
e disparo de comandos/mensagens. Não depende de Tkinter nem de teclado -
pode ser testada isoladamente."""

import logging
from typing import Callable, Dict, List, Optional

from .models import Command
from .repository import CommandRepository
from .seed_data import DEFAULT_COMMANDS
from .greeting import GreetingService
from .composer import compor_cabecalho
from .preview import resumir
from .settings import UserSettings
from .sender import ClipboardSender

logger = logging.getLogger("sac11")


class CommandAlreadyExistsError(Exception):
    """Levantado ao tentar cadastrar um comando que já existe."""


class CommandNotFoundError(Exception):
    """Levantado ao tentar editar/excluir um comando inexistente."""


class CommandService:
    def __init__(
        self,
        repository: CommandRepository,
        sender: ClipboardSender,
        greeting_service: GreetingService,
        settings: UserSettings,
    ):
        self._repository = repository
        self._sender = sender
        self._greeting_service = greeting_service
        self._settings = settings
        self._observadores: List[Callable[[], None]] = []
        self._commands: Dict[str, Command] = {}
        self._load()

    # -------------------- carregamento / seed --------------------
    def _load(self) -> None:
        stored = self._repository.load_all()
        if not stored:
            logger.warning(
                "Nenhum comando encontrado ao carregar - iniciando com os %d "
                "comandos padrão de fábrica.",
                len(DEFAULT_COMMANDS),
            )
            stored = {c.trigger: Command(c.trigger, c.message, c.greeting, c.is_default) for c in DEFAULT_COMMANDS}
            self._repository.save_all(stored)
        self._commands = stored

    def restaurar_padrao(self) -> None:
        """Recoloca os textos padrão de fábrica (sem remover comandos
        personalizados já cadastrados pelo usuário)."""
        novos = dict(self._commands)
        for c in DEFAULT_COMMANDS:
            novos[c.trigger] = Command(c.trigger, c.message, c.greeting, is_default=True)
        self._repository.save_all(novos)
        self._commands = novos
        self._notificar()

    # -------------------- observadores --------------------
    def adicionar_observador(self, funcao: Callable[[], None]) -> None:
        """Registra `funcao`, chamada sempre que a lista de comandos muda
        (criar, editar, excluir, restaurar). Usado para atualizar as telas."""
        self._observadores.append(funcao)

    def remover_observador(self, funcao: Callable[[], None]) -> None:
        if funcao in self._observadores:
            self._observadores.remove(funcao)

    def _notificar(self) -> None:
        for funcao in list(self._observadores):
            try:
                funcao()
            except Exception:
                logger.exception("Erro ao atualizar uma tela após alterar os comandos.")

    # -------------------- consultas --------------------
    def get_all(self) -> List[Command]:
        return sorted(self._commands.values(), key=lambda c: c.trigger)

    def buscar(self, consulta: str) -> List[Command]:
        """Comandos cujo gatilho ou texto contém `consulta` (sem diferenciar
        maiúsculas de minúsculas). Consulta vazia devolve todos."""
        termo = (consulta or "").strip().casefold()
        if not termo:
            return self.get_all()
        return [
            c for c in self.get_all()
            if termo in c.trigger.casefold() or termo in c.message.casefold()
        ]

    def get(self, trigger: str) -> Optional[Command]:
        return self._commands.get(trigger)

    def all_triggers_by_length(self) -> List[str]:
        """Gatilhos ordenados do mais longo para o mais curto, para que
        o reconhecimento de comandos priorize sempre o casamento mais
        específico."""
        return sorted(self._commands.keys(), key=len, reverse=True)

    # -------------------- CRUD --------------------
    def criar(self, trigger: str, message: str, greeting: bool, signature: bool = False) -> None:
        trigger = trigger.strip()
        if not trigger:
            raise ValueError("O comando não pode ser vazio.")
        if trigger in self._commands:
            raise CommandAlreadyExistsError(f"O comando '{trigger}' já existe.")
        novos = dict(self._commands)
        novos[trigger] = Command(trigger, message, greeting, is_default=False, signature=signature)
        self._repository.save_all(novos)  # se falhar, a memória não é alterada
        self._commands = novos
        self._notificar()
        logger.info("Comando criado: %s (total agora: %d)", trigger, len(self._commands))

    def editar(
        self, trigger_atual: str, novo_trigger: str, message: str, greeting: bool, signature: bool = False
    ) -> None:
        if trigger_atual not in self._commands:
            raise CommandNotFoundError(f"O comando '{trigger_atual}' não existe.")

        novo_trigger = novo_trigger.strip()
        if not novo_trigger:
            raise ValueError("O comando não pode ser vazio.")
        if novo_trigger != trigger_atual and novo_trigger in self._commands:
            raise CommandAlreadyExistsError(f"O comando '{novo_trigger}' já existe.")

        novos = dict(self._commands)
        existente = novos.pop(trigger_atual)
        novos[novo_trigger] = Command(
            trigger=novo_trigger,
            message=message,
            greeting=greeting,
            is_default=existente.is_default,
            signature=signature,
        )
        self._repository.save_all(novos)  # se falhar, a memória não é alterada
        self._commands = novos
        self._notificar()
        logger.info("Comando editado: %s -> %s (total agora: %d)", trigger_atual, novo_trigger, len(self._commands))

    def excluir(self, trigger: str) -> None:
        if trigger not in self._commands:
            raise CommandNotFoundError(f"O comando '{trigger}' não existe.")
        novos = dict(self._commands)
        del novos[trigger]
        self._repository.save_all(novos)  # se falhar, a memória não é alterada
        self._commands = novos
        self._notificar()
        logger.info("Comando excluído: %s (total agora: %d)", trigger, len(self._commands))

    # -------------------- execução --------------------
    def montar_cabecalho(self, saudacao: bool, assinatura: bool) -> str:
        """Cabeçalho (assinatura em negrito + saudação do horário atual) que
        será colocado antes do texto. Também usado pelas telas de cadastro e
        edição para mostrar ao usuário como a mensagem sairá."""
        return compor_cabecalho(
            self._settings.signature if assinatura else "",
            self._greeting_service.obter_saudacao() if saudacao else "",
        )

    @property
    def assinatura(self) -> str:
        """Assinatura atualmente configurada pelo usuário ("" se não houver)."""
        return self._settings.signature

    def texto_final(self, cmd: Command) -> str:
        """Texto exatamente como será enviado: cabeçalho + mensagem."""
        return self.montar_cabecalho(cmd.greeting, cmd.signature) + cmd.message

    def previa(self, cmd: Command, limite: int = 90) -> str:
        """Prévia de uma linha do que o comando envia."""
        return resumir(self.texto_final(cmd), limite)

    def executar(self, trigger: str) -> None:
        cmd = self._commands.get(trigger)
        if not cmd:
            return
        self._sender.send(self.texto_final(cmd))
