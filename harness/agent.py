import os
from openai import OpenAI
from dotenv import load_dotenv
from datetime import datetime
import json
from harness.tools import registry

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
"""



def run():
    messages =[{"role":"system","content":SYSTEM_PROMPT}];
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
