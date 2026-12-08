import os
import re
import fitz
from pymongo import MongoClient


def load_pdf(file_path):
    pdf = fitz.open(file_path)
    pages = []
    for page_number, page in enumerate(pdf):
        text = page.get_text()
        pages.append({
            "page_number": page_number + 1,
            "text": text
        })
    return pages


def clean_text(text):
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def create_chunks(text, chunk_size=50, overlap=10):
    words = text.split()
    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        chunks.append(chunk)

        if end >= len(words):
            break

        start = end - overlap

    return chunks


pages = load_pdf("documents/GenAI_Notes.pdf")
print("Total pages loaded:", len(pages))
print("\nPage 1 preview:\n", pages[0]["text"][:400])

mongo_uri = os.environ.get("MONGODB_URI")
if not mongo_uri:
    raise ValueError("Please set MONGODB_URI environment variable")

client = MongoClient(mongo_uri)
db = client["university_rag"]
collection = db["course_documents"]

all_records = []
for page in pages:
    cleaned = clean_text(page["text"])
    chunks = create_chunks(cleaned, chunk_size=50, overlap=10)

    for i, chunk in enumerate(chunks):
        record = {
            "file_name": "GenAI_Notes.pdf",
            "subject": "Generative AI",
            "page_number": page["page_number"],
            "chunk_id": i + 1,
            "text": chunk
        }
        all_records.append(record)

if all_records:
    collection.insert_many(all_records)

print(f"\nDocuments stored successfully! Total chunks inserted: {len(all_records)}")