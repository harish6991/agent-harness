import os
from openai import OpenAI
from dotenv import load_dotenv
from datetime import datetime
import json
from harness.tools import registry
from harness.memory import load_agents_md;

load_dotenv()
if os.getenv("KIMI_API_KEY"):
    MODEL = "kimi-k3.1-pro"
    EXTRA_BODY = {"thinking": {"type": "disabled"}}
    client = OpenAI(api_key=os.getenv("KIMI_API_KEY"),base_url=os.getenv("KIMI_BASE_URL"))
else:
    MODEL = "gpt-4o-mini"
    EXTRA_BODY = {}
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

SYSTEM_PROMPT = """
    You are a coding assistant running in a terminal, helping a developer with software engineering tasks.

    Be concise. Prefer short, direct answers over long ones. When the user asks for code, return the code with minimal explanation unless they ask for more.

    When returning code, use fenced code blocks and specify the language.

    You have access to five filesystem tools — read, write, list, mkdir, delete — operating on a workspace directory. Use them whenever a task involves reading, modifying, or organizing files. Paths are relative to
    the workspace root. Prefer reading and writing real files over describing them in conversation.

    You also have six git tools — git_status, git_diff, git_log, git_commit, git_checkout, git_branch — for versioning your work. The workspace is
    already initialized as a git repo. Use git to:
    - Commit frequently. Small, focused commits are easier to roll back.
    - Commit before doing anything risky (large rewrites, deleting files, restructuring). A commit before the risky step gives you a recovery point.
    - Write meaningful commit messages — describe what changed and why, in the present tense (e.g., "add user authentication module").
    - Branch experiments. When trying an alternative approach, create a branch first so the main line of work stays intact.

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
"""



def run():

    agent_md = load_agents_md()

    messages =[
            {"role":"system","content":SYSTEM_PROMPT},
            {"role":"system","content":agent_md}
            ];


    print("Agent Ready type quit or exit or ctr+c to exit")
    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue

        if user_input.lower() in ["quit", "exit"]:
            print("Goodbye!")
            break

        messages.append({"role": "user", "content": user_input})
        response = client.chat.completions.create(model=MODEL,messages=messages,extra_body=EXTRA_BODY,tools=registry.get_schemas())
        message  = response.choices[0].message

        while message.tool_calls:
            messages.append(message)

            for call in message.tool_calls:
                arguments = json.loads(call.function.arguments)
                result = registry.dispatch(call.function.name, arguments)
                messages.append({"role": "tool", "tool_call_id": call.id, "content": result,})

            response = client.chat.completions.create(model=MODEL, messages=messages, tools=registry.get_schemas(),)
            message = response.choices[0].message


        assistant_text = message.content or ""

        if assistant_text:
            messages.append({"role": "assistant", "content": assistant_text})

        print(f"\nagent > {assistant_text}\n")




if __name__ == "__main__":
    run()
