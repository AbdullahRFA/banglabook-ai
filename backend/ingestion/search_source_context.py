
import json
from pathlib import Path


# --------------------------------------------------
# 1. FILE CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

CHUNKS_FILE = (
    PROJECT_ROOT
    / "backend"
    / "data"
    / "processed"
    / "chunks.json"
)

MAX_RESULTS_PER_TERM = 20

CONTEXT_BEFORE = 250
CONTEXT_AFTER = 400


# --------------------------------------------------
# 2. SEARCH KEYWORDS
# --------------------------------------------------

SEARCH_TERMS = [
    # Raising and upbringing
    "লালন",
    "পালন",
    "প্রতিপালন",
    "পালিত",
    "পোষণ",
    "মানুষ করা",
    "মানুষ করিয়া",

    # Childhood
    "শৈশব",
    "বাল্য",
    "বালিকা",
    "শিশু",
    "কন্যা",

    # Finding or discovering
    "কুড়াই",
    "কুড়িয়ে",
    "কুড়াইয়া",
    "পাইয়া",
    "পেয়েছিল",
    "পাইল",
    "পাওয়া",
    "দেখিতে পাইল",

    # Shelter and location
    "আশ্রয়",
    "গৃহ",
    "কুটীর",
    "কুটির",
    "বন",
    "অরণ্য",
    "সমুদ্রতীর",
    "সমুদ্রের তীর",

    # Main characters
    "কাপালিক",
    "কপালকুণ্ডলা",
]


# --------------------------------------------------
# 3. LOAD CHUNK DATA
# --------------------------------------------------

def load_chunks():

    if not CHUNKS_FILE.exists():
        raise FileNotFoundError(
            f"Chunks file not found: {CHUNKS_FILE}"
        )

    with CHUNKS_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    chunks = data.get("chunks", [])

    if not chunks:
        raise ValueError("No chunks found in the dataset.")

    print("=" * 75)
    print("BOOK INFORMATION")
    print("=" * 75)

    print("Book:", data.get("book_title", "Unknown"))
    print("Author:", data.get("author", "Unknown"))
    print("Total chapters:", data.get("total_chapters", "Unknown"))
    print("Total chunks:", len(chunks))

    return chunks


# --------------------------------------------------
# 4. SEARCH A KEYWORD IN CHUNKS
# --------------------------------------------------

def search_keyword(chunks, term):

    matches = []

    for chunk in chunks:

        chunk_text = chunk.get("text", "")

        # Find every occurrence of the keyword
        position = chunk_text.find(term)

        if position != -1:

            matches.append({
                "chunk": chunk,
                "position": position
            })

    return matches


# --------------------------------------------------
# 5. DISPLAY MATCHING CHUNK
# --------------------------------------------------

def display_match(match, term):

    chunk = match["chunk"]
    position = match["position"]

    text = chunk.get("text", "")

    start = max(0, position - CONTEXT_BEFORE)

    end = min(
        len(text),
        position + len(term) + CONTEXT_AFTER
    )

    context = text[start:end]

    print("\n" + "-" * 75)

    print("Chunk ID:", chunk.get("chunk_id", "Unknown"))
    print("Volume:", chunk.get("volume", "Unknown"))
    print("Chapter:", chunk.get("chapter", "Unknown"))
    print("Chunk index:", chunk.get("chunk_index", "Unknown"))
    print("Start index:", chunk.get("start_index", "Unknown"))
    print("Keyword:", term)
    print("Position in chunk:", position)

    print("-" * 75)

    print(context)

    print("-" * 75)


# --------------------------------------------------
# 6. SEARCH ALL KEYWORDS
# --------------------------------------------------

def search_all_keywords(chunks):

    summary = {}

    # Track unique chunks containing at least one keyword
    unique_matching_chunks = {}

    for term in SEARCH_TERMS:

        print("\n\n" + "=" * 75)
        print("SEARCH TERM:", term)
        print("=" * 75)

        matches = search_keyword(chunks, term)

        summary[term] = len(matches)

        print("Matching chunks:", len(matches))

        if not matches:
            print("No matching chunks found.")
            continue

        # Display only the configured number of results
        displayed_matches = matches[:MAX_RESULTS_PER_TERM]

        print(
            f"Displaying {len(displayed_matches)} "
            f"out of {len(matches)} matching chunks."
        )

        for match in displayed_matches:

            chunk = match["chunk"]

            chunk_id = chunk.get("chunk_id", "Unknown")

            unique_matching_chunks[chunk_id] = chunk

            display_match(match, term)

    return summary, unique_matching_chunks


# --------------------------------------------------
# 7. PRINT FINAL SUMMARY
# --------------------------------------------------

def print_summary(summary, unique_matching_chunks):

    print("\n\n")
    print("=" * 75)
    print("FINAL SEARCH SUMMARY")
    print("=" * 75)

    for term, count in summary.items():

        status = "FOUND" if count > 0 else "NOT FOUND"

        print(
            f"{term:20} | "
            f"{status:10} | "
            f"{count} matching chunks"
        )

    print("\n" + "-" * 75)

    total_matches = sum(summary.values())

    print("Total keyword matches:", total_matches)

    print(
        "Unique chunks containing at least one keyword:",
        len(unique_matching_chunks)
    )

    print("=" * 75)


# --------------------------------------------------
# 8. MAIN
# --------------------------------------------------

def main():

    print("\nSTARTING SOURCE CONTEXT SEARCH...\n")

    chunks = load_chunks()

    summary, unique_matching_chunks = search_all_keywords(
        chunks
    )

    print_summary(
        summary,
        unique_matching_chunks
    )

    print("\nSOURCE CONTEXT SEARCH COMPLETED!")


if __name__ == "__main__":
    main()
