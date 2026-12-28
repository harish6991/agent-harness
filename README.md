# Agent Harness

A small, stateful coding agent that runs in your terminal. It keeps a conversation loop open, calls an LLM with tool schemas, executes the model's tool calls locally, and remembers what it learned between sessions in `workspace/AGENTS.md`.

Built on the OpenAI SDK, `python-dotenv`, and Pydantic (a dependency of the SDK, used here to generate tool schemas) — the tool registry, filesystem sandbox, git tools, and memory layer are all hand-rolled in `harness/`.

## Features

- **Conversation loop** — full message history is replayed on every turn, and the loop keeps going until the model stops calling tools.
- **Tool calling** — tools are plain Python functions registered with a `@tool` decorator; JSON schemas are generated from type hints via Pydantic.
- **Workspace sandbox** — every filesystem and git operation is scoped to `./workspace`. Path traversal (`../`) raises `ValueError` and never reaches the host filesystem.
- **Git tools** — status, diff, log, commit, checkout, and branch. The workspace is auto-`git init`-ed on first use (branch `main`, identity `agent <agent@harness.local>`), so rollbacks work out of the box.
- **Cross-session memory** — `workspace/AGENTS.md` is created from a template if missing and injected as a second system message at session start. The agent updates it with its own `write` tool.
- **Two providers** — uses Kimi (`kimi-k3.1-pro`, thinking disabled) when `KIMI_API_KEY` is set, otherwise falls back to OpenAI `gpt-4o-mini`.

## Project Structure

```text
agent-harness/
├── harness/
│   ├── __init__.py
│   ├── agent.py              # Conversation loop, system prompt, provider selection
│   ├── memory/
│   │   ├── __init__.py
│   │   └── agents_md.py      # AGENTS.md template + load_agents_md()
│   └── tools/
│       ├── __init__.py       # Imports registry, filesystem, git (registers all tools)
│       ├── registry.py       # Tool dataclass, ToolRegistry, @tool decorator
│       ├── filesystem.py     # read, write, list, mkdir, delete + workspace scoping
│       └── git.py            # git_status, git_diff, git_log, git_commit, git_checkout, git_branch
├── tests/
│   ├── test_registry.py
│   ├── test_filesystem.py
│   └── test_git.py
├── workspace/                # Agent's sandbox (gitignored) — AGENTS.md, files, its own .git
├── notes/                    # Design notes and system-prompt drafts
├── logs/                     # Saved conversation transcripts (gitignored)
├── smoke.py                  # One-shot API connectivity check
├── setup.md                  # Step-by-step build notes
├── requirements.txt
├── pytest.ini
├── .env.example
└── .gitignore
```

## Requirements

- Python 3.10+
- `git` available on your `PATH`
- An API key for either OpenAI or Kimi (Moonshot)

## Setup

```bash
# 1. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure credentials
cp .env.example .env
# then edit .env and fill in your key(s)
```

`.env` supports these variables:

| Variable         | Required                 | Purpose                                                    |
| ---------------- | ------------------------ | ---------------------------------------------------------- |
| `OPENAI_API_KEY` | Yes, unless Kimi is set  | Used with the default `gpt-4o-mini` model                   |
| `KIMI_API_KEY`   | Optional                 | If present, the harness switches to Kimi instead of OpenAI  |
| `KIMI_BASE_URL`  | With `KIMI_API_KEY`      | e.g. `https://api.moonshot.ai/v1`                           |

`harness/agent.py` loads these with `load_dotenv()` and picks the provider at import time. To switch providers, comment/uncomment `KIMI_API_KEY` in `.env`.

### Verify your key

```bash
python smoke.py
```

This sends a single request to `gpt-4o-mini` and prints `SUCCESS: OpenAI API is working.` (or the error, if the request fails).

## Run the Agent

> Run it as a module from the repo root, not as `python harness/agent.py` — the package imports need the repo root on `sys.path`.

```bash
python -m harness.agent
```

```text
Agent Ready type quit or exit or ctr+c to exit
You: list the files in the workspace
agent > ...
```

Type `quit` or `exit` (or press `Ctrl+C`) to leave. Empty input is skipped.

### Example session

