import pytest
from harness.tools import filesystem

@pytest.fixture
def workspace(tmp_path, monkeypatch):
    monkeypatch.setattr(filesystem, "WORKSPACE", tmp_path)
    return tmp_path


def test_write_file(workspace):
    result = filesystem.write("hello.txt", "Hello World")

    assert result == "wrote 11 bytes to hello.txt"
    assert (workspace / "hello.txt").read_text() == "Hello World"


def test_read_file(workspace):
    (workspace / "hello.txt").write_text("Hello World")

    result = filesystem.read("hello.txt")

    assert result == "Hello World"


def test_list_files(workspace):
    (workspace / "hello.txt").write_text("Hello")
    (workspace / "notes.txt").write_text("Notes")

    result = filesystem.list(".")

    assert result == "hello.txt\nnotes.txt"


def test_mkdir(workspace):
    result = filesystem.mkdir("documents")

    assert result == "created directory documents"
    assert (workspace / "documents").is_dir()


def test_delete_file(workspace):
    (workspace / "hello.txt").write_text("Hello")

    result = filesystem.delete("hello.txt")

    assert result == "deleted hello.txt"
    assert not (workspace / "hello.txt").exists()

def test_path_traversal_blocked(workspace):
    with pytest.raises(ValueError):
        filesystem.read("../outside.txt")
