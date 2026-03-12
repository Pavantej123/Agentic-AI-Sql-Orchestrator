from app.router.router import route_query
from app.rag.rag_pipeline import generate_rag_answer
from app.sql_tool.sql_pipeline import run_sql_pipeline


def answer_query(user_query: str):
    tool = route_query(user_query)

    print(f"\n[Router Decision]: {tool.upper()}")

    if tool == "sql":
        return run_sql_pipeline(user_query)
    else:
        return generate_rag_answer(user_query)


if __name__ == "__main__":
    while True:
        query = input("\nAsk NexusCorp AI: ")
        if query.strip().lower()=="bye":
            break
        response = answer_query(query)
        print("\nFinal Answer:\n", response)