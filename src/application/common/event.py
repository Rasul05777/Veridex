from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Generic, TypeVar
from src.domain.common.events.event import Event

ET = TypeVar("ET", bound=Event)


@dataclass(frozen=True)
class EventHandler(ABC, Generic[ET]):
    @abstractmethod
    async def handle(self, event: ET) -> Any: ...
