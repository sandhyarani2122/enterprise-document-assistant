# Enterprise Document Assistant

An enterprise retrieval-augmented generation (RAG) application that answers questions across HR policies, onboarding guides, engineering standards, security policies, and product knowledge documentation. The Streamlit
interface retrieves relevant document passages from ChromaDB and sends the
retrieved context to an LLM to produce a grounded answer.

## Live Demo
https://rag-assistant-12.streamlit.app

## Architecture

```text
PDF Documents
      ↓
PyPDFLoader
      ↓
Chunking (RecursiveCharacterTextSplitter)
      ↓
Gemini Embeddings
      ↓
ChromaDB
      ↓
Similarity Search (Top K Chunks)
      ↓
Groq LLM
      ↓
Streamlit UI
```

## Features

- Ask questions about HR, onboarding, engineering, security, and product topics
- Retrieve the most relevant PDF passages with vector similarity search
- Generate answers strictly from retrieved context
- Use a built-in sample set of enterprise documents
- Upload and index multiple PDFs in a session-specific ChromaDB collection
- Run through an interactive Streamlit interface
- Provide a fallback response when the documents do not contain an answer

## Technology Stack

- **Python 3.12**
- **Streamlit** - web interface
- **LangChain** - RAG orchestration
- **ChromaDB** - local persistent vector database
- **Google Generative AI** - PDF embeddings
- **Groq** - response generation
- **PyPDF** - PDF document loading
- **uv** - Python environment and dependency management

## Project Structure

```text
enterprise-document-assistant/
├── data/
│   └── pdfs/                  # Source enterprise PDF documents
├── notebooks/
│   ├── loader.ipynb           # PDF loading examples
│   ├── chunking.ipynb         # Text chunking examples
│   ├── embedding_vdb.ipynb    # Embedding and ChromaDB creation
│   └── retrival.ipynb         # Retrieval examples
├── chroma_Db/                 # Persistent local vector database
├── temp_chroma_db/            # Temporary per-session uploaded PDF indexes
├── src/
│   └── enterprise_document_assistant/
│       ├── app.py             # Streamlit application
│       ├── complete_rag.py    # Retrieval and answer-generation logic
│       └── __init__.py
├── pyproject.toml
└── uv.lock
```

## Included Documents

The application can answer questions based on PDFs in `data/pdfs/`, including:

- Employee handbook and HR policy
- Engineering standards and practices
- Information security policy
- New employee onboarding guide
- Product knowledge base

## Prerequisites

- Python 3.12 or newer
- [uv](https://docs.astral.sh/uv/)
- A Google API key for embeddings
- A Groq API key for answer generation

## Installation

1. Clone the repository and enter the project directory:

   ```powershell
   cd C:\Enterprise_RAG\enterprise-document-assistant
   ```

2. Install dependencies with uv:

   ```powershell
   uv sync
   ```

3. Create a `.env` file in the project root:

   ```dotenv
   GOOGLE_API_KEY=your_google_api_key
   GROQ_API_KEY=your_groq_api_key
   ```

   Environment variables are loaded by `complete_rag.py` with `python-dotenv`.
   Keep `.env` private and never commit API keys.

## Run the Application

Start the Streamlit app from the project root:

```powershell
uv run streamlit run src/enterprise_document_assistant/app.py
```

Open the local URL printed by Streamlit, usually
`http://localhost:8501`, enter a question, and select **Ask**.
The sidebar's **Upload PDFs** section accepts multiple PDFs. Select
**Index uploaded PDFs** to build a separate session-specific index; questions
then use that index until **Use default documents** is selected. The existing
`chroma_Db/` database remains unchanged and is used by default.

The app also supports questions through the module entry point:

```powershell
uv run python src/enterprise_document_assistant/complete_rag.py
```

## How It Works

1. PDF documents are loaded and split into searchable text chunks.
2. Google `gemini-embedding-001` embeddings represent the chunks as vectors.
3. ChromaDB stores the vectors and their source text in `chroma_Db/`.
4. A user's question is converted to an embedding and matched against the three
   most relevant document chunks.
5. The retrieved chunks are included in a prompt that requires the model to
   answer only from that context.
6. Groq's `openai/gpt-oss-20b` model generates the final response.

If no relevant documents are found, or the context does not contain the answer,
the application returns:

```text
I don't have enough information to answer the question.
```

## Example Questions

- How many annual leaves are employees entitled to?
- What is the WFH policy?
- What are the password requirements?
- How should Git branches be named?
- What support is available in the Enterprise plan?

## Updating the Vector Database

The project includes notebooks for loading, chunking, embedding, and retrieval.
Use `notebooks/embedding_vdb.ipynb` to rebuild or update the local Chroma_Db
index after changing the PDFs or ingestion settings.

The configured vector database directory is `chroma_Db/` in the project. Keep
it available for the application to run against existing documents.
