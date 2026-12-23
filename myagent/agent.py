import os
from pathlib import Path
from groq import Groq
from dotenv import load_dotenv
import json
from tavily import TavilyClient


load_dotenv()

# set up

groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


# writting the tools

# tool 1

def web_search(query:str)->str:
    """Search the internet for relevant and updated information for any query"""

    try:
        response = tavily_client.search(
            query = query,
            search_depth="basic",
            max_results=3
        )

        results = []

        for res in response["results"]:
            results.append(
                f"Title: {res['title']}\n"
                f"URL: {res['url']}\n"
                f"Content: {res['content']}"
            )


        return "\n\n".join(results)
    
    except Exception as e:
        return f"Search failed: {e}"


# tool 2 -> calculator

def calculator(expression:str)->str:
    """Perform a mathematical response"""


    try:
        result = eval(
            expression,
            {"__builtins__": {}},
            {}
        )
        return str(result)
    except Exception as e:
        return f"Calculation failed.Error:{e}"


# register tools

all_tools = {
    "web_search":web_search,
    "calculator":calculator
}


# define tools(tools definations)

tools = [
    {
        "type":"function",
        "function":{
            "name":"web_search",
            "description":(
                "Search the web for current information, "
                "news, recent events, prices, statistics, "
                "or facts that may have changed."
            ),

            "parameters":{
                "type":"object",
                "properties": {  
                    "query": {
                        "type": "string",  
                        "description": (
                            "A specific and concise "
                            "web search query."
                        )
                    }
                },

                "required": ["query"]
            }
        }
    },
    {
        "type":"function",
        "function":{
            "name":"calculator",
            "description":(
                "Perform mathematical calculations "
                "such as percentages, multiplication, "
                "division, or arithmetic."
            ),
            "parameters":{
                "type": "object",

                "properties": {
                    "expression": {
                        "type": "string",
                        "description": (
                            "A mathematical expression "
                            "such as '2500 * 0.15'."
                        )
                    }
                },

                "required": ["expression"]
            }
        }
    }
]

# agent instructions

system_prompt= """
You are a research assistant.

Rules:
1. web search for current affairs or changing information.
2. for any mathematical expression or question, use the tool calculator.
3. you can use the tools multiple times.
4. identify on your own , what tool should be used when.
5. when you have enough information, then only give the answer to the user.
6. include the source urls and necessary sources in the answer.

"""
# agent loop

def run_agent(question: str, max_iteration: int = 5):

    messages = [
        {
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": question
        }
    ]

    for i in range(max_iteration):

        print(f"\n---- Iteration {i + 1} ----\n")

        response = groq_client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=messages,
            temperature=0.3,
            tools=tools,
            tool_choice="auto"
        )

        message = response.choices[0].message

        messages.append(
            message.model_dump(exclude_none=True)
        )

        # No tool calls means final answer
        if not message.tool_calls:
            print("\nFINAL ANSWER:")
            print(message.content)

            return message.content

        print(
            f"LLM requested {len(message.tool_calls)} tools"
        )

        for tool_call in message.tool_calls:

            tool_name = tool_call.function.name

            try:
                arguments = json.loads(
                    tool_call.function.arguments
                )

                print(f"Tool: {tool_name}")
                print(f"Arguments: {arguments}")

                if tool_name not in all_tools:
                    result = f"Unknown tool: {tool_name}"
                else:
                    result = all_tools[tool_name](**arguments)

            except Exception as e:
                result = f"Tool execution failed: {e}"

            print("Tool result received.")

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result)
            })

    # Out of iterations: answer from what was gathered. This is a fresh
    # request without tools, so the model can't ask for another search.
    print("\nMaximum iterations reached. Answering with what was found.")

    gathered = "\n\n".join(
        m["content"] for m in messages if m["role"] == "tool"
    )

    response = groq_client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": (
                    "Answer the question using only the tool results "
                    "provided. Include source urls, ignore unrelated "
                    "results, and say what could not be confirmed."
                )
            },
            {
                "role": "user",
                "content": f"Question: {question}\n\nTool results:\n{gathered}"
            }
        ],
        temperature=0.3
    )

    answer = response.choices[0].message.content

    print("\nFINAL ANSWER:")
    print(answer)

    return answer


if __name__ == "__main__":

    print("=" * 60)
    print("AI RESEARCH AGENT")
    print("=" * 60)

    question = input("\nAsk me anything: ")

    run_agent(question)