from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface.embeddings import HuggingFaceEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
import os

load_dotenv()
os.environ["GOOGLE_API_KEY"] = os.getenv("gemini")

POLICY_PATH = "data/policies"


def load_documents():
    documents = []
    for filename in os.listdir(POLICY_PATH):
        if filename.endswith(".md"):
            loader = TextLoader(os.path.join(POLICY_PATH, filename), encoding="utf-8")
            documents.extend(loader.load())
    return documents


def split_documents(documents):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    return splitter.split_documents(documents)


def create_vectorstore(chunks):
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )
    vectorstore = FAISS.from_documents(chunks, embeddings)
    return vectorstore


def build_retriever():
    docs = load_documents()
    chunks = split_documents(docs)
    vectorstore = create_vectorstore(chunks)
    return vectorstore.as_retriever()


def get_llm():
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.2
    )

def generate_rag_answer(query: str):
    retriever = build_retriever()
    docs = retriever.invoke(query)

    context = "\n\n".join([doc.page_content for doc in docs])

    prompt = f"""
You are an internal company assistant for NexusCorp.

Use ONLY the information provided below to answer the question.
If the answer is not found, say "I don't have enough information."

Context:
{context}

Question:
{query}

Answer:
"""

    llm = get_llm()
    response = llm.invoke(prompt)

    return response.content