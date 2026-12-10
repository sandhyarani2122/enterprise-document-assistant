from collections.abc import Sequence
from pathlib import Path
from tempfile import TemporaryDirectory

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_google_genai import (
    ChatGoogleGenerativeAI,
    GoogleGenerativeAIEmbeddings,
)
from langchain_groq import ChatGroq
from langchain_text_splitters import RecursiveCharacterTextSplitter

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CHROMA_DB_PATH = PROJECT_ROOT / "chroma_Db"

load_dotenv()

embeddings = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001"
)
vector_store = Chroma(
    persist_directory=str(CHROMA_DB_PATH),
    embedding_function=embeddings,
)


def build_uploaded_vector_store(
    uploaded_files: Sequence[tuple[str, bytes]],
    persist_directory: Path,
    collection_name: str,
) -> Chroma:
    """Load, chunk, embed, and persist user-uploaded PDFs in a separate store."""
    if not uploaded_files:
        raise ValueError("Upload at least one PDF before indexing.")

    documents = []
    with TemporaryDirectory() as temporary_directory:
        temporary_path = Path(temporary_directory)
        for index, (filename, contents) in enumerate(uploaded_files):
            if not filename.lower().endswith(".pdf"):
                raise ValueError(f"{filename} is not a PDF.")
            if not contents:
                raise ValueError(f"{filename} is empty.")

            pdf_path = temporary_path / f"{index}.pdf"
            pdf_path.write_bytes(contents)
            for document in PyPDFLoader(str(pdf_path)).load():
                document.metadata["source"] = filename
                documents.append(document)

    chunks = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
    ).split_documents(documents)
    if not chunks:
        raise ValueError("The uploaded PDFs contain no extractable text.")

    persist_directory.mkdir(parents=True, exist_ok=True)
    return Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=str(persist_directory),
        collection_name=collection_name,
    )


def ask_question_with_sources(
    query: str,
    store: Chroma | None = None,
) -> tuple[str, list[str]]:
    """Return an answer and the unique source filenames used to generate it."""
    retrieval_store = vector_store if store is None else store
    documents = retrieval_store.similarity_search(query, k=3)
    sources = list(dict.fromkeys(
        document.metadata["source"].replace("\\", "/").rsplit("/", 1)[-1]
        for document in documents
        if isinstance(document.metadata.get("source"), str)
        and document.metadata["source"].strip()
    ))
    if not documents:
        return "I don't have enough information to answer the question.", []

    context = "\n\n".join(document.page_content for document in documents)
    prompt = f"""You are an enterprise document assistant.Answer only from the provided context.If the answer is not present in the context, respond exactly:
    "I don't have enough information to answer the question." Context:{context} Question:{query}"""
    # we can use either Gemini or Groq for answering the question. Here, we are using Groq.
    gemini = ChatGoogleGenerativeAI(model="gemini-3.6-flash")
    groq=ChatGroq(model="openai/gpt-oss-20b")
    response = groq.invoke(prompt)
    return response.text.strip(), sources


def ask_question(query: str, store: Chroma | None = None) -> str:
    """Retrieve relevant PDF chunks and answer the question with Groq."""
    answer, _ = ask_question_with_sources(query, store)
    return answer


if __name__ == "__main__":
    user_query = input("Ask a question: ").strip()
    if user_query:
        print(ask_question(user_query))
