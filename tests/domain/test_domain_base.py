from src.domain.common.entities.entity import Entity
from src.domain.common.entities.aggregate_root import AggregateRoot
from src.domain.common.value_objects.base import ValueObject
from src.domain.common.exceptions.base import DomainException
from dataclasses import dataclass


def test_entity_equality_by_id():
    @dataclass
    class SampleEntity(Entity):
        id: int
        name: str

    a = SampleEntity(id=1, name="a")
    b = SampleEntity(id=1, name="b")
    assert a == b


def test_value_object_equality_by_value():
    @dataclass(frozen=True)
    class SampleVO(ValueObject):
        value: str

    assert SampleVO("x") == SampleVO("x")
    assert SampleVO("x") != SampleVO("y")


def test_domain_exception_is_exception():
    exc = DomainException("oops")
    assert isinstance(exc, Exception)
