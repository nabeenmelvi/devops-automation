import sys
import pytest
from cmdrunner import redact_secrets, run_safe_command, validate_command


def test_validate_command_ok_and_copy():
    argv = ["python", "--version"]
    out = validate_command(argv, {"python"})
    assert out == ["python", "--version"]
    assert out is not argv


@pytest.mark.parametrize("bad", [
    [],
    ["rm", "-rf", "/"],
    ["python", "-c", "print(1); rm -rf /"],
    ["python", "a|b"],
    ["python", "$(whoami)"],
    ["python", ""],
])
def test_validate_command_rejects_unsafe(bad):
    with pytest.raises(ValueError):
        validate_command(bad, {"python"})


def test_run_safe_command_executes():
    rc, out, _ = run_safe_command([sys.executable, "-c", "print('hello')"], {sys.executable})
    assert rc == 0
    assert out.strip() == "hello"


def test_run_safe_command_blocks_disallowed():
    with pytest.raises(ValueError):
        run_safe_command(["sh", "-c", "echo hi"], {"python"})


def test_redact_secrets():
    raw = "user=alice token=abc123 API_KEY: xyz-999 password=my_pass secret: topsecret"
    red = redact_secrets(raw)
    assert "abc123" not in red
    assert "xyz-999" not in red
    assert "my_pass" not in red
    assert "topsecret" not in red
    assert "user=alice" in red
    assert "<REDACTED>" in red
