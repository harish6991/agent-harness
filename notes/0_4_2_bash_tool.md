```text
project/
│
├── harness/
|   ├──memory/
         ├── __init__.py
         ├── agents_md.py
|   ├──tools/
|        ├── __init__.py    
|        ├──registry.py
|        ├──git.py
         ├──bash.py      
|        └──filesystem.py
│   ├── __init__.py
│   └── agent.py
├── notes
|    ├──system_prompt.md
|    └──kimi-option.md
├── tests/
│   └── test_registry.py
├── smoke.py
├── README.md
├── requirements.txt
├── .gitignore
├── .env
└── .env.example
```
### Creating the bash tool ###
----Design Decisions----

  - Subprocess will run the bash string command directly
  - Unlike the git tool where we used an argument-list form: subprocess.run(["git", *args])

  - The bash tool will set shell=True : subprocess.run(command, shell=True)

  - This will allow all bash features including composability with pipes, redirects, command  chaining, etc., to work natively

  - Don't panic, we will be dealing with the security issues this poses in a later lesson


----Working directory is pinned to the workspace--

  - Same operation scoping with did in the Filesystem chapter

  - The model can execute any bash command it wants but all operations can only happen within the workspace

-----Timeout will be set to 60 seconds---

  - Individual bash commands get a 60-second timeout.

  - Longer than git's 10s because bash covers real-world work: pip install a small package, curl a URL, git clone a small repo, run a script that does real computation.

  - All of these can legitimately take 30+ seconds. 60 seconds gives room for these while still catching genuinely hung processes


----Output Combination - stdout + stderr----

  - Git preferred stdout and fell back to stderr

  - For bash, we combine them differently: stdout gets returned as the primary output, and stderr gets appended when non-empty.

  - This is because bash commands frequently produce useful output on both streams: “a program might print progress to stdout and warnings to stderr, or fail with the error on stderr while still having emitted useful stdout beforehand”


---Exit code surfacing---


- Same pattern as git: if the command returns non-zero, prefix the output with [bash exit N].

- This is the model's clearest signal that something failed.

- Without it, a model reading only stdout might see success-looking output and miss that the command actually exited with an error.

-- Tool name---
- The tool name will be bash , matching the actual system program

- Matches how the model already thinks about shell commands — "run this in bash" is a natural phrase.

## below is the tool for the bash.py ###

"""Bash tool: the meta-tool that gives the agent access to the shell.
"""

import subprocess
from harness.tools.filesystem import WORKSPACE
from harness.tools.registry import tool


# Per-command timeout. Longer than git's 10s because bash covers real
# work (installs, network calls, running scripts) that legitimately
# takes 30-60 seconds.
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
    """Execute a bash command in the workspace and return its combined output.

    The command runs with the workspace as the working directory. Full shell
    interpretation is applied — pipes, redirects, variable expansion, and
    command chaining all work as they would at a real terminal.

    Use bash for anything the filesystem or git tools don't cover: running
    scripts, invoking system utilities (grep, find, curl, wc, sort),
    installing packages (pip install ...), or executing code the agent has
    written to a file (python script.py, node script.js).

    Returns stdout followed by stderr (when non-empty). Exit codes other
    than 0 are surfaced with a [bash exit N] prefix so the model can
    recognize failures and recover.
    """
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
        # Step 2a: on timeout, tell the model explicitly what happened and
        # what its next move should be.
        return (
            f"[bash timeout after {BASH_TIMEOUT}s] Command was killed. "
            f"If this was expected to take longer, consider running it "
            f"in pieces or breaking the work up."
        )

    # Step 2b: assemble the output the model will see.
    output = _combine_output(result.stdout, result.stderr) or "(no output)"

    # Step 3: prepend a failure marker on non-zero exit, so the model
    # can see success/failure at a glance without parsing exit codes.
    if result.returncode != 0:
        return f"[bash exit {result.returncode}] {output}"

    return output




and update the prompt with below


    You have one more tool: `bash`. It executes shell commands in the           
    workspace with full shell interpretation — pipes, redirects, and command
    chaining all work. Use bash for anything the specific tools above don't
    cover: running scripts (python foo.py, node foo.js), invoking system
    utilities (grep, find, curl, wc, sort, awk), installing packages
    (pip install ...), or exploring the environment (ls, pwd, which python).

    Prefer the specific tools when they apply. If the task is to read a
    file, use `read`, not `bash("cat file.md")`. If the task is to commit,
    use `git_commit`, not `bash("git commit ...")`. The specific tools are
    safer, faster, and clearer to trace. Reach for `bash` when the specific
    tools don't cover what you need — which is often, because software work
    is varied.

    Bash commands see the workspace as their working directory. `cd` inside
    a bash command does not persist to the next tool call; each bash
    invocation starts fresh from the workspace root.

    The workspace contains an `AGENTS.md` file — your durable memory across sessions. It is automatically loaded into your context at the start of
    every session. Update it (using the `write` tool) when you learn something worth remembering for future sessions. Good things to write:
    - Project context: what this codebase is, what it does, who uses it
    - Conventions you've observed: code style, libraries, naming patterns
    - Decisions that have been made and the reasoning behind them
    - Gotchas: quirks, non-obvious dependencies, things that have tripped up earlier sessions
    - Active tasks: what's currently being worked on (clear when complete)

    When updating AGENTS.md, preserve the existing structure (the section headings). Add to the relevant section instead of replacing the whole file. If the section starts with a parenthetical hint like "(What is
    this project?)", replace the hint with real content as you fill it in.
