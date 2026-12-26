1. Tool Registry
--- Holds tool Implementations
--- Generates OpenAI Tool Schemas
--- Dispatches Tools

2. FileSystem Tools
--- Workspace Scoping
--- FileSystem Tools

3. Harness Integration
--- Tool-aware loop
--- System Prompt Update


inside harenss tools then registry.py

```text
project/
│
├── harness/
|   ├──tools/
         ├── __init__.py    
|        ├──registry.py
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
