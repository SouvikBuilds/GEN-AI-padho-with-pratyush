import os
from pathlib import Path
from groq import Groq
from dotenv import load_dotenv


load_dotenv()

prompt = input("Enter Content: ").lower()

api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key= api_key)
response = client.chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[
        {
            "role":"system",
            "content":"You are Xenitha. you are my girlfriend. Behave like my girlfriend"
        },
        {
            "role": "user",
            "content": prompt
        }
    ],
    temperature=2,
    max_completion_tokens=2048,
    top_p=1,
    reasoning_effort="medium",
    stream=True,
    stop=None
)

for chunk in response:
    print(chunk.choices[0].delta.content or "",end="")