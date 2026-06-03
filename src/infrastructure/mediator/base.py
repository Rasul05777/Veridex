from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any, Type
from src.application.common.command import Command, CommandHandler
from src.application.common.query import Query, QueryHandler
from src.domain.common.events.event import Event
from src.infrastructure.mediator.command import CommandMediator
from src.infrastructure.mediator.event import EventMediator
from src.infrastructure.mediator.exception import (
    CommandHandlersNotRegisteredException,
    QueryHandlerNotRegisteredException,
)
from src.infrastructure.mediator.query import QueryMediator


@dataclass
class Mediator(EventMediator, QueryMediator, CommandMediator):
    _command_handlers: dict[Type[Command], CommandHandler] = field(
        default_factory=dict, init=False
    )
    _query_handlers: dict[Type[Query], QueryHandler] = field(
        default_factory=dict, init=False
    )

    def register_command(self, command: Type[Command], handler: CommandHandler) -> None:
        self._command_handlers[command] = handler

    def register_query(self, query: Type[Query], handler: QueryHandler) -> None:
        self._query_handlers[query] = handler

    async def handle_command(self, command: Command) -> Any:
        handler = self._command_handlers.get(command.__class__)
        if not handler:
            raise CommandHandlersNotRegisteredException(command.__class__)
        return await handler.handle(command)

    async def handle_query(self, query: Query) -> Any:
        handler = self._query_handlers.get(query.__class__)
        if not handler:
            raise QueryHandlerNotRegisteredException(query.__class__)
        return await handler.handle(query)

    async def publish(self, events) -> list:
        return []
