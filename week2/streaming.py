from groq import Groq
import os
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()
api_key = os.getenv("GROQ_API_KEY")


client = Groq(api_key=api_key)
completion = client.chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[
      {
        "role": "user",
        "content": "What is LLM"
      }
    ],
    temperature=1,
    max_completion_tokens=2048,
    top_p=1,
    reasoning_effort="medium",
    stream=True,
    stop=None
)

for chunk in completion:
    print(chunk.choices[0].delta.content or "", end="")
