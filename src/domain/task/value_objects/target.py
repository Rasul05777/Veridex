from dataclasses import dataclass
from src.domain.common.value_objects.base import ValueObject
from src.domain.task.exceptions import ScopeViolation


@dataclass(frozen=True)
class Target(ValueObject):
    value: str

    def validate(self, allowed: list[str]) -> None:
        if self.value not in allowed:
            raise ScopeViolation(f"Target '{self.value}' is not in allowed scope: {allowed}")
