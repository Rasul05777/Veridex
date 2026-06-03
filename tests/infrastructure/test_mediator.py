import pytest
from src.infrastructure.mediator.base import Mediator
from src.infrastructure.mediator.exception import CommandHandlersNotRegisteredException, QueryHandlerNotRegisteredException
from src.application.common.command import Command, CommandHandler
from src.application.common.query import Query, QueryHandler
from dataclasses import dataclass


@dataclass(frozen=True)
class PingCommand(Command):
    msg: str


@dataclass
class PingCommandHandler(CommandHandler):
    async def handle(self, command: PingCommand) -> str:
        return f"pong: {command.msg}"


@dataclass(frozen=True)
class PingQuery(Query):
    msg: str


@dataclass
class PingQueryHandler(QueryHandler):
    async def handle(self, query: PingQuery) -> str:
        return f"reply: {query.msg}"


@pytest.mark.asyncio
async def test_mediator_routes_command():
    m = Mediator()
    m.register_command(PingCommand, PingCommandHandler())
    result = await m.handle_command(PingCommand(msg="hello"))
    assert result == "pong: hello"


@pytest.mark.asyncio
async def test_mediator_routes_query():
    m = Mediator()
    m.register_query(PingQuery, PingQueryHandler())
    result = await m.handle_query(PingQuery(msg="world"))
    assert result == "reply: world"


@pytest.mark.asyncio
async def test_mediator_raises_on_unregistered_command():
    m = Mediator()
    with pytest.raises(CommandHandlersNotRegisteredException):
        await m.handle_command(PingCommand(msg="x"))


@pytest.mark.asyncio
async def test_mediator_raises_on_unregistered_query():
    m = Mediator()
    with pytest.raises(QueryHandlerNotRegisteredException):
        await m.handle_query(PingQuery(msg="x"))
