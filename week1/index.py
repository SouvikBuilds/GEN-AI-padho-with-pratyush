import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

class Error:
    pass

api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise Error("Api key is not present")


client = Groq(api_key=api_key)

role = input("Enter Your Role(user/assistant/system): ").lower()
content = input("Enter Prompt: ").lower()

response = client.chat.completions.create(
    model = "openai/gpt-oss-120b",
    messages = [
        {
            "role":"system",
            "content":"Your name is Xenith.if anyone asks your name. just tell i am Xenith. and if anyone greets you, just greet them back simply(First tell,then creative greeting). You are a coding agent. don't entertain any other doubt except of coding related.Thank You"
        },
        {
            "role":role,
            "content":content
        }
    ],
    temperature=2,
    max_completion_tokens=2048,
    top_p=1,
    reasoning_effort="medium",
    stream=True,
    stop=None
)

for chunks in response:
    print(chunks.choices[0].delta.content or "",end="")