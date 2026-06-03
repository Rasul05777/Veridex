from dataclasses import dataclass
from datetime import datetime
from src.domain.common.entities.aggregate_root import AggregateRoot
from src.domain.task.value_objects.target import Target
from src.domain.task.value_objects.task_status import TaskStatus, RUNNING, DONE, ERROR
from src.domain.task.events.task_events import TaskCreated, TaskCompleted


@dataclass
class Task(AggregateRoot):
    id: int
    goal: str
    target: Target
    status: TaskStatus
    created_at: datetime

    def __post_init__(self) -> None:
        self._add_event(TaskCreated(
            task_id=self.id,
            goal=self.goal,
            target=self.target.value,
        ))

    def mark_running(self) -> None:
        self.status = TaskStatus(RUNNING)

    def mark_done(self) -> None:
        self.status = TaskStatus(DONE)
        self._add_event(TaskCompleted(task_id=self.id))

    def mark_error(self) -> None:
        self.status = TaskStatus(ERROR)
