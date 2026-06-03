from dataclasses import dataclass
from src.domain.common.events.event import Event


@dataclass(frozen=True)
class TaskCreated(Event):
    task_id: int
    goal: str
    target: str


@dataclass(frozen=True)
class TaskCompleted(Event):
    task_id: int


@dataclass(frozen=True)
class FindingReported(Event):
    task_id: int
    severity: str
    title: str
