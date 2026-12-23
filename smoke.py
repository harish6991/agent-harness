import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

def main():
    try:
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "user", "content": "Reply with exactly: API is working!"}
            ],
            max_tokens=20,
        )

        print("SUCCESS: OpenAI API is working.")
        print("Response:", response.choices[0].message.content)

    except Exception as e:
        print("FAILED: OpenAI API test unsuccessful.")
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
