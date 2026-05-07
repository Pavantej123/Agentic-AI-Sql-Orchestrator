from typing import TypedDict, List,Annotated
import os
from dotenv import load_dotenv
from langchain_huggingface import HuggingFaceEndpoint
from langgraph.graph import StateGraph, END, START
from langchain_huggingface import HuggingFaceEndpoint,ChatHuggingFace
from langchain_google_genai import ChatGoogleGenerativeAI
from app.rag.rag_pipeline import generate_rag_answer
from app.sql_tool.sql_pipeline import run_sql_pipeline

load_dotenv()
os.environ["GOOGLE_API_KEY"] = os.getenv("gemini")
os.environ["HF_TOKEN"] = os.getenv("hface")



class AgentState(TypedDict):
    query: str
    tool: str
    answer: str
    retry: bool
    retry_count: int
    history: List[str] 



def get_llm():
    model = HuggingFaceEndpoint(repo_id="deepseek-ai/DeepSeek-V3",task="conversational")
    deep = ChatHuggingFace(llm=model)
    return deep
    '''return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0,
        google_api_key=os.getenv("gemini")
    )'''



def start_node(state: AgentState):
    if "history" not in state:
        state["history"] = []
    return state



def supervisor_node(state: AgentState):
    query = state["query"]
    history = "\n".join(state.get("history", [])[-3:])

    prompt = f"""
    You are a routing agent.

    Conversation History:
    {history}

    User Query:
    {query}

    Decide the best tool:
    - sql → for database, metrics, numbers
    - rag → for reports related,short summaries, explanations

    Return ONLY one word:
    sql or rag
    """

    llm = get_llm()
    decision = llm.invoke(prompt).content.strip().lower()

    if "sql" in decision:
        tool = "sql"
    else:
        tool = "rag"

    return {"tool": tool}



def sql_node(state: AgentState):
    query = state["query"]
    answer = run_sql_pipeline(query)
    return {"answer": answer}



def rag_node(state: AgentState):
    query = state["query"]
    answer = generate_rag_answer(query)
    return {"answer": answer}


def evaluator_node(state: AgentState):
    query = state["query"]
    answer = state["answer"]
    retry_count = state.get("retry_count", 0)

    if retry_count >= 1:
        return {"retry": False}

    prompt = f"""
    You are an evaluator.

    Question:
    {query}

    Answer:
    {answer}

    Is this correct and complete?

    Reply ONLY:
    yes or no
    """

    llm = get_llm()
    decision = llm.invoke(prompt).content.strip().lower()

    if "yes" in decision:
        return {"retry": False}
    else:
        return {
            "retry": True,
            "retry_count": retry_count + 1
        }


def retry_router(state: AgentState):
    if state["retry_count"] >=1:
        return END
    if state["retry"]:
        # Switch tool on retry
        if state["tool"] == "sql":
            return "rag_node"
        else:
            return "sql_node"
    return END



def memory_node(state: AgentState):
    history = state.get("history", [])
    history.append(f"User: {state['query']}")
    history.append(f"AI: {state['answer']}")
    return {"history": history}



def build_graph():
    builder = StateGraph(AgentState)

  
    builder.add_node("start", start_node)
    builder.add_node("supervisor", supervisor_node)
    builder.add_node("sql_node", sql_node)
    builder.add_node("rag_node", rag_node)
    builder.add_node("evaluator", evaluator_node)
    builder.add_node("memory", memory_node)


    builder.add_edge(START, "start")
    builder.add_edge("start", "supervisor")

   
    builder.add_conditional_edges(
        "supervisor",
        lambda state: state["tool"],
        {
            "sql": "sql_node",
            "rag": "rag_node"
        }
    )

    
    builder.add_edge("sql_node", "evaluator")
    builder.add_edge("rag_node", "evaluator")

    
    builder.add_conditional_edges(
        "evaluator",
        retry_router,
        {
            "sql_node": "sql_node",
            "rag_node": "rag_node",
            END: END
        }
    )

    
    builder.add_edge("evaluator", "memory")
    builder.add_edge("memory", END)

    return builder.compile()