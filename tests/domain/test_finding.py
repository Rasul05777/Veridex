from src.domain.task.value_objects.finding import Finding


def test_finding_is_immutable():
    f = Finding(severity="high", title="XSS", description="found xss", tool="nikto")
    import pytest
    with pytest.raises(Exception):
        f.severity = "low"  # type: ignore


def test_finding_equality():
    f1 = Finding(severity="high", title="XSS", description="d", tool="nikto")
    f2 = Finding(severity="high", title="XSS", description="d", tool="nikto")
    assert f1 == f2
