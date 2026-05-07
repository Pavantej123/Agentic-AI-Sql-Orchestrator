from langchain_community.document_loaders import TextLoader,PyMuPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS,Chroma
from langchain_huggingface.embeddings import HuggingFaceEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEndpoint,ChatHuggingFace
from dotenv import load_dotenv
import os

load_dotenv()
os.environ["GOOGLE_API_KEY"] = os.getenv("gemini")
os.environ["HF_TOKEN"] = os.getenv("hface")
POLICY_PATH = "data/sales_report_2023.pdf"

def load_documents():
    loader = PyMuPDFLoader(os.path.join(POLICY_PATH))
    documents = loader.load()
    return documents


def split_documents(documents):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    return splitter.split_documents(documents)



PERSIST_DIR = "data/chroma_db"

def create_vectorstore(chunks):
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=PERSIST_DIR
    )

    vectorstore.persist()  # save to disk
    return vectorstore


def load_vectorstore():
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    return Chroma(
        persist_directory=PERSIST_DIR,
        embedding_function=embeddings
    )


def build_retriever():
    if os.path.exists(PERSIST_DIR):
        print("Loading existing vectorstore...")
        vectorstore = load_vectorstore()
    else:
        print("Creating new vectorstore...")
        docs = load_documents()
        chunks = split_documents(docs)
        vectorstore = create_vectorstore(chunks)

    return vectorstore.as_retriever()


def get_llm():
    model = HuggingFaceEndpoint(repo_id="meta-llama/Llama-3.2-1B-Instruct",task="conversational")
    meta = ChatHuggingFace(llm=model)
    return meta
    '''return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        temperature=0.2
    )'''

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