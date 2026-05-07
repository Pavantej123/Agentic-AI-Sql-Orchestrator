from fastapi import FastAPI
from pydantic import BaseModel

from app.graph.orchestrator import build_graph
from app.sql_tool.sql_pipeline import generate_sql_query, execute_sql_with_answer
from app.memory.memory import add_to_memory

app = FastAPI()
graph = build_graph()


class QueryRequest(BaseModel):
    user_id: str
    query: str
    api_key: str


class SQLApprovalRequest(BaseModel):
    user_id: str
    query: str
    sql_query: str
    approved: bool
    api_key: str


@app.post("/ask")
def ask(req: QueryRequest):
    try:
        result = graph.invoke({
            "query": req.query,
            "tool": "",
            "answer": "",
            "retry": False,
            "retry_count": 0,
            "sql_query": "",
            "api_key": req.api_key
        })

        if result.get("sql_query"):
            return {
                "type": "sql_approval",
                "sql_query": result["sql_query"]
            }

        return {
            "type": "final",
            "answer": result["answer"]
        }

    except Exception as e:
        return {"error": str(e)}

@app.post("/approve_sql")
def approve_sql(req: SQLApprovalRequest):

    if not req.approved:
        return {
            "answer": "Query rejected. Potentially harmful to database."
        }

    answer = execute_sql_with_answer(req.query, req.sql_query)

    add_to_memory(req.user_id, req.query, answer)

    return {
        "answer": answer
    }