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

# Code as a Meta Tool

A meta tool allows an agent to construct, combine, and execute operations dynamically at runtime instead of relying on predefined tools for every task.

### Advantages of Code Execution

1. **Universality:** Supports multiple programming languages such as Python, JavaScript, Java, and Go.
2. **System Tool Access:** Allows agents to interact with installed system utilities, CLI tools, and other programs.
3. **Interpreter Access:** Provides access to language runtimes and interpreters.
4. **Composability:** Combines multiple operations into a single program using functions, loops, conditions, and data processing.
5. **Model Fluency:** LLMs are naturally good at generating and understanding code, making programming languages a natural interface for interacting with the execution environment.

### Why Bash?

Bash is useful because it provides:

- **Universality:** Access to many system utilities and command-line tools.
- **System Tool Installation:** Ability to install and use available system packages and tools, subject to permissions.
- **Language Access:** Ability to invoke Python, Node.js, Java, and other language interpreters.
- **Composability:** Combine commands, pipe outputs, chain operations, and automate workflows.
- **Model Fluency:** LLMs are highly familiar with shell commands and can generate them naturally.

**Core Idea:** Code execution provides a general-purpose interface through which an agent can dynamically create and compose operations, reducing the need for many specific, predefined tools.


# Runtime Tool-Synthesis

> How many times is 'Linus' mentioned across all our notes files?

1. `list("notes/")` to see the notes files
2. `read("notes/git_origins.md")` - get contents
3. Count occurrences of "Linus" by scanning the string in its head
4. `read("notes/design-goals.md")` - get contents
5. Count occurrences again
6. `read("notes/dominance.md")` - get contents
7. Count occurrences again
