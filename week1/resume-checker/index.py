import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel
import json

load_dotenv()
api_key = os.getenv("GROQ_API_KEY")
class Error(Exception):
    pass

if not api_key:
    print("Api key not found")
client = Groq(api_key = api_key)

class Ticket(BaseModel):
    name:str
    email:str
    skills:list[str]
    experience:str
    projects:list[str]
    matching:str


system_prompt = '''
    Hey you are an assistant.who is working for a company HR. HR wants to announce a job post of software web development. and HR needs the finest applicant for this job post. so the applicant should have project on this genre. and if there is internship mentioned, you will score higher. so your job is to filter the resumes, based upon this. you have to check the resume file, study the content of resume and give the match in string percentage like (7.5/10). like this, and out put should be in valid JSON format.

    i am giving here an example.

    HR job description:

    {
        "company": "TechNova Solutions",
        "position": "Junior MERN Stack Developer",
        "required_skills": [
            "JavaScript",
            "React.js",
            "Node.js",
            "Express.js",
            "MongoDB",
            "REST APIs",
            "Git"
        ],
        "experience_required": "0-1 years",
        "responsibilities": [
            "Develop responsive web applications",
            "Build and maintain REST APIs",
            "Integrate MongoDB databases",
            "Collaborate with frontend and backend developers"
        ],
        "preferred_skills": [
            "TypeScript",
            "Docker",
            "AWS"
        ]
    }

    candidate resume:

    {
        "name": "Rahul Sharma",
        "email": "rahul.sharma@example.com",
        "skills": [
            "JavaScript",
            "React.js",
            "Node.js",
            "Express.js",
            "MongoDB",
            "HTML",
            "CSS",
            "Git",
            "Python"
        ],
        "experience": "6 months of freelance web development experience.",
        "projects": [
            "E-commerce website using MERN stack with user authentication and product management",
            "Task management application using React.js and Node.js"
        ]
    }

    expected output:
    Hello, I am Xenith. Your Review 😃
    {
        "name": "Rahul Sharma",
        "email": "rahul.sharma@example.com",
        "skills": [
            "JavaScript",
            "React.js",
            "Node.js",
            "Express.js",
            "MongoDB",
            "HTML",
            "CSS",
            "Git",
            "Python"
        ],
        "experience": "6 months of freelance web development experience. Meets the required 0-1 year experience range.",
        "projects": [
            "E-commerce website using MERN stack with authentication and product management.",
            "Task management application using React.js and Node.js."
        ],
        "matching": "Good Match (7.5/10). The candidate satisfies most of the required technical skills and has relevant MERN stack project experience. REST API experience is not explicitly demonstrated in the resume. TypeScript, Docker, and AWS are also missing. The candidate is a reasonable fit for the Junior MERN Stack Developer position."
    }
'''

text = ""
job_requirements = {
    "company": "TechNova Solutions",
    "position": "Junior MERN Stack Developer",

    "required_skills": [
        "JavaScript",
        "React.js",
        "Node.js",
        "Express.js",
        "MongoDB",
        "REST APIs",
        "Git"
    ],

    "preferred_skills": [
        "TypeScript",
        "Docker",
        "AWS"
    ],

    "experience_required": "0-1 years",

    "responsibilities": [
        "Develop responsive web applications",
        "Build and maintain REST APIs",
        "Integrate MongoDB databases",
        "Debug and optimize application performance",
        "Collaborate with frontend and backend developers"
    ],

    "education": "B.Tech/B.E. in Computer Science or related field"
}
with open("resume.txt","r",encoding="utf-8")as file:
    text = file.read()

prompt = f"""
Analyze this candidate's resume against the HR requirements.

HR Requirements:
{job_requirements}

Candidate Resume:
{text}

Return the result in the required Ticket schema.
"""

response_format = {
    "type":"json_object"
}

response = client.chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[
        {
            "role":"system",
            "content":system_prompt
        },
        {
            "role":"user",
            "content": prompt
        }
    ],
    temperature=2,
    max_completion_tokens=2048,
    top_p=1,
    reasoning_effort="medium",
    response_format=response_format
)

result = response.choices[0].message.content
raw_json = result
data_file = json.loads(raw_json)
ticket = Ticket(**data_file)

print("Name: ",ticket.name,"\n")
print("Email: ",ticket.email,"\n")
print("Your Skills are: \n")
for skill in ticket.skills:
    print(skill,end="")
    print("\n")
print("experience: ",ticket.experience,"\n")
print("Your Projects are: \n")
for pro in ticket.projects:
    print(pro,end="")
    print("\n")
print("Your Review: ",ticket.matching)