
import json
from collections import Counter
from pathlib import Path

RAW_DIR = Path("backend/data/raw/chapters")
JSON_PATH = Path("backend/data/processed/chapters.json")

EXPECTED_CHAPTERS = 32

EXPECTED_VOLUME_COUNTS = {
    1: 9,
    2: 6,
    3: 7,
    4: 10,
}


def validate_dataset():
    if not JSON_PATH.exists():
        raise FileNotFoundError(f"JSON file not found: {JSON_PATH}")

    with JSON_PATH.open("r", encoding="utf-8") as file:
        chapters = json.load(file)

    errors = []

    print("=" * 55)
    print("DATASET VALIDATION")
    print("=" * 55)

    # 1. Check total chapter count
    print(f"\nTotal chapters in JSON: {len(chapters)}")

    if len(chapters) != EXPECTED_CHAPTERS:
        errors.append(
            f"Expected {EXPECTED_CHAPTERS} chapters, found {len(chapters)}."
        )

    # 2. Check duplicate chapter titles and filenames
    titles = [chapter["source_title"] for chapter in chapters]
    filenames = [chapter["file_name"] for chapter in chapters]

    duplicate_titles = [
        title for title, count in Counter(titles).items() if count > 1
    ]

    duplicate_filenames = [
        name for name, count in Counter(filenames).items() if count > 1
    ]

    if duplicate_titles:
        errors.append(f"Duplicate chapter titles: {duplicate_titles}")

    if duplicate_filenames:
        errors.append(f"Duplicate filenames: {duplicate_filenames}")

    # 3. Check each chapter and its corresponding TXT file
    total_characters = 0
    total_words = 0
    volume_counts = Counter()

    for chapter in chapters:
        filename = chapter["file_name"]
        file_path = RAW_DIR / filename

        if not file_path.exists():
            errors.append(f"Missing TXT file: {filename}")
            continue

        file_text = file_path.read_text(encoding="utf-8")
        json_text = chapter.get("text", "")

        if not file_text.strip():
            errors.append(f"Empty TXT file: {filename}")
            continue

        if file_text != json_text:
            errors.append(f"TXT and JSON content mismatch: {filename}")

        actual_characters = len(file_text)
        actual_words = len(file_text.split())

        if actual_characters != chapter["character_count"]:
            errors.append(f"Character count mismatch: {filename}")

        if actual_words != chapter["word_count"]:
            errors.append(f"Word count mismatch: {filename}")

        total_characters += actual_characters
        total_words += actual_words

        volume_counts[chapter["volume_number"]] += 1

    # 4. Check volume distribution
    print("\nChapter distribution:")

    for volume_number, expected_count in EXPECTED_VOLUME_COUNTS.items():
        actual_count = volume_counts[volume_number]

        print(
            f"Volume {volume_number}: "
            f"{actual_count}/{expected_count} chapters"
        )

        if actual_count != expected_count:
            errors.append(
                f"Volume {volume_number}: expected "
                f"{expected_count}, found {actual_count}."
            )

    # 5. Check chapter ordering
    chapter_positions = [
        (chapter["volume_number"], chapter["chapter_number"])
        for chapter in chapters
    ]

    if chapter_positions != sorted(chapter_positions):
        errors.append("Chapters are not in the correct order.")

    # 6. Print dataset statistics
    print("\nDataset statistics:")
    print(f"Total characters: {total_characters:,}")
    print(f"Total words: {total_words:,}")
    print(f"Total TXT files expected: {len(chapters)}")

    # 7. Final validation result
    print("\n" + "=" * 55)

    if errors:
        print(f"VALIDATION FAILED: {len(errors)} issue(s) found.")

        for error in errors:
            print("-", error)
    else:
        print("VALIDATION PASSED!")
        print("All 32 chapters are present and consistent.")
        print("No duplicate chapter titles or filenames.")
        print("TXT and JSON contents match.")
        print("Chapter ordering and volume distribution are correct.")

    print("=" * 55)


if __name__ == "__main__":
    validate_dataset()
