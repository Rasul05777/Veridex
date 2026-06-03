from dataclasses import dataclass
from typing import Protocol
from src.application.common.command import Command, CommandHandler


class AgentRunner(Protocol):
    async def run(self, task_id: int) -> None: ...


@dataclass(frozen=True)
class RunAgentCommand(Command):
    task_id: int


@dataclass
class RunAgentCommandHandler(CommandHandler):
    agent_runner: AgentRunner

    async def handle(self, command: RunAgentCommand) -> None:
        await self.agent_runner.run(command.task_id)
