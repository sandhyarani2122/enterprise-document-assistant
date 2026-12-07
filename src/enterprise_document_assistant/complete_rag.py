from pathlib import Path

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_google_genai import (
    ChatGoogleGenerativeAI,
    GoogleGenerativeAIEmbeddings,
)
from langchain_groq import ChatGroq

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CHROMA_DB_PATH = PROJECT_ROOT / "chroma_db"

load_dotenv()

embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001"
)
vector_store = Chroma(
    persist_directory=str(CHROMA_DB_PATH),
    embedding_function=embeddings,
)
def ask_question(query: str) -> str:
    """Retrieve relevant PDF chunks and answer the question with Gemini."""
    documents = vector_store.similarity_search(query, k=3)
    if not documents:
        return "I don't have enough information to answer the question."

    context = "\n\n".join(document.page_content for document in documents)
    prompt = f"""You are an enterprise document assistant.Answer only from the provided context.If the answer is not present in the context, respond exactly:
    "I don't have enough information to answer the question." Context:{context} Question:{query}"""

    gemini = ChatGoogleGenerativeAI(model="gemini-3.6-flash")
    groq=ChatGroq(model="openai/gpt-oss-20b")
    response = groq.invoke(prompt)
    return response.text.strip()
def debug_info():
    return {
        "path": str(CHROMA_DB_PATH),
        "exists": CHROMA_DB_PATH.exists(),
        "vector_count": vector_store._collection.count()
    }

if __name__ == "__main__":
    user_query = input("Ask a question: ").strip()
    if user_query:
        print(ask_question(user_query))
