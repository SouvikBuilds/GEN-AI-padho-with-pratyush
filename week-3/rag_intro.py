import os
from pathlib import Path
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

client = Groq(
    api_key = api_key
)

knowledge_base = {
    "age":"Souvik's age is 20 years.",
    "networth":"Souvik's net worth is 20000"
}

def retrieve(question):
    question = question.lower().strip()
    if "age" in question:
        return knowledge_base["age"]
    elif "networth" in question:
        return knowledge_base["networth"]
    else:
        return None

def ask_llm(question):
    context = retrieve(question)
    sys_prompt = f"Hey answer in one line only. and only answer from the context you are being provided. don't hallucinate. context: {context}"
    model="openai/gpt-oss-120b"

    messages = [
        {
            "role":"system",
            "content":sys_prompt
        },
        {
            "role":"user",
            "content":question
        }
    ]

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.8

    )

    answer = response.choices[0].message.content
    return answer


print(ask_llm("How old is Souvik"))
