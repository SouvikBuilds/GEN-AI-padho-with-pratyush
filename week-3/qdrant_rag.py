import os
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from pathlib import Path
from dotenv import load_dotenv
from sentence_transformers import SentenceTransformer
import numpy as np
from groq import Groq

load_dotenv()

groq_api_key = os.getenv("GROQ_API_KEY")
if not groq_api_key:
    raise ValueError("No Groq Api key Found")

qdrant_url = os.getenv("QDRANT_ENDPOINT_URL")

groq_model = "openai/gpt-oss-120b"

client = QdrantClient(url=qdrant_url)

print("Connected to qdrant database.")

COLLECTION_NAME="knowledge"
EMBEDDING_SIZE=384


if client.collection_exists(COLLECTION_NAME):
    print(f"Collection with name {COLLECTION_NAME} already exists.\n")
    client.delete_collection(collection_name=COLLECTION_NAME)

client.create_collection(
    collection_name=COLLECTION_NAME,
    vectors_config=VectorParams(size=EMBEDDING_SIZE, distance=Distance.COSINE)
)

print(f"Created collection: {COLLECTION_NAME}")
print(f"Vector size: {EMBEDDING_SIZE}")
print("Distance: COSINE")

with open("knowledge.txt","r",encoding="utf-8") as f:
    documents = [
        line.strip() for line in f if line.strip()
    ]

print(f"Loaded {len(documents)} documents")

print("Loading Embedding model: \n")

model = SentenceTransformer("all-MiniLM-L6-v2")

print("Embedding model ready.\n")

documents_embedding = model.encode(documents)

print(f"Generated {len(documents_embedding)} embeddings")
print(f"Embedding size: {len(documents_embedding[0])}")

points = []

for i,document in enumerate(documents_embedding):
    point = PointStruct(
        id = i+1,
        vector=document.tolist(),
        payload={
            "text":documents[i]
        }
    )

    points.append(point)


client.upsert(
    collection_name=COLLECTION_NAME,
    points=points
)

print(f"Uploaded {len(points)} documents to Qdrant!")

def search(query,top_k=3):
    query_vector = model.encode(query).tolist()


    result = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=top_k,
        with_payload=True
    ).points

    return result

query = "How many vacation days do I get?"

results = search(query, top_k=3)

print("\nSearch results:")

for result in results:
    print(f"Score: {result.score:.3f}")
    print(result.payload["text"])
    print()

groq_client = Groq(api_key = groq_api_key)

def ask_llm(question,context):
    prompt = f"""
Answer the question using only the information provided below.

Context:
{context}

Question:
{question}

If the answer is not present in the context, say:
"I don't know based on the provided information."
"""

    response = groq_client.chat.completions.create(
        model=groq_model,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content


question = "How many vacation days do I get?"

results = search(question, top_k=3)


context = "\n".join(
    result.payload["text"]
    for result in results
)


answer = ask_llm(question, context)


print("\nFinal Answer:")
print(answer)