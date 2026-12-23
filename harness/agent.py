import os
from openai import OpenAI
from dotenv import load_dotenv
from datetime import datetime
import json

load_dotenv()
if os.getenv("KIMI_API_KEY"):
    MODEL = "kimi-k3.1-pro"
    EXTRA_BODY = {"thinking": {"type": "disabled"}}
    client = OpenAI(api_key=os.getenv("KIMI_API_KEY"),base_url=os.getenv("KIMI_BASE_URL"))
else:
    MODEL = "gpt-4o-mini"
    EXTRA_BODY = {}
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

SYSTEM_PROMPT = """You are a coding assistant running in a terminal, helping a developer with software engineering tasks.
Be concise. Prefer short, direct answers over long ones. When the user asks for code, return the code with minimal explanation unless they ask for more.
When returning code, use fenced code blocks and specify the language.You do not currently have access to any tools — you cannot read files, run commands, or modify anything on the user's system. If the user asks you to do something that would require a tool, say so plainly and suggest the command or steps they can run themselves."""

def run():
    messages =[{"role":"system","content":SYSTEM_PROMPT}];
    print("Agent Ready type quit or exit or ctr+c to exit")
    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue

        if user_input.lower() in ["quit", "exit"]:
            filename = f"logs/conversation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

            with open(filename, "w") as file:
                json.dump(messages, file, indent=4)

            print(f"Conversation saved to {filename}")
            print("Goodbye!")
            break

        messages.append({"role": "user", "content": user_input})
        response = client.chat.completions.create(model=MODEL,messages=messages,extra_body=EXTRA_BODY,)
        assistant_reply = response.choices[0].message.content
        messages.append({"role": "assistant", "content": assistant_reply})

        print("Agent:", assistant_reply)



if __name__ == "__main__":
    run()
