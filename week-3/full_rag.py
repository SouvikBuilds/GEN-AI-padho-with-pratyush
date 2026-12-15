import os
from groq import Groq
from pathlib import Path
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
import numpy as np

load_dotenv()

def cosine_similarity(a,b):
    return np.dot(a,b)/(np.linalg.norm(a)*np.linalg.norm(b))

model = SentenceTransformer("all-MiniLM-L6-v2")

api_key = os.getenv("GROQ_API_KEY")
groq_model = "openai/gpt-oss-120b"
if not api_key:
    raise ValueError("Api key not found")

client = Groq(api_key=api_key)

documents = [
    "Employees get 24 days of paid leave per year.",
    "Employees work from the office on Tuesday,Wednesday and Thrusday.",
    "Monday and Friday are optional Work From Home Days.",
    "Employees Recieve ₹3000 per month for GYM.",
    "Employees Can get ₹2000 per month for home internet.",
    "Employees have a 90 days notice period."
]

document_embeddings = model.encode(documents)
query = "How much vacation an employee can get?"


question_embedding = model.encode(query)

def retrieve(qembedding):
    scores=[]
    for i,document in enumerate(document_embeddings):
        similarity = cosine_similarity(qembedding,document)
        scores.append({similarity,documents[i]})
    scores.sort(reverse=True)
    return scores[0]


score,context = retrieve(question_embedding)

def ask_llm(question):
    sys_prompt = f"Hey answer in one line only. and only answer from the context you are being provided. don't hallucinate. context: {context}"
    model=groq_model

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


response = ask_llm(query)
print(response)