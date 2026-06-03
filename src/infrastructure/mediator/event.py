from abc import ABC, abstractmethod
from typing import Any, Iterable
from src.domain.common.events.event import Event


class EventMediator(ABC):
    @abstractmethod
    async def publish(self, events: Iterable[Event]) -> Iterable[Any]: ...
