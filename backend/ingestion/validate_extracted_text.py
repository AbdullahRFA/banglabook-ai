
from pathlib import Path

TEXT_PATH = Path("backend/data/raw/first_chapter.txt")


def main():
    if not TEXT_PATH.exists():
        raise FileNotFoundError(f"File not found: {TEXT_PATH}")

    text = TEXT_PATH.read_text(encoding="utf-8")

    print("=" * 60)
    print("CHAPTER VALIDATION REPORT")
    print("=" * 60)

    print("Total characters:", len(text))
    print("Total words:", len(text.split()))
    print("Total lines:", len(text.splitlines()))
    print("Total paragraphs:", len(text.split("\n\n")))

    print("\nFIRST 2000 CHARACTERS")
    print("-" * 60)
    print(text[:2000])

    print("\nLAST 1000 CHARACTERS")
    print("-" * 60)
    print(text[-1000:])

    print("\nPOTENTIAL NAVIGATION TEXT")
    print("-" * 60)

    suspicious_terms = [
        "পরবর্তী পরিচ্ছেদ",
        "পূর্ববর্তী পরিচ্ছেদ",
        "সম্পাদনা",
        "উইকিসংকলন",
    ]

    for term in suspicious_terms:
        print(f"{term}: {term in text}")


if __name__ == "__main__":
    main()
