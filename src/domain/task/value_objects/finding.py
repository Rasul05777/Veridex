from dataclasses import dataclass
from src.domain.common.value_objects.base import ValueObject


@dataclass(frozen=True)
class Finding(ValueObject):
    severity: str
    title: str
    description: str
    tool: str
