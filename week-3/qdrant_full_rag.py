import os
from dotenv import load_dotenv
from pathlib import Path
import numpy as np
from groq import Groq
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient

from qdrant_client.models import Distance,VectorParams,PointStruct, Filter, FieldCondition, MatchValue, MatchAny, PayloadSchemaType
import json


load_dotenv()

groq_api_key = os.getenv("GROQ_API_KEY")
if not groq_api_key:
    raise ValueError("Groq Api key not found")

QDRANT_URL=os.getenv("QDRANT_ENDPOINT_URL")
QDRANT_CLIENT = QdrantClient(url=QDRANT_URL)
COLLECTION_NAME="qdrant_rag_full"
EMBEDDING_SIZE = 384

# creating collection

if QDRANT_CLIENT.collection_exists(COLLECTION_NAME):
    print(f"Collection with name {COLLECTION_NAME} already exist.\n")
    QDRANT_CLIENT.delete_collection(COLLECTION_NAME)

collection = QDRANT_CLIENT.create_collection(
    collection_name=COLLECTION_NAME,
    vectors_config=VectorParams(size=EMBEDDING_SIZE, distance=Distance.COSINE),
)

# collection details
print("Collection Created: ",collection)
print(f"Vector size: {EMBEDDING_SIZE}")
print("Distance: COSINE")

# creating payload index

QDRANT_CLIENT.create_payload_index(
    collection_name=COLLECTION_NAME,
    field_name="category",
    field_schema=PayloadSchemaType.KEYWORD
)

# loading our knowledge

with open("knowledge.json","r",encoding="utf-8") as f:
    documents = json.load(f)

# create embeding

print("Loading Our Embedding model")

model = SentenceTransformer("all-MiniLM-L6-v2")
print("Embedded Model Ready")

texts = [document["text"] for document in documents]

text_embeddings = model.encode(texts)
print(f"Generated {len(text_embeddings)} embeddings")
print(f"Embedding size: {len(text_embeddings[0])}")

points = []

for i in range(len(documents)):
    point = PointStruct(
        id=i+1,
        vector=text_embeddings[i].tolist(),
        payload={"category": documents[i]["category"], "text": documents[i]["text"]}
    )
    points.append(point)

QDRANT_CLIENT.upsert(
    collection_name=COLLECTION_NAME,
    points= points
)

print(f"Uploaded {len(points)} documents to Qdrant!")

# HNSW searching with filtering

def search_with_filter(query, query_filter=None, top_k=3):


    query_vector = model.encode(query).tolist()


    results = QDRANT_CLIENT.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=top_k,
        with_payload=True,
        query_filter=query_filter,
    ).points


    return results

reimbursement_filter = Filter(
    must=[
        FieldCondition(
            key="category",
            match=MatchValue(value="reimbursement")
        )
    ]
)

query = "How many vacation days do I get?"

results = search_with_filter(query, reimbursement_filter,top_k=3)

print("\nSearch results:")

for result in results:
    print(f"Score: {result.score:.3f}")
    print(result.payload["text"])
    print()


client = Groq(
    api_key=groq_api_key
)

def ask_llm(question, context):

    prompt = f"""
Answer the question using only the information provided below.

Context:
{context}

Question:
{question}

If the answer is not present in the context, say:
"I don't know based on the provided information."
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content




question = "How many vacation days do I get?"

results = search_with_filter(question, top_k=3)
print(results)