from src.domain.common.entities.entity import Entity
from src.domain.common.entities.aggregate_root import AggregateRoot
from src.domain.common.value_objects.base import ValueObject
from src.domain.common.exceptions.base import DomainException
from src.domain.common.events.event import Event
from dataclasses import dataclass
import pytest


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


def test_aggregate_root_pull_events_returns_and_clears():
    @dataclass(frozen=True)
    class SampleEvent(Event):
        msg: str

    @dataclass
    class SampleAggregate(AggregateRoot):
        id: int

    agg = SampleAggregate(id=1)
    agg._add_event(SampleEvent(msg="hello"))
    events = agg.pull_events()
    assert len(events) == 1
    assert isinstance(events[0], SampleEvent)
    # cleared after pull
    assert agg.pull_events() == []


def test_aggregate_root_events_not_shared_between_instances():
    @dataclass
    class SampleAggregate2(AggregateRoot):
        id: int

    a = SampleAggregate2(id=1)
    b = SampleAggregate2(id=2)
    a._add_event(Event())
    assert len(a.pull_events()) == 1
    assert len(b.pull_events()) == 0
