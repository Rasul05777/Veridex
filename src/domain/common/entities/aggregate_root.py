from abc import ABC
from dataclasses import dataclass, field
from src.domain.common.entities.entity import Entity
from src.domain.common.events.event import Event


@dataclass
class AggregateRoot(Entity, ABC):
    _events: list[Event] = field(default_factory=list, init=False, repr=False, hash=False, compare=False)

    def _add_event(self, event: Event) -> None:
        self._events.append(event)

    def pull_events(self) -> list[Event]:
        """Return and clear all pending domain events (consume-once pattern)."""
        events = list(self._events)
        self._events.clear()
        return events
