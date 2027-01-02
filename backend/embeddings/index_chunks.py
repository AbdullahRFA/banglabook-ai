
import json
from pathlib import Path

import torch

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

CHUNKS_PATH = Path("backend/data/processed/chunks.json")

VECTOR_DB_PATH = "backend/data/vectorstore"

COLLECTION_NAME = "kapalkundala_book"

MODEL_NAME = "BAAI/bge-m3"


# --------------------------------------------------
# 2. SELECT DEVICE
# --------------------------------------------------

def get_device():

    if torch.backends.mps.is_available():
        return "mps"

    return "cpu"


# --------------------------------------------------
# 3. LOAD EMBEDDING MODEL
# --------------------------------------------------

def load_embedding_model():

    device = get_device()

    print("Loading embedding model...")
    print("Device:", device)

    embeddings = HuggingFaceEmbeddings(
        model_name=MODEL_NAME,

        model_kwargs={
            "device": device
        },

        encode_kwargs={
            "normalize_embeddings": True,
            "batch_size": 8
        }
    )

    print("Embedding model loaded!")

    return embeddings


# --------------------------------------------------
# 4. LOAD CHUNKS
# --------------------------------------------------

def load_chunks():

    if not CHUNKS_PATH.exists():
        raise FileNotFoundError(CHUNKS_PATH)

    with CHUNKS_PATH.open("r", encoding="utf-8") as file:
        data = json.load(file)

    chunks = data["chunks"]

    if not chunks:
        raise ValueError("No chunks found.")

    print("Total chunks loaded:", len(chunks))

    return chunks


# --------------------------------------------------
# 5. CONVERT CHUNKS TO DOCUMENTS
# --------------------------------------------------

def convert_to_documents(chunks):

    documents = []

    ids = []

    for chunk in chunks:

        document = Document(
            page_content=chunk["text"],

            metadata={
                "book_title": chunk["book_title"],
                "author": chunk["author"],
                "volume": chunk["volume"],
                "volume_number": chunk["volume_number"],
                "chapter": chunk["chapter"],
                "chapter_number": chunk["chapter_number"],
                "source_title": chunk["source_title"],
                "source_url": chunk["source_url"],
                "chunk_index": chunk["chunk_index"],
                "start_index": chunk["start_index"],
            }
        )

        documents.append(document)

        ids.append(chunk["chunk_id"])

    return documents, ids


# --------------------------------------------------
# 6. CREATE VECTOR DATABASE
# --------------------------------------------------

def create_vector_database(documents, ids, embeddings):

    print("\nCreating ChromaDB vector database...")
    print("Embedding and storing chunks...")

    vectorstore = Chroma.from_documents(
        documents=documents,

        embedding=embeddings,

        ids=ids,

        collection_name=COLLECTION_NAME,

        persist_directory=VECTOR_DB_PATH,
    )

    print("Vector database created successfully!")

    return vectorstore


# --------------------------------------------------
# 7. VERIFY VECTOR DATABASE
# --------------------------------------------------

def verify_vector_database(vectorstore):

    collection = vectorstore._collection

    total_vectors = collection.count()

    print("\nVECTOR DATABASE VERIFICATION")
    print("=" * 50)

    print("Collection:", COLLECTION_NAME)
    print("Stored vectors:", total_vectors)

    if total_vectors != 217:
        raise ValueError(
            f"Expected 217 vectors, found {total_vectors}."
        )

    print("Vector count verification passed!")

    return total_vectors


# --------------------------------------------------
# 8. MAIN
# --------------------------------------------------

def main():

    chunks = load_chunks()

    documents, ids = convert_to_documents(chunks)

    embeddings = load_embedding_model()

    vectorstore = create_vector_database(
        documents,
        ids,
        embeddings
    )

    verify_vector_database(vectorstore)

    print("\n" + "=" * 50)
    print("VECTOR DATABASE SETUP COMPLETED!")
    print("=" * 50)


if __name__ == "__main__":
    main()
