
import os
import json

from dotenv import load_dotenv
from pydantic import BaseModel, ValidationError
from groq import Groq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("No API key found")

client = Groq(api_key=api_key)


class Ticket(BaseModel):
    name: str
    email: str
    issue: str


text = """
Hey i am Souvik. Yesterday i bought a samsung galaxy s25 ultra.
The battery backup is less than mentioned.
I am from Asansol.
I also broke up yesterday with my gf Sumedha.
My email address is abcd@gmail.com.
"""


response = client.chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[
        {
            "role": "system",
            "content": """
            You are a customer support ticket extraction assistant.

            Extract the customer's name, email and product-related issue.

            Ignore unrelated personal information.

            If a field is unavailable, return an empty string.
            Return valid JSON only.
            """
        },
        {
            "role": "user",
            "content": text
        }
    ],
    response_format={"type": "json_object"},
    temperature=2,
    max_completion_tokens=2048
)

result = response.choices[0].message.content
raw_json = result
data_file = json.loads(raw_json)
ticket = Ticket(**data_file)

print("Name: ",ticket.name)
print("Email: ",ticket.email)
print("Issue: ",ticket.issue)

# try:
#     ticket = Ticket.model_validate_json(result)
#     print(ticket.model_dump())

# except ValidationError as e:
#     print("Validation failed:", e)

print("Thank You")
