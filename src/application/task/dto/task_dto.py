from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class TaskDTO:
    id: int
    goal: str
    target: str
    status: str
    created_at: datetime


@dataclass(frozen=True)
class ContextEntryDTO:
    id: int
    task_id: int
    type: str
    message: str
    agent: str
    timestamp: int
