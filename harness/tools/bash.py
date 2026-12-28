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


@tool
def bash(command: str) -> str:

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
