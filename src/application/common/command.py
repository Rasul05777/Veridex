from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Generic, TypeVar

CT = TypeVar("CT", bound="Command")
CR = TypeVar("CR", bound=Any)


@dataclass(frozen=True)
class Command(ABC):
    pass


@dataclass(frozen=True)
class CommandHandler(ABC, Generic[CT, CR]):
    @abstractmethod
    async def handle(self, command: CT) -> CR: ...
