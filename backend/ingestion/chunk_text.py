
import json
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

INPUT_PATH = Path("backend/data/processed/chapters.json")
OUTPUT_PATH = Path("backend/data/processed/chunks.json")

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 150

SEPARATORS = [
    "\n\n",
    "\n",
    "।",
    " ",
    "",
]


# --------------------------------------------------
# 2. CREATE TEXT SPLITTER
# --------------------------------------------------

def create_text_splitter():

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=SEPARATORS,
        length_function=len,
        add_start_index=True,
    )

    return splitter


# --------------------------------------------------
# 3. CHUNK A SINGLE CHAPTER
# --------------------------------------------------

def chunk_chapter(chapter, splitter):

    documents = splitter.create_documents(
        texts=[chapter["text"]],
        metadatas=[
            {
                "book_title": chapter["book_title"],
                "author": chapter["author"],
                "volume": chapter["volume"],
                "volume_number": chapter["volume_number"],
                "chapter": chapter["chapter"],
                "chapter_number": chapter["chapter_number"],
                "source_title": chapter["source_title"],
                "source_url": chapter["source_url"],
            }
        ],
    )

    chunks = []

    for index, document in enumerate(documents):

        chunk_text = document.page_content

        chunk = {
            "chunk_id": (
                f"v{chapter['volume_number']}"
                f"_c{chapter['chapter_number']}"
                f"_chunk_{index + 1:03d}"
            ),

            "chunk_index": index,

            **document.metadata,

            "start_index": document.metadata["start_index"],

            "text": chunk_text,

            "character_count": len(chunk_text),

            "word_count": len(chunk_text.split()),
        }

        chunks.append(chunk)

    return chunks


# --------------------------------------------------
# 4. PROCESS ALL CHAPTERS
# --------------------------------------------------

def create_all_chunks():

    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            f"Chapter dataset not found: {INPUT_PATH}"
        )

    with INPUT_PATH.open("r", encoding="utf-8") as file:
        chapters = json.load(file)

    if not chapters:
        raise ValueError("No chapters found in the dataset.")

    splitter = create_text_splitter()

    all_chunks = []

    for chapter in chapters:

        chapter_chunks = chunk_chapter(
            chapter,
            splitter
        )

        all_chunks.extend(chapter_chunks)

        print(
            f"{chapter['volume']} - {chapter['chapter']}: "
            f"{len(chapter_chunks)} chunks"
        )

    # --------------------------------------------------
    # 5. SAVE CHUNKS
    # --------------------------------------------------

    output_data = {
        "book_title": "কপালকুণ্ডলা",
        "author": "বঙ্কিমচন্দ্র চট্টোপাধ্যায়",

        "chunking_configuration": {
            "chunk_size": CHUNK_SIZE,
            "chunk_overlap": CHUNK_OVERLAP,
            "separators": SEPARATORS,
        },

        "total_chapters": len(chapters),
        "total_chunks": len(all_chunks),

        "chunks": all_chunks,
    }

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with OUTPUT_PATH.open("w", encoding="utf-8") as file:
        json.dump(
            output_data,
            file,
            ensure_ascii=False,
            indent=2
        )

    print("\n" + "=" * 50)
    print("CHUNKING SUMMARY")
    print("=" * 50)

    print("Total chapters:", len(chapters))
    print("Total chunks:", len(all_chunks))

    print(
        "Total chunk characters:",
        sum(chunk["character_count"] for chunk in all_chunks)
    )

    print("Chunk size:", CHUNK_SIZE)
    print("Chunk overlap:", CHUNK_OVERLAP)

    print("\nChunks saved to:", OUTPUT_PATH)


# --------------------------------------------------
# 6. ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":
    create_all_chunks()
