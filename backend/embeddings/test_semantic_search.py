import torch

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

VECTOR_DB_PATH = "backend/data/vectorstore"

COLLECTION_NAME = "kapalkundala_book"

MODEL_NAME = "BAAI/bge-m3"

TOP_K = 10


# --------------------------------------------------
# 2. TEST QUESTIONS
# --------------------------------------------------

QUESTIONS = [
    "কাপালিক কপালকুণ্ডলাকে কোথায় পেয়েছিলেন?",
    "কাপালিক কপালকুণ্ডলাকে কীভাবে প্রতিপালন করেছিলেন?",
    "কপালকুণ্ডলাকে কে লালন-পালন করেছিলেন?",
    "কপালকুণ্ডলার শৈশব সম্পর্কে কী জানা যায়?",
    "কাপালিক কপালকুণ্ডলাকে কোথায় পেয়ে প্রতিপালন করেন?",
]


# --------------------------------------------------
# 3. SELECT DEVICE
# --------------------------------------------------

def get_device():

    if torch.backends.mps.is_available():
        return "mps"

    return "cpu"


# --------------------------------------------------
# 4. LOAD EMBEDDING MODEL
# --------------------------------------------------

def load_embedding_model():

    device = get_device()

    print("\nLoading embedding model...")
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
# 5. CONNECT TO EXISTING VECTOR DATABASE
# --------------------------------------------------

def load_vector_database(embeddings):

    print("\nConnecting to ChromaDB...")

    vectorstore = Chroma(

        collection_name=COLLECTION_NAME,

        persist_directory=VECTOR_DB_PATH,

        embedding_function=embeddings,
    )

    collection = vectorstore._collection
    total_vectors = collection.count()
    collection_metadata = collection.metadata or {}
    distance_metric = collection_metadata.get("hnsw:space", "l2 (default)")

    print("Connected to ChromaDB.")
    print("Stored vectors:", total_vectors)
    print("Collection metadata:", collection_metadata if collection_metadata else None)
    print("Distance metric:", distance_metric)

    if total_vectors != 217:

        raise ValueError(
            f"Expected 217 vectors, found {total_vectors}."
        )

    return vectorstore


# --------------------------------------------------
# 6. HELPER TO RESOLVE CHUNK IDs
# --------------------------------------------------

def build_id_lookup(vectorstore, documents):

    metadata = documents[0].metadata if documents else {}
    if "chunk_id" in metadata:
        return {}

    collection = vectorstore._collection

    where_clauses = []
    for doc in documents:
        meta = doc.metadata
        if (
            "volume_number" in meta
            and "chapter_number" in meta
            and "chunk_index" in meta
        ):
            where_clauses.append(
                {
                    "$and": [
                        {"volume_number": meta["volume_number"]},
                        {"chapter_number": meta["chapter_number"]},
                        {"chunk_index": meta["chunk_index"]},
                    ]
                }
            )

    if not where_clauses:
        return {}

    fetched = collection.get(
        where={"$or": where_clauses},
        include=["metadatas"],
    )

    lookup = {}
    for doc_id, meta in zip(fetched.get("ids", []), fetched.get("metadatas", [])):
        key = (
            meta.get("volume_number"),
            meta.get("chapter_number"),
            meta.get("chunk_index"),
        )
        lookup[key] = doc_id

    return lookup


def resolve_chunk_id(metadata, id_lookup):

    if metadata.get("chunk_id"):
        return metadata["chunk_id"]

    key = (
        metadata.get("volume_number"),
        metadata.get("chapter_number"),
        metadata.get("chunk_index"),
    )
    if key in id_lookup:
        return id_lookup[key]

    if (
        "volume_number" in metadata
        and "chapter_number" in metadata
        and "chunk_index" in metadata
    ):
        return (
            f"v{metadata['volume_number']}"
            f"_c{metadata['chapter_number']}"
            f"_chunk_{int(metadata['chunk_index']) + 1:03d}"
        )

    return "Unknown"


# --------------------------------------------------
# 7. SEARCH RELEVANT CHUNKS
# --------------------------------------------------

def search_chunks(vectorstore, question):

    print("\n" + "=" * 80)
    print("USER QUESTION:")
    print(question)
    print("=" * 80)

    print("\nSearching relevant passages...")

    results = vectorstore.similarity_search_with_score(

        query=question,

        k=TOP_K,
    )

    print("\nRetrieved chunks:", len(results))

    documents = [doc for doc, _ in results]
    id_lookup = build_id_lookup(vectorstore, documents)

    # Store results for later summary
    question_results = []

    # --------------------------------------------------
    # DISPLAY SEARCH RESULTS
    # --------------------------------------------------

    for rank, (document, distance) in enumerate(
        results,
        start=1
    ):

        metadata = document.metadata
        chunk_id = resolve_chunk_id(metadata, id_lookup)

        result_info = {

            "rank": rank,

            "distance": distance,

            "volume": metadata.get("volume", "Unknown"),

            "chapter": metadata.get("chapter", "Unknown"),

            "chunk_id": chunk_id,

            "chunk_index": metadata.get("chunk_index", "Unknown"),

            "source_title": metadata.get("source_title", "Unknown"),

            "source_url": metadata.get("source_url", "Unknown"),

            "text": document.page_content
        }

        question_results.append(result_info)

        print("\n" + "-" * 70)

        print(f"RESULT {rank}")

        print("-" * 70)

        print("Distance:", round(distance, 6))

        print("Volume:", result_info["volume"])

        print("Chapter:", result_info["chapter"])

        print("Chunk ID:", result_info["chunk_id"])

        print("Chunk index:", result_info["chunk_index"])

        print("Source:", result_info["source_title"])

        print("Source URL:", result_info["source_url"])

        print("\nRetrieved text:")

        print(result_info["text"])

    return question_results


# --------------------------------------------------
# 8. DISPLAY SEARCH SUMMARY
# --------------------------------------------------

def display_summary(all_results):

    print("\n\n")
    print("=" * 80)
    print("SEMANTIC SEARCH SUMMARY")
    print("=" * 80)

    for question, results in all_results.items():

        print("\nQuestion:")
        print(question)

        print("Retrieved chunks:", len(results))

        if results:

            best_result = results[0]

            print("Best result distance:",
                  round(best_result["distance"], 6))

            print("Best matching chapter:",
                  best_result["volume"],
                  "-",
                  best_result["chapter"])

            print("Best matching chunk:",
                  best_result["chunk_id"])

        else:

            print("No results found.")

        print("-" * 80)


# --------------------------------------------------
# 9. MAIN
# --------------------------------------------------

def main():

    print("=" * 80)
    print("BGE-M3 SEMANTIC SEARCH EVALUATION")
    print("=" * 80)

    # Load embedding model once
    embeddings = load_embedding_model()

    # Connect to vector database once
    vectorstore = load_vector_database(embeddings)

    # Store all question results
    all_results = {}

    # Search each question separately
    for question_number, question in enumerate(
        QUESTIONS,
        start=1
    ):

        print("\n\n")
        print("#" * 80)

        print(f"QUESTION {question_number}/{len(QUESTIONS)}")

        print("#" * 80)

        results = search_chunks(
            vectorstore,
            question
        )

        all_results[question] = results

    # Display final summary
    display_summary(all_results)

    print("\n" + "=" * 80)
    print("ALL SEMANTIC SEARCH TESTS COMPLETED!")
    print("=" * 80)


# --------------------------------------------------
# 10. RUN PROGRAM
# --------------------------------------------------

if __name__ == "__main__":

    main()