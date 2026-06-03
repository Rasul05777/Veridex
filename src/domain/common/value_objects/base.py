from dataclasses import dataclass


@dataclass(frozen=True)
class ValueObject:
    """Base for all value objects. Subclasses MUST use @dataclass(frozen=True)."""
    pass
