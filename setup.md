# 1. We Must Improve the Loop

We are building a **stateful loop**.

### Step 1: Set Up the Virtual Environment

Create and activate the virtual environment.

### Step 2: Create `requirements.txt`

Add the following two basic dependencies:

```txt
openai>=1.50.0
python-dotenv==1.0.0
```

### Step 3: Create `.env.example`

Add the following placeholder:

```env
OPENAI_API_KEY=sk-your-key-goes-here
```

### Step 4: Create `.gitignore`

Make sure to exclude the following:

- `.venv/`
- `.env`
- `__pycache__/`
- `*.pyc`

### Project Structure

```text
project/
│
├── harness/
│   ├── __init__.py
│   └── agent.py
├── notes
    ├──system_prompt.md
    └──kimi-option.md
├── smoke.py
├── README.md
├── requirements.txt
├── .gitignore
├── .env
└── .env.example
```

### Step 5: Test the OpenAI SDK

In `smoke.py`, write a simple test to verify that the OpenAI SDK is working correctly and that we can successfully receive a response from the API.

---

# Writing the Bare Conversation Loop(Inside the agent.py)

### Step 1: Import Dependencies

- Import `os`.
- Import the OpenAI SDK.
- Import `load_dotenv` from `python-dotenv`.
- Load environment variables using `load_dotenv()`

### Step 2: Initialize the OpenAI Client

- Set the model name to `gpt-4o-mini`.
- Create the OpenAI client using the API key loaded from the environment.

### Step 3: Create the `run()` Function

The `run()` function will run the agent's conversation loop until the user decides to quit.

**Conversation history:**

This is the entire memory of the agent during the current session.

- Every user message will be appended to the conversation history.
- The complete conversation history will be sent to the model on every turn.
- The assistant's response will also be appended to the conversation history.

### Step 4: Implement the Conversation Loop

  1. Initialize an empty messages list to maintain conversation history.
  2. Start an infinite while loop.
  3. Get input from the user using `input()` and remove leading and trailing whitespace using `.strip()`.

  **Handle user input:**

  4. Check whether the user entered `quit` or `exit`.
     - Print a goodbye message.
     - Break out of the loop.
  5. If the input is empty, skip the current iteration using `continue`.

  **Append the user message:**

  6. Append the user's input to the conversation history with:
     - Role: `user`
     - Content: user's input.

  **Send the conversation to the model:**

  7. Call the OpenAI Chat Completions API using:
     - Model: `MODEL`
     - Messages: complete conversation history.

  **Extract the assistant response:**

  8. Extract the assistant's reply from the first response choice.

  **Update conversation history:**

  9. Append the assistant's response to the conversation history with:
     - Role: `assistant`
     - Content: assistant's reply.

  **Display the response:**

  10. Print the assistant's reply to the terminal.

  ### Step 5: Add the Entry Point

  At the bottom of `agent.py`, add the Python main-entry-point check.

  - Check whether the file is being executed directly.
  - If it is, call `run()`.

#######(We can use kimi model)######
<!-- k2.6 support thinking and non thinking mode -->
EXTRA_BODY = {"thinking":{"type":"disabled"}}
if no kimi then switch to open ai

and add the system prompt you are the coding agent etc
