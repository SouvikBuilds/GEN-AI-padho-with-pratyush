import os
from groq import Groq
from pathlib import Path
from dotenv import load_dotenv
import numpy as np
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

text = "machine learning is fun"

embedding = model.encode(text)

def cosine_similarity(a,b):
    return np.dot(a,b)/(np.linalg.norm(a)*np.linalg.norm(b))

t1 = "Souvik's age is 25 years."
t2 = "Souvik is 25 years old."

v1 = model.encode(t1)
v2 = model.encode(t2)

response = cosine_similarity(v1,v2)
print(response)