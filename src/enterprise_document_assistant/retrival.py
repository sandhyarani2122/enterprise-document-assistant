from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env file

from langchain_google_genai import GoogleGenerativeAIEmbeddings

embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001"
)

from langchain_chroma import Chroma
from pathlib import Path

PROJECT_ROOT = Path.cwd().parent
CHROMA_DB_PATH = PROJECT_ROOT / "chroma_db"

print(CHROMA_DB_PATH)

vector_store = Chroma(
    persist_directory=str(CHROMA_DB_PATH),
    embedding_function=embeddings
)

results = vector_store.similarity_search(
    "How many annual leaves are employees entitled to?",
    k=3
)

for doc in results:
    print(doc.metadata)
    print(doc.page_content[:500])
    print("-" * 50)

query = "How many annual leaves are employees entitled to?"
query1="what is capital of france?"

results = vector_store.similarity_search(query1, k=3)

context = "\n\n".join(
    [doc.page_content for doc in results]
)

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
large_model=ChatGroq(model="openai/gpt-oss-20b")

llm = ChatGoogleGenerativeAI(
    model="gemini-3.6-flash"
)

prompt = f"""
'you are helpfull assistant that answers questions based ONLY on given context'
'dont make up answers if answer is not in context just say I dont have enough information to answer the question'

Context:
{context}

Question:
{query1}
"""

response = large_model.invoke(prompt)

print(response.text)

