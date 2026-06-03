from abc import ABC, abstractmethod
from typing import Any
from src.application.common.command import Command


class CommandMediator(ABC):
    @abstractmethod
    async def handle_command(self, command: Command) -> Any: ...
