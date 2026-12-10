from pypdf import PdfReader

reader = PdfReader("C:\\Enterprise_RAG\\enterprise-document-assistant\\data\\pdfs\\employee_handbook_hr_policy.pdf")
number_of_pages = len(reader.pages)
page = reader.pages[0]
text = page.extract_text()

print(f"Number of pages: {number_of_pages}")

from pathlib import Path
from pypdf import PdfReader

pdf_folder = Path("C:\\Enterprise_RAG\\enterprise-document-assistant\\data\\pdfs")

for pdf_file in pdf_folder.glob("*.pdf"):
    reader = PdfReader(pdf_file)

    print(f"\nDocument: {pdf_file.name}")
    print(f"Pages: {len(reader.pages)}")

    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"

    print(f"Characters: {len(text)}")
    print(text[:300])  # first 300 chars
    print("-" * 50)

from langchain_community.document_loaders import PyPDFLoader
loader = PyPDFLoader("C:\\Enterprise_RAG\\enterprise-document-assistant\\data\\pdfs\\employee_handbook_hr_policy.pdf")
documents = loader.load()

print(documents[0].page_content[:500])
print(documents[0].metadata)

from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader

pdf_folder = Path("C:\\Enterprise_RAG\\enterprise-document-assistant\\data\\pdfs")

all_documents = []

for pdf_file in pdf_folder.glob("*.pdf"):
    loader = PyPDFLoader(str(pdf_file))
    documents = loader.load()

    all_documents.extend(documents)

    print(f"{pdf_file.name} -> {len(documents)} pages loaded")

print(f"\nTotal pages loaded: {len(all_documents)}")
