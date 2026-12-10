from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env file

from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Load all PDFs
pdf_folder = Path("C:\\Enterprise_RAG\\enterprise-document-assistant\\data\\pdfs")

all_documents = []

for pdf_file in pdf_folder.glob("*.pdf"):
    loader = PyPDFLoader(str(pdf_file))
    documents = loader.load()

    all_documents.extend(documents)

    print(f"{pdf_file.name} -> {len(documents)} pages loaded")

print(f"\nTotal pages loaded: {len(all_documents)}")


# Chunking
splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)

chunks = splitter.split_documents(all_documents)

print(f"\nTotal chunks created: {len(chunks)}")

# Inspect first chunk
# print("\nSample Chunk:\n")
# print(chunks[0].page_content[:500])

# print("\nMetadata:\n")
# print(chunks[0].metadata)

from langchain_google_genai import GoogleGenerativeAIEmbeddings

embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001"
)

from langchain_chroma import Chroma
from pathlib import Path

PROJECT_ROOT = Path.cwd().parent
CHROMA_DB_PATH = PROJECT_ROOT / "chroma_Db"

print(CHROMA_DB_PATH)

vector_store = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    persist_directory=CHROMA_DB_PATH
)

print("Chunks passed in:", len(chunks))
print("Vectors in Chroma:", vector_store._collection.count())
