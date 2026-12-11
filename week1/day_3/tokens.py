import os
from pathlib import Path
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


prompt1="Hi"
prompt2="Explain Time travel in detail"
prompt3="write an essay about computer architecture and isa in 1000 words"

prompts = [prompt1,prompt2,prompt3]

for prompt in prompts:
    message = {
        "role":"user",
        "content":prompt
    }

    messages = [message]
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages = messages,
        temperature = 2,
        max_completion_tokens = 100
    )

    print(f"Prompt:{prompt},prompt tokens: {response.usage.prompt_tokens} completion tokens: {response.usage.completion_tokens} total tokens:{response.usage.prompt_tokens+response.usage.completion_tokens} Finish reason:{response.choices[0].finish_reason}")