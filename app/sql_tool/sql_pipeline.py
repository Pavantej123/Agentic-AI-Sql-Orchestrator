import os
import re
import sqlite3
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# Load environment variables
load_dotenv()
os.environ["GOOGLE_API_KEY"] = os.getenv("gemini")
DB_PATH = "data/nexuscorp.db"


# ---------------------------
# LLM INITIALIZATION
# ---------------------------

def get_llm():
    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        raise ValueError("GOOGLE_API_KEY not found. Check your .env file.")

    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0,
        google_api_key=api_key
    )


# ---------------------------
# SQL GENERATION
# ---------------------------

def clean_sql_output(raw_sql: str) -> str:
    """
    Cleans LLM output by removing markdown formatting and extra text.
    """
    # Remove markdown code blocks
    raw_sql = re.sub(r"```sql|```sqlite|```", "", raw_sql, flags=re.IGNORECASE)

    # Remove leading/trailing whitespace
    cleaned_sql = raw_sql.strip()

    return cleaned_sql


def validate_sql_query(sql_query: str) -> bool:
    """
    Basic safety check to prevent destructive queries.
    """
    forbidden_keywords = ["DROP", "DELETE", "UPDATE", "INSERT", "ALTER"]

    for keyword in forbidden_keywords:
        if keyword in sql_query.upper():
            return False

    return True


def generate_sql_query(user_query: str) -> str:
    prompt = f"""
You are a SQL expert.

We have a SQLite database with table:

employees(
    id INTEGER,
    name TEXT,
    dept TEXT,
    leave_balance INTEGER,
    salary INTEGER
)

Convert the user question into a valid SQLite SQL query.

Rules:
- Return ONLY the SQL query.
- Do NOT explain.
- Do NOT use markdown formatting.
- Only generate SELECT queries.

User Question:
{user_query}
"""

    llm = get_llm()
    response = llm.invoke(prompt)

    raw_sql = response.content
    sql_query = clean_sql_output(raw_sql)

    if not validate_sql_query(sql_query):
        raise ValueError("Generated SQL contains forbidden operations.")

    return sql_query


# ---------------------------
# SQL EXECUTION
# ---------------------------

def execute_sql_query(sql_query: str):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        cursor.execute(sql_query)
        results = cursor.fetchall()

        if cursor.description:
            columns = [desc[0] for desc in cursor.description]
        else:
            columns = []

        conn.close()
        return columns, results

    except Exception as e:
        conn.close()
        return None, str(e)


# ---------------------------
# FINAL ANSWER GENERATION
# ---------------------------

def generate_final_answer(user_query: str, columns, results):
    prompt = f"""
User Question:
{user_query}

SQL Result Columns:
{columns}

SQL Result Data:
{results}

Provide a clear and concise natural language answer.
"""

    llm = get_llm()
    response = llm.invoke(prompt)

    return response.content.strip()


# ---------------------------
# MAIN PIPELINE FUNCTION
# ---------------------------

def run_sql_pipeline(user_query: str):
    try:
        sql_query = generate_sql_query(user_query)
        print("\nGenerated SQL:\n", sql_query)

        columns, results = execute_sql_query(sql_query)

        if columns is None:
            return f"SQL Execution Error: {results}"

        if not results:
            return "No matching records found."

        final_answer = generate_final_answer(user_query, columns, results)

        return final_answer

    except Exception as e:
        return f"Pipeline Error: {str(e)}"