import pytest
from src.domain.task.value_objects.target import Target
from src.domain.task.exceptions import ScopeViolation


def test_target_validate_passes_when_in_allowed():
    t = Target("https://example.com")
    t.validate(["https://example.com", "https://other.com"])  # no exception


def test_target_validate_raises_when_not_in_allowed():
    t = Target("https://evil.com")
    with pytest.raises(ScopeViolation, match="evil.com"):
        t.validate(["https://example.com"])


def test_target_equality():
    assert Target("https://a.com") == Target("https://a.com")
    assert Target("https://a.com") != Target("https://b.com")
