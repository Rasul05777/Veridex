import pytest
from unittest.mock import patch, MagicMock
from src.infrastructure.tools.gateway import execute, list_backends


def test_execute_unknown_backend():
    result = execute("ls", backend="unknown")
    assert "Unknown backend" in result


def test_execute_runs_docker_command(mocker):
    mock_result = MagicMock()
    mock_result.stdout = "scan output\n"
    mock_result.stderr = ""
    mocker.patch("src.infrastructure.tools.gateway.subprocess.run", return_value=mock_result)
    result = execute("nmap -sV target", backend="nmap")
    assert result == "scan output\n"


def test_list_backends_returns_desc_and_tools():
    backends = list_backends()
    assert "kali" in backends
    assert "desc" in backends["kali"]
    assert "tools" in backends["kali"]
    assert "container" not in backends["kali"]
