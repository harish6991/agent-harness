import subprocess
from harness.tools.filesystem import WORKSPACE
from harness.tools.registry import tool

BASH_TIMEOUT = 60

def _combine_output(stdout: str, stderr: str) -> str:
    """Combine stdout and stderr into a single string for the model.

    stdout comes first (usually the primary output). stderr is appended
    when non-empty with a marker so the model can tell them apart without
    us structuring the return as a dict.
    """
    # Step 1: normalize whitespace on both streams.
    stdout = stdout.strip()
    stderr = stderr.strip()

    # Step 2: return only what's non-empty; add a marker between them
    # so the model can distinguish output stream from error stream.
    if stdout and stderr:
        return f"{stdout}\n--- stderr ---\n{stderr}"
    return stdout or stderr

_CHAIN_SEPARATORS = ("&&", "||", ";", "|")

AALLOW_LIST: set[str] = {
    "python", "python3", "pip", "pip3",
    "ls", "cat", "wc", "grep", "find", "head", "tail",
    "which", "echo", "pwd",
    "git",
    }


DENY_LIST: set[str] = {"rm", "sudo", "dd", "mkfs", "mv",}


def _first_token(segment: str) -> str:
    """Return the first whitespace-separated token of a command segment."""
    segment = segment.strip()
    if not segment:
        return ""
    return segment.split()[0]

def _segments(command: str) -> list[str]:
    """Split a shell command on chain separators into its segments.

    This is a first-token-checker helper, not a full shell parser. It
    won't catch every edge case (backticks, $(...), complex quoting)
    but it handles the common chain patterns.
    """
    segments = [command]
    for sep in _CHAIN_SEPARATORS:
        segments = [
            piece
            for seg in segments
            for piece in seg.split(sep)
        ]
    return segments




def _check_policy(command: str) -> str | None:

    tokens = [_first_token(s) for s in _segments(command)]
    tokens = [t for t in tokens if t]  # drop empty segments


    if DENY_LIST:
        for token in tokens:
            if token in DENY_LIST:
                return (
                    f"[policy] '{token}' is on the deny-list — refusing to run."
                )

    # Step 3: allow-list check (empty = permissive, so skip when empty).
    if ALLOW_LIST:
        for token in tokens:
            if token not in ALLOW_LIST:
                return (
                    f"[policy] '{token}' is not on the allow-list — "
                    f"refusing to run. Allow-list currently permits: "
                    f"{', '.join(sorted(ALLOW_LIST))}."
                )

    return None





@tool
def bash(command: str) -> str:

    #checking for the policy error
    policy_error = _check_policy(command)

    if policy_error:
        return policy_error

    try:
    # Step 1: run the command with the workspace as the working directory.
        result = subprocess.run(
        command,
        shell=True,
        cwd=WORKSPACE,
        capture_output=True,
        text=True,
        timeout=BASH_TIMEOUT,
        check=False,  # non-zero exits are surfaced as text, not raised
    )
    except subprocess.TimeoutExpired:
        return (
            f"[bash timeout after {BASH_TIMEOUT}s] Command was killed. "
            f"If this was expected to take longer, consider running it "
            f"in pieces or breaking the work up."
        )

    output = _combine_output(result.stdout, result.stderr) or "(no output)"

    if result.returncode != 0:
        return f"[bash exit {result.returncode}] {output}"

    return output
