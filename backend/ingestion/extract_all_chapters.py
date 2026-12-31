
import json
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

import requests

from discover_chapters import get_book_links, discover_chapters
from text_cleaner import html_to_text


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

API_URL = "https://bn.wikisource.org/w/api.php"

HEADERS = {
    "User-Agent": "BanglaBookAI/0.1 (educational project)"
}

BOOK_TITLE = "কপালকুণ্ডলা (বঙ্কিমচন্দ্র চট্টোপাধ্যায়, ১৮৭০)"
AUTHOR = "বঙ্কিমচন্দ্র চট্টোপাধ্যায়"

RAW_DIR = Path("backend/data/raw/chapters")
PROCESSED_DIR = Path("backend/data/processed")

JSON_PATH = PROCESSED_DIR / "chapters.json"

MAX_RETRIES = 4
REQUEST_DELAY = 8


# --------------------------------------------------
# 2. CUSTOM EXCEPTION
# --------------------------------------------------

class RateLimitExhausted(Exception):
    """Raised when Wikisource keeps rejecting our requests."""
    pass


# --------------------------------------------------
# 3. RETRY DELAY CALCULATION
# --------------------------------------------------

def get_retry_delay(response, attempt):
    """
    Calculate how long we should wait before retrying.

    First, check the Retry-After header.
    Otherwise, use exponential backoff.
    """

    retry_after = response.headers.get("Retry-After")

    if retry_after:
        # Retry-After may contain seconds.
        if retry_after.isdigit():
            return min(int(retry_after), 600)

        # It may also contain an HTTP date.
        try:
            retry_date = parsedate_to_datetime(retry_after)

            if retry_date.tzinfo is None:
                retry_date = retry_date.replace(tzinfo=timezone.utc)

            wait_seconds = (
                retry_date - datetime.now(timezone.utc)
            ).total_seconds()

            return max(1, min(int(wait_seconds), 600))

        except (TypeError, ValueError, OverflowError):
            pass

    # Exponential backoff: 60, 120, 240, 480 seconds.
    return min(60 * (2 ** attempt), 600)


# --------------------------------------------------
# 4. FETCH CHAPTER HTML WITH RETRIES
# --------------------------------------------------

def get_chapter_html(session, page_title):

    params = {
        "action": "parse",
        "page": page_title,
        "prop": "text",
        "format": "json",
        "formatversion": 2,
    }

    for attempt in range(MAX_RETRIES):

        try:
            response = session.get(
                API_URL,
                params=params,
                headers=HEADERS,
                timeout=60,
            )

        except requests.RequestException:

            if attempt == MAX_RETRIES - 1:
                raise

            wait_time = 15 * (2 ** attempt)

            print(
                f"    Network error. "
                f"Retrying in {wait_time} seconds..."
            )

            time.sleep(wait_time)
            continue

        # Handle HTTP 429.
        if response.status_code == 429:

            if attempt == MAX_RETRIES - 1:
                raise RateLimitExhausted(
                    "Wikisource rate limit persisted after "
                    "multiple retries."
                )

            wait_time = get_retry_delay(response, attempt)

            print(
                f"    Rate limited (429). "
                f"Waiting {wait_time} seconds..."
            )

            time.sleep(wait_time)
            continue

        # Retry temporary server errors.
        if response.status_code in (500, 502, 503, 504):

            if attempt == MAX_RETRIES - 1:
                response.raise_for_status()

            wait_time = 15 * (2 ** attempt)

            print(
                f"    Server error ({response.status_code}). "
                f"Retrying in {wait_time} seconds..."
            )

            time.sleep(wait_time)
            continue

        # Other HTTP errors should not be retried.
        response.raise_for_status()

        data = response.json()

        if "error" in data:
            raise ValueError(data["error"])

        return data["parse"]["text"]

    raise RuntimeError("Unable to retrieve chapter HTML.")


# --------------------------------------------------
# 5. BUILD CHAPTER METADATA
# --------------------------------------------------

def build_chapter_data(chapter, text, filename):

    volume_number = chapter["volume_number"]
    chapter_number = chapter["chapter_number"]

    source_url = (
        "https://bn.wikisource.org/wiki/"
        + requests.utils.quote(
            chapter["title"].replace(" ", "_"),
            safe="()/:"
        )
    )

    return {
        "book_title": BOOK_TITLE,
        "author": AUTHOR,
        "volume": chapter["volume"],
        "volume_number": volume_number,
        "chapter": chapter["chapter"],
        "chapter_number": chapter_number,
        "source_title": chapter["title"],
        "source_url": source_url,
        "file_name": filename,
        "character_count": len(text),
        "word_count": len(text.split()),
        "text": text,
    }


