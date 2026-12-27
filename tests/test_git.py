import subprocess
import pytest
from harness.tools import git


@pytest.fixture
def git_repo(tmp_path, monkeypatch):
    monkeypatch.setattr(git, "WORKSPACE", tmp_path)

    subprocess.run(
        ["git", "init"],
        cwd=tmp_path,
        check=True,
        capture_output=True,
    )

    return tmp_path

def test_git_status_detects_untracked_file(git_repo):
    (git_repo / "hello.txt").write_text("Hello World")

    result = git.git_status()

    assert "?? hello.txt" in result


def test_git_diff_shows_unstaged_changes(git_repo):

    file = git_repo / "hello.txt"
    file.write_text("Hello World")


    subprocess.run(
        ["git", "add", "hello.txt"],
        cwd=git_repo,
        check=True,
    )

    subprocess.run(
        ["git", "commit", "-m", "Initial commit"],
        cwd=git_repo,
        check=True,
        capture_output=True,
    )

    file.write_text("Hello Python")
    result = git.git_diff()

    assert "Hello World" in result
    assert "Hello Python" in result


def test_git_log_shows_recent_commits(git_repo):
    subprocess.run(["git", "config", "user.name", "Test User"], cwd=git_repo, check=True,)

    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=git_repo, check=True,)

    (git_repo / "hello.txt").write_text("Hello World")

    subprocess.run(["git", "add", "hello.txt"], cwd=git_repo, check=True,)


    subprocess.run(["git", "commit", "-m", "First test commit"], cwd=git_repo, check=True, capture_output=True,)

    result = git.git_log()

    assert "First test commit" in result

def test_git_commit_creates_commit(git_repo):

    subprocess.run(["git", "config", "user.name", "Test User"], cwd=git_repo, check=True,)

    subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=git_repo, check=True,)

    (git_repo / "hello.txt").write_text("Hello World")

    result = git.git_commit("Add hello.txt")

    assert "Add hello.txt" in result
    assert "error" not in result.lower()


    log = subprocess.run(["git", "log", "-1", "--pretty=%s"], cwd=git_repo, capture_output=True, text=True,check=True,)

    assert log.stdout.strip() == "Add hello.txt"


def test_git_commit_fails_when_nothing_to_commit(git_repo):
    # Configure Git identity
    subprocess.run(
        ["git", "config", "user.name", "Test User"],
        cwd=git_repo,
        check=True,
    )
    subprocess.run(
        ["git", "config", "user.email", "test@example.com"],
        cwd=git_repo,
        check=True,
    )

    # Create initial commit
    (git_repo / "hello.txt").write_text("Hello World")

    subprocess.run(
        ["git", "add", "hello.txt"],
        cwd=git_repo,
        check=True,
    )
    subprocess.run(
        ["git", "commit", "-m", "Initial commit"],
        cwd=git_repo,
        check=True,
        capture_output=True,
    )

    # Try committing without any changes
    result = git.git_commit("Nothing to commit")

    assert "nothing to commit" in result.lower()


def test_git_checkout_switches_branch(git_repo):
    # Configure Git identity
    subprocess.run(
        ["git", "config", "user.name", "Test User"],
        cwd=git_repo,
        check=True,
    )
    subprocess.run(
        ["git", "config", "user.email", "test@example.com"],
        cwd=git_repo,
        check=True,
    )

    # Create initial commit
    (git_repo / "hello.txt").write_text("Hello World")
    subprocess.run(["git", "add", "-A"], cwd=git_repo, check=True)
    subprocess.run(
        ["git", "commit", "-m", "Initial commit"],
        cwd=git_repo,
        check=True,
        capture_output=True,
    )

    # Create another branch
    subprocess.run(
        ["git", "branch", "feature"],
        cwd=git_repo,
        check=True,
    )

    # Switch using our tool
    result = git.git_checkout("feature")

    assert "feature" in result.lower() or result == "(no output)"

    # Verify current branch
    branch = subprocess.run(
        ["git", "branch", "--show-current"],
        cwd=git_repo,
        capture_output=True,
        text=True,
        check=True,
    )

    assert branch.stdout.strip() == "feature"

def test_git_checkout_switches_to_previous_commit(git_repo):
    # Configure Git identity
    subprocess.run(
        ["git", "config", "user.name", "Test User"],
        cwd=git_repo,
        check=True,
    )
    subprocess.run(
        ["git", "config", "user.email", "test@example.com"],
        cwd=git_repo,
        check=True,
    )

    # First commit
    (git_repo / "hello.txt").write_text("First version")
    subprocess.run(["git", "add", "-A"], cwd=git_repo, check=True)
    subprocess.run(
        ["git", "commit", "-m", "First commit"],
        cwd=git_repo,
        check=True,
        capture_output=True,
    )

    # Save first commit hash
    first_commit = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=git_repo,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()

    # Second commit
    (git_repo / "hello.txt").write_text("Second version")
    subprocess.run(["git", "add", "-A"], cwd=git_repo, check=True)
    subprocess.run(
        ["git", "commit", "-m", "Second commit"],
        cwd=git_repo,
        check=True,
        capture_output=True,
    )

    # Checkout first commit
    git.git_checkout(first_commit)

    # Verify file content
    assert (git_repo / "hello.txt").read_text() == "First version"

def test_git_branch_lists_branches(git_repo):
    # Configure Git identity
    subprocess.run(
        ["git", "config", "user.name", "Test User"],
        cwd=git_repo,
        check=True,
    )
    subprocess.run(
        ["git", "config", "user.email", "test@example.com"],
        cwd=git_repo,
        check=True,
    )

    # Create initial commit so the branch is established
    (git_repo / "hello.txt").write_text("Hello World")
    subprocess.run(["git", "add", "-A"], cwd=git_repo, check=True)
    subprocess.run(
        ["git", "commit", "-m", "Initial commit"],
        cwd=git_repo,
        check=True,
        capture_output=True,
    )

    result = git.git_branch()


    assert "master" in result

def test_git_branch_creates_branch_without_switching(git_repo):
    subprocess.run(
        ["git", "config", "user.name", "Test User"],
        cwd=git_repo,
        check=True,
    )

    subprocess.run(
        ["git", "config", "user.email", "test@example.com"],
        cwd=git_repo,
        check=True,
    )

    (git_repo / "hello.txt").write_text("Hello World")
    subprocess.run(["git", "add", "-A"], cwd=git_repo, check=True)
    subprocess.run(
        ["git", "commit", "-m", "Initial commit"],
        cwd=git_repo,
        check=True,
        capture_output=True,
    )

    result = git.git_branch("feature")

    branches = subprocess.run(
        ["git", "branch", "--list"],
        cwd=git_repo,
        capture_output=True,
        text=True,
        check=True,
    )

    current = subprocess.run(
        ["git", "branch", "--show-current"],
        cwd=git_repo,
        capture_output=True,
        text=True,
        check=True,
    )

    assert current.stdout.strip() == "master"
