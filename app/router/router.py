import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

os.environ["GOOGLE_API_KEY"] = os.getenv("gemini")

def get_llm():
    api_key = os.getenv("gemini")

    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0,
        google_api_key=api_key
    )


def route_query(user_query: str) -> str:
    """
    Decide whether the query requires:
    - RAG (policy questions)
    - SQL (employee database questions)
    """

    prompt = f"""
You are a routing assistant.

We have two tools:

1) RAG Tool
   - Used for company policies
   - Remote work
   - Travel policy
   - Security rules
   - Ethics guidelines

2) SQL Tool
   - Used for employee database queries
   - Salary
   - Leave balance
   - Department
   - Employee names

Analyze the user query and return ONLY one word:

- "rag"
- "sql"

User Query:
{user_query}
"""

    llm = get_llm()
    response = llm.invoke(prompt)

    decision = response.content.strip().lower()

    if "sql" in decision:
        return "sql"
    else:
        return "rag"