
import json
import math
from pathlib import Path

import torch
from langchain_huggingface import HuggingFaceEmbeddings


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

CHUNKS_PATH = Path("backend/data/processed/chunks.json")

MODEL_NAME = "BAAI/bge-m3"

EXPECTED_DIMENSION = 1024


# --------------------------------------------------
# 2. SELECT AVAILABLE DEVICE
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

    print("Selected device:", device)
    print("Loading model:", MODEL_NAME)
    print("This may take some time on the first run...")

    embeddings = HuggingFaceEmbeddings(
        model_name=MODEL_NAME,

        model_kwargs={
            "device": device
        },

        encode_kwargs={
            "normalize_embeddings": True,
            "batch_size": 1
        }
    )

    print("Model loaded successfully!")

    return embeddings


# --------------------------------------------------
# 4. TEST DOCUMENT EMBEDDING
# --------------------------------------------------

def test_document_embedding(embeddings):

    with CHUNKS_PATH.open("r", encoding="utf-8") as file:
        data = json.load(file)

    first_chunk = data["chunks"][0]
    text = first_chunk["text"]

    print("\nTesting document embedding...")
    print("Chunk ID:", first_chunk["chunk_id"])
    print("Input characters:", len(text))

    vectors = embeddings.embed_documents([text])

    vector = vectors[0]

    print("Vector dimensions:", len(vector))
    print("First 10 values:", vector[:10])

    if len(vector) != EXPECTED_DIMENSION:
        raise ValueError(
            f"Expected {EXPECTED_DIMENSION} dimensions, "
            f"but received {len(vector)}."
        )

    print("Document embedding test passed!")

    return vector


# --------------------------------------------------
# 5. TEST QUERY EMBEDDING
# --------------------------------------------------

def test_query_embedding(embeddings):

    question = "কপালকুণ্ডলা কোথায় বাস করত?"

    print("\nTesting query embedding...")
    print("Question:", question)

    vector = embeddings.embed_query(question)

    print("Query vector dimensions:", len(vector))
    print("First 10 values:", vector[:10])

    if len(vector) != EXPECTED_DIMENSION:
        raise ValueError(
            "Query embedding dimension is incorrect."
        )

    print("Query embedding test passed!")

    return vector


# --------------------------------------------------
# 6. CHECK VECTOR NORMALIZATION
# --------------------------------------------------

def check_normalization(vector):

    norm = math.sqrt(
        sum(value * value for value in vector)
    )

    print("\nVector L2 norm:", round(norm, 6))

    if not math.isclose(norm, 1.0, abs_tol=0.001):
        raise ValueError("Vector is not normalized.")

    print("Vector normalization test passed!")


# --------------------------------------------------
# 7. MAIN
# --------------------------------------------------

def main():

    if not CHUNKS_PATH.exists():
        raise FileNotFoundError(CHUNKS_PATH)

    embeddings = load_embedding_model()

    document_vector = test_document_embedding(embeddings)

    test_query_embedding(embeddings)

    check_normalization(document_vector)

    print("\n" + "=" * 50)
    print("ALL EMBEDDING TESTS PASSED!")
    print("=" * 50)


if __name__ == "__main__":
    main()