```text
You: create notes/plan.md with a 3-step plan for adding a --verbose flag
   -> write(path="notes/plan.md", content="...")
agent > Wrote the plan to notes/plan.md.

You: commit that as "docs: add verbose flag plan"
   -> git_status()
   -> git_commit(message="docs: add verbose flag plan")
agent > Committed as a1b2c3d.
```

## Tools

All tools are scoped to `./workspace` and return plain strings, so the model can read the result and decide what to do next (errors are returned as text, not raised).

### Filesystem (`harness/tools/filesystem.py`)

| Tool                     | Description                                                                    |
| ------------------------ | ------------------------------------------------------------------------------ |
| `read(path)`             | Read a file's text contents                                                    |
| `write(path, content)`   | Create or overwrite a file, creating parent directories as needed              |
| `list(path=".")`         | List entries at a path; directories are suffixed with `/`                      |
| `mkdir(path)`            | Create a directory, including parents; no error if it already exists           |
| `delete(path)`           | Delete a file; refuses to delete directories                                   |

Paths are resolved with `_resolve_path()`; anything that resolves outside the workspace raises `ValueError: path escapes workspace: ...`.

### Git (`harness/tools/git.py`)

| Tool                   | Description                                                                  |
| ---------------------- | ---------------------------------------------------------------------------- |
| `git_status()`         | `git status --short`                                                         |
| `git_diff(path="")`    | Unstaged changes, optionally limited to one path                             |
| `git_log(limit=10)`    | Recent commits, `--oneline`                                                  |
| `git_commit(message)`  | `git add -A` then commit with the message                                    |
| `git_checkout(ref)`    | Switch to a commit (rollback) or branch                                      |
| `git_branch(name="")`  | List branches when called empty, otherwise create a branch — does not switch |

Git runs with `cwd=WORKSPACE` hard-coded, argument-list form (no shell, so no injection), and a 10-second timeout. Non-zero exit codes come back as `[git exit N] <output>` rather than raising.

## How It Works

1. **Session start** — `run()` builds the message list with two system messages: the fixed `SYSTEM_PROMPT` (coding-assistant behaviour plus instructions for maintaining `AGENTS.md`) and the current contents of `workspace/AGENTS.md`.
2. **User turn** — your input is appended as a `user` message and sent to the model along with `registry.get_schemas()`.
3. **Tool loop** — while the response message has `tool_calls`, each call is appended to the history, dispatched via `registry.dispatch(name, arguments)`, and the result appended as a `tool` message with the matching `tool_call_id`. The model is then called again until it replies with plain text.
4. **Reply** — the assistant's text is appended to the history and printed as `agent > ...`.

### Adding a tool

```python
# harness/tools/mytool.py
from harness.tools.registry import tool

@tool
def count_lines(path: str) -> str:
    """Count the number of lines in a workspace file."""
    ...
```

The decorator takes the name from the function, the description from the docstring, and builds the parameter schema from the type hints with Pydantic. Import the module from `harness/tools/__init__.py` so it registers at startup — no changes are needed in `agent.py`.

## Workspace and Memory

`workspace/` is created on first import of `harness.tools`, and it is also its own git repository (`workspace/.git`). Both the folder and its repo are gitignored, so nothing the agent writes lands in this repo's history.

`workspace/AGENTS.md` is the agent's durable memory. Sections: Project context, Conventions, Decisions, Gotchas, Active tasks. Delete the file to reset memory — it is recreated from the template on the next session.

## Testing

```bash
pytest            # or: python -m pytest
```

`pytest.ini` sets `pythonpath = .` and `testpaths = tests`, so plain `pytest` works from the repo root. The suite covers the tool registry (registration, schema generation, dispatch, error handling, the `@tool` decorator), filesystem tools against a `tmp_path` workspace, and git tools against a throwaway `git init` repo.

## Notes and Limitations

- Every session starts with an empty conversation history; only `AGENTS.md` persists between runs.
- `extra_body` (used to disable Kimi's thinking mode) is passed on the first request of a turn; follow-up requests inside the tool loop are sent without it.
- There is no streaming, command history, or transcript writing — the files in `logs/` are not produced by the current code.
- `delete` is file-only by design; removing directories is not exposed to the model.
- Conversation history grows unbounded within a session and is never truncated.