# --------------------------------------------------
# 6. SAVE PROGRESS
# --------------------------------------------------

def save_progress(extracted_chapters):

    with JSON_PATH.open("w", encoding="utf-8") as file:

        json.dump(
            extracted_chapters,
            file,
            ensure_ascii=False,
            indent=2,
        )


# --------------------------------------------------
# 7. MAIN EXTRACTION PIPELINE
# --------------------------------------------------

def extract_all_chapters():

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    session = requests.Session()

    print("Discovering chapters...\n")

    links = get_book_links()
    chapters = discover_chapters(links)

    if not chapters:
        raise ValueError("No chapters were discovered.")

    print(f"Total chapters discovered: {len(chapters)}\n")

    extracted_chapters = []
    failed_chapters = []

    skipped_count = 0

    for index, chapter in enumerate(chapters, start=1):

        volume_number = chapter["volume_number"]
        chapter_number = chapter["chapter_number"]

        filename = (
            f"volume_{volume_number}_"
            f"chapter_{chapter_number}.txt"
        )

        file_path = RAW_DIR / filename

        print(
            f"[{index}/{len(chapters)}] "
            f"Processing: {chapter['volume']} - "
            f"{chapter['chapter']}"
        )

        try:

            # --------------------------------------
            # A. CHECK EXISTING CHAPTER FILE
            # --------------------------------------

            if file_path.exists():

                existing_text = file_path.read_text(
                    encoding="utf-8"
                )

                if existing_text.strip():

                    print("    SKIPPED: Already extracted.")

                    chapter_data = build_chapter_data(
                        chapter,
                        existing_text,
                        filename,
                    )

                    extracted_chapters.append(chapter_data)

                    skipped_count += 1

                    save_progress(extracted_chapters)

                    continue

            # --------------------------------------
            # B. DOWNLOAD MISSING CHAPTER
            # --------------------------------------

            html = get_chapter_html(
                session,
                chapter["title"],
            )

            text = html_to_text(html)

            if not text.strip():
                raise ValueError("Extracted chapter is empty.")

            # Save individual chapter text.
            file_path.write_text(
                text,
                encoding="utf-8",
            )

            # Build chapter metadata.
            chapter_data = build_chapter_data(
                chapter,
                text,
                filename,
            )

            extracted_chapters.append(chapter_data)

            # Save JSON immediately after success.
            save_progress(extracted_chapters)

            print(
                f"    SUCCESS: {len(text)} characters, "
                f"{len(text.split())} words"
            )

            # Be polite to Wikisource.
            time.sleep(REQUEST_DELAY)

        except RateLimitExhausted as error:

            failed_chapters.append({
                "title": chapter["title"],
                "error": str(error),
            })

            print(f"    STOPPED: {error}")

            print(
                "\nStopping extraction to avoid "
                "further requests to Wikisource."
            )

            break

        except Exception as error:

            failed_chapters.append({
                "title": chapter["title"],
                "error": str(error),
            })

            print(f"    FAILED: {error}")

        # Save progress even if a chapter fails.
        save_progress(extracted_chapters)

    # --------------------------------------------------
    # 8. FINAL SUMMARY
    # --------------------------------------------------

    save_progress(extracted_chapters)

    print("\n" + "=" * 55)
    print("EXTRACTION SUMMARY")
    print("=" * 55)

    print("Total discovered:", len(chapters))
    print("Successfully available:", len(extracted_chapters))
    print("Newly skipped:", skipped_count)
    print("Failed:", len(failed_chapters))

    print("\nJSON saved to:", JSON_PATH)
    print("Individual chapters saved to:", RAW_DIR)

    if failed_chapters:

        print("\nFAILED CHAPTERS:")

        for item in failed_chapters:
            print("-", item["title"])
            print("  Reason:", item["error"])

    elif len(extracted_chapters) == len(chapters):

        print("\nAll chapters extracted successfully!")

    else:

        print("\nExtraction is incomplete. Run again later to resume.")


if __name__ == "__main__":
    extract_all_chapters()
