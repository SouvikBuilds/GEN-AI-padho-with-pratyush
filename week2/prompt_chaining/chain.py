import os
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq
from time import sleep

load_dotenv()
api_key = os.getenv("GROQ_API_KEY")
model = "openai/gpt-oss-120b"

class Error(Exception):
    pass

if not api_key:
    raise Error("Api Key not found")


client = Groq(api_key=api_key)




JD = """
Hey, I am Launching a Backend Developer JOB in my startup Technova.we need a backend developer who can build scalable, workbale backend services.

required skills:
1. strong Javascript and Python knowledge
2. Learned Framework like Express.js / FastApi
3. Database understanding: MongoDB, MySQL, Postgress
4. Deployment understanding
5. REST APIS understanding
6. AWS
7. 2+ years of experience
8. Basic Understanding of git and github
"""


RESUME = """
Name: Souvik Chatterjee
Email: csouvik2006@gmail.com
Contact No: +91 8392006908
Github: https://github.com/SouvikBuilds

Skills: HTML, CSS, JS, React JS, FastAPI, Python, Mongo DB, Express JS
Projects:
1. Title: Full stack E-Commerce Website: Shopify
    Description: it is built with React JS, Express JS, Database used is Mongo DB. Hosted on Vercel. Backend Deployed on Render.

2. Title: Full Stack text to image generation Website: Imagify
   Description: it is built with React JS, Express JS, Database used is Mongo DB. Hosted on Vercel. Backend Deployed on Render.

Experience: 3 years
"""

def ask_llm(sys_prompt,user_prompt):
    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role":"system",
                "content":sys_prompt
            },
            {
                
                "role":"user",
                "content":user_prompt
            }
        ],
        temperature=2,

    )

    answer = response.choices[0].message.content
    return answer

def step_1_skill_extract(RESUME):
    print("Step 1 \n")
    system_prompt= """
        You are an expert ai assitant of HR. who will recieve the resume of applicant. read it carefully. and extract skills of user.In Output the skills will be seperated by comma. like i am giving an example.

        RESUME:

        Name: Souvik Chatterjee
    Email: csouvik2006@gmail.com
    Contact No: +91 8392006908
    Github: https://github.com/SouvikBuilds

    Skills: HTML, CSS, JS, React JS, FastAPI, Python, Mongo DB, Express JS
    Projects:
    1. Title: Full stack E-Commerce Website: Shopify
        Description: it is built with React JS, Express JS, Database used is Mongo DB. Hosted on Vercel. Backend Deployed on Render.

    2. Title: Full Stack text to image generation Website: Imagify
    Description: it is built with React JS, Express JS, Database used is Mongo DB. Hosted on Vercel. Backend Deployed on Render.

    Experience: 3 years

    Output:

    Skills: HTML, CSS, JS, React JS, FastAPI, Python, Mongo DB, Express JS
    skills used in project: React JS, Express JS, Mongo DB, deployment

    """

    user_prompt = f"""
    Hey you are an expert ai assistant of HR. just read the resume {RESUME} of the applicant. avoid all the unnecessary datas, and extract the skills
"""

    return ask_llm(system_prompt,user_prompt)


def step_2_extract_JD(JD):
    print("Step 2 \n")
    system_prompt= f"""
        You are an expert ai assitant of HR. who will recieve the JD of . read it carefully. and extract skills of user.In Output the skills will be seperated by comma. like i am giving an example.

        JD:

        Hey, I am Launching a Backend Developer JOB in my startup Technova.we need a backend developer who can build scalable, workbale backend services.

        required skills:
        1. strong Javascript and Python knowledge
        2. Learned Framework like Express.js / FastApi
        3. Database understanding: MongoDB, MySQL, Postgress
        4. Deployment understanding
        5. REST APIS understanding
        6. AWS
        7. 2+ years of experience
        8. Basic Understanding of git and github

        Output: JS, python,Express.js/FastApi,MongoDB,MySQL,Postgress,Deployment,AWS
    """

    user_prompt = f"""
    Hey you are an expert ai assistant of HR. HR is uploading her job description {JD}. read it carefully and extract the skills mentioned.
"""

    return ask_llm(system_prompt,user_prompt)
    

def step_3_match_skills(candiate,jd):
    print("step3")
    system_prompt="""
    You are a professional HR assistant. compare the skills of candidate and the skills required in the JD and produce a final score between
    1 and 100. also produce a short verdict whther the candidate is a good fit for the role.
    """
    user_prompt=f"""
    Compare and matc h the skills
    JD:
    {jd}
    Candidate:
    {candidate}
    """
    return ask_llm(system_prompt, user_prompt)


candidate = step_1_skill_extract(RESUME)
print(candidate)
sleep(2)

jd = step_2_extract_JD(JD)
print(jd)

sleep(2)

score = step_3_match_skills(candidate,jd)
print("Score: ",score)
