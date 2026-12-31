import subprocess
import pytest
from harness.tools.bash import bash


def test_bash_success():
    result = bash("echo Hello Harness")

    assert result == "Hello Harness"



def test_bash_command_with_no_output():
    result = bash("mkdir bash_test_folder")

    assert result == "(no output)"


def test_del_bash_command_with_no_output():
    result = bash("rm -rf bash_test_folder")
    assert result == "(no output)"


def test_bash_non_zero_exit():
    result = bash("ls nonexistent_folder")

    assert result.startswith("[bash exit ")
    assert "nonexistent_folder" in result


def test_bash_stdout_and_stderr():
    result = bash("echo Hello && echo Warning >&2")

    assert "Hello" in result
    assert "--- stderr ---" in result
    assert "Warning" in result


def test_bash_timeout(monkeypatch):
    def mock_run(*args, **kwargs):
        raise subprocess.TimeoutExpired(
            cmd="sleep 100",
            timeout=60
        )

    monkeypatch.setattr(subprocess, "run", mock_run)

    result = bash("sleep 100")

    assert "[bash timeout after 60s]" in result
    assert "Command was killed" in result
