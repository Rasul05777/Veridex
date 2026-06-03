from dataclasses import dataclass
from src.domain.common.value_objects.base import ValueObject

QUEUED = "queued"
RUNNING = "running"
DONE = "done"
ERROR = "error"


@dataclass(frozen=True)
class TaskStatus(ValueObject):
    value: str

    def __post_init__(self) -> None:
        if self.value not in (QUEUED, RUNNING, DONE, ERROR):
            raise ValueError(f"Invalid TaskStatus: {self.value}")
