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
    - RAG (Report related questions)
    - SQL (sales and other aggregations related questions)
    """

    prompt = f"""
You are a routing assistant.

We have two tools:

1) RAG Tool
   - reports related question,
   - quick insights,
   - summary answers

2) SQL Tool
    Product_ID TEXT,
    Sale_Date TEXT,
    Sales_Rep TEXT,
    Region TEXT,
    Sales_Amount REAL,
    Quantity_Sold INTEGER,
    Product_Category TEXT,
    Unit_Cost REAL,
    Unit_Price REAL,
    Customer_Type TEXT,
    Discount REAL,
    Payment_Method TEXT,
    Sales_Channel TEXT,
    Region_and_Sales_Rep TEXT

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