| Behavior | What git operation(s) | Tools we'll register |
| --- | --- | --- |
| Commit | Save current state as a discrete checkpoint | `git_status`, `git_diff`, `git_commit` |
| Rollback | Return to a prior committed state | `git_log`, `git_checkout` |
| Branching | Try something experimental without affecting main | `git_branch`, `git_checkout` |

- This produces 6 tools in total
- Tools we are not adding
  - `git push`, `git pull`, `git fetch`: Not adding any remote operations for now
  - `git merge`: Difficult to handle through a tool interface
  - `git stash`, `git rebase`: Involves interacting with the user
  - These operations can be added later if a real need appears.
```[cite: 1, 2, 3]
<!-- add the git and the terminal and and ask to commit the change and show logs -->

```text
project/
│
├── harness/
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

# after the code we will be importing the git to __init__.py
# update the system prompt
# and our system cannot do multiple tool calls
