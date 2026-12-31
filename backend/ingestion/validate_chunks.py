
import json
from collections import Counter
from pathlib import Path

INPUT_PATH = Path("backend/data/processed/chunks.json")

EXPECTED_CHAPTERS = 32
EXPECTED_CHUNKS = 217
MAX_CHUNK_SIZE = 1000


def validate_chunks():

    if not INPUT_PATH.exists():
        raise FileNotFoundError(INPUT_PATH)

    with INPUT_PATH.open("r", encoding="utf-8") as file:
        data = json.load(file)

    chunks = data["chunks"]

    errors = []

    # 1. Check total chapters and chunks
    print("=" * 55)
    print("CHUNK VALIDATION")
    print("=" * 55)

    print("Total chapters:", data["total_chapters"])
    print("Total chunks:", len(chunks))

    if data["total_chapters"] != EXPECTED_CHAPTERS:
        errors.append("Unexpected chapter count.")

    if len(chunks) != EXPECTED_CHUNKS:
        errors.append("Unexpected chunk count.")

    # 2. Check unique chunk IDs
    chunk_ids = [chunk["chunk_id"] for chunk in chunks]

    duplicate_ids = [
        chunk_id
        for chunk_id, count in Counter(chunk_ids).items()
        if count > 1
    ]

    if duplicate_ids:
        errors.append(f"Duplicate chunk IDs: {duplicate_ids}")

    # 3. Check required fields and chunk sizes
    required_fields = [
        "chunk_id",
        "chunk_index",
        "book_title",
        "author",
        "volume",
        "volume_number",
        "chapter",
        "chapter_number",
        "source_title",
        "source_url",
        "start_index",
        "text",
        "character_count",
        "word_count",
    ]

    for chunk in chunks:

        for field in required_fields:
            if field not in chunk:
                errors.append(
                    f"{chunk.get('chunk_id', 'Unknown')}: "
                    f"Missing field {field}"
                )

        text = chunk.get("text", "")

        if not text.strip():
            errors.append(
                f"{chunk['chunk_id']}: Empty chunk."
            )

        if len(text) != chunk.get("character_count"):
            errors.append(
                f"{chunk['chunk_id']}: Character count mismatch."
            )

        if len(text) > MAX_CHUNK_SIZE:
            errors.append(
                f"{chunk['chunk_id']}: Exceeds chunk size."
            )

        if chunk.get("start_index", -1) < 0:
            errors.append(
                f"{chunk['chunk_id']}: Invalid start index."
            )

    # 4. Check chapter distribution
    chapter_counts = Counter(
        (
            chunk["volume_number"],
            chunk["chapter_number"]
        )
        for chunk in chunks
    )

    print("\nChunks per chapter:")

    for chapter, count in sorted(chapter_counts.items()):
        print(
            f"Volume {chapter[0]}, "
            f"Chapter {chapter[1]}: {count}"
        )

    # 5. Check chunk ordering inside each chapter
    grouped_chunks = {}

    for chunk in chunks:
        key = (
            chunk["volume_number"],
            chunk["chapter_number"]
        )

        grouped_chunks.setdefault(key, []).append(chunk)

    for chapter_chunks in grouped_chunks.values():

        chapter_chunks.sort(
            key=lambda item: item["chunk_index"]
        )

        indexes = [
            chunk["chunk_index"]
            for chunk in chapter_chunks
        ]

        expected_indexes = list(range(len(chapter_chunks)))

        if indexes != expected_indexes:
            errors.append("Invalid chunk indexes.")

    # 6. Summary
    total_characters = sum(
        chunk["character_count"] for chunk in chunks
    )

    total_words = sum(
        chunk["word_count"] for chunk in chunks
    )

    print("\nDataset statistics:")
    print("Total chunk characters:", total_characters)
    print("Total chunk words:", total_words)
    print(
        "Average chunk characters:",
        round(total_characters / len(chunks), 2)
    )
    print(
        "Largest chunk:",
        max(chunk["character_count"] for chunk in chunks)
    )
    print(
        "Smallest chunk:",
        min(chunk["character_count"] for chunk in chunks)
    )

    print("\n" + "=" * 55)

    if errors:
        print("VALIDATION FAILED!")
        for error in errors:
            print("-", error)
    else:
        print("VALIDATION PASSED!")
        print("All chunks have valid structure and metadata.")
        print("No duplicate chunk IDs.")
        print("Chunk sizes are within the configured limit.")
        print("Chunk indexes are correctly ordered.")

    print("=" * 55)


if __name__ == "__main__":
    validate_chunks()
