from dataclasses import dataclass


@dataclass(eq=False)
class Entity:
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, self.__class__):
            return False
        return self.id == other.id  # type: ignore[attr-defined]

    def __hash__(self) -> int:
        return hash(self.id)  # type: ignore[attr-defined]

    def __init_subclass__(cls, **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        # Preserve Entity's id-based equality even when subclass uses @dataclass
        cls.__eq__ = Entity.__eq__  # type: ignore[method-assign]
        cls.__hash__ = Entity.__hash__  # type: ignore[method-assign]
