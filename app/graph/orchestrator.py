from typing import TypedDict
import os
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END, START
from langchain_google_genai import ChatGoogleGenerativeAI

from app.router.router import route_query
from app.rag.rag_pipeline import generate_rag_answer
from app.sql_tool.sql_pipeline import run_sql_pipeline


# Load environment variables
load_dotenv()
os.environ["GOOGLE_API_KEY"] = os.getenv("gemini")

# =====================================================
# STATE DEFINITION
# =====================================================

class AgentState(TypedDict):
    query: str
    tool: str
    answer: str
    retry: bool
    retry_count: int


# =====================================================
# LLM HELPER
# =====================================================

def get_llm():
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0,
        google_api_key=os.getenv("gemini")
    )


# =====================================================
# NODES
# =====================================================

def start_node(state: AgentState):
    """
    Initial entry node.
    Can be used later for logging, memory init, etc.
    """
    return state


def supervisor_node(state: AgentState):
    """
    Decides which tool to use (RAG or SQL).
    """
    query = state["query"]
    tool = route_query(query)

    return {"tool": tool}


def tool_node(state: AgentState):
    """
    Executes the selected tool.
    """
    query = state["query"]
    tool = state["tool"]

    if tool == "sql":
        answer = run_sql_pipeline(query)
    else:
        answer = generate_rag_answer(query)

    return {"answer": answer}


def evaluator_node(state: AgentState):
    """
    Evaluates whether the generated answer
    fully addresses the user question.
    """

    query = state["query"]
    answer = state["answer"]
    retry_count = state.get("retry_count", 0)

    # Prevent infinite loops
    if retry_count >= 1:
        return {"retry": False}

    prompt = f"""
You are an answer evaluator.

User Question:
{query}

AI Answer:
{answer}

Does the answer fully and correctly address the user question?

Respond with ONLY one word:
- "yes"
- "no"
"""

    llm = get_llm()
    response = llm.invoke(prompt)

    decision = response.content.strip().lower()

    if "yes" in decision:
        return {"retry": False}
    else:
        return {
            "retry": True,
            "retry_count": retry_count + 1
        }


# =====================================================
# GRAPH BUILDER
# =====================================================

def build_graph():
    builder = StateGraph(AgentState)

    # Add nodes
    builder.add_node("start", start_node)
    builder.add_node("supervisor", supervisor_node)
    builder.add_node("tool_executor", tool_node)
    builder.add_node("evaluator", evaluator_node)

    # Define flow
    builder.add_edge(START, "start")
    builder.add_edge("start", "supervisor")
    builder.add_edge("supervisor", "tool_executor")
    builder.add_edge("tool_executor", "evaluator")

    # Conditional retry logic
    def should_retry(state: AgentState):
        if state["retry"]:
            return "tool_executor"
        else:
            return END

    builder.add_conditional_edges(
        "evaluator",
        should_retry
    )

    return builder.compile()