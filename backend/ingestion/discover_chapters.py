
import requests


# --------------------------------------------------
# 1. BOOK CONFIGURATION
# --------------------------------------------------

API_URL = "https://bn.wikisource.org/w/api.php"

BOOK_TITLE = "কপালকুণ্ডলা (বঙ্কিমচন্দ্র চট্টোপাধ্যায়, ১৮৭০)"

HEADERS = {
    "User-Agent": "BanglaBookAI/0.1 (educational project)"
}


# --------------------------------------------------
# 2. BENGALI VOLUME AND CHAPTER NUMBER MAPPING
# --------------------------------------------------

BENGALI_NUMBERS = {
    "প্রথম": 1,
    "দ্বিতীয়": 2,
    "তৃতীয়": 3,
    "চতুর্থ": 4,
    "পঞ্চম": 5,
    "ষষ্ঠ": 6,
    "সপ্তম": 7,
    "অষ্টম": 8,
    "নবম": 9,
    "দশম": 10,
}


# --------------------------------------------------
# 3. RETRIEVE ALL LINKS FROM THE BOOK PAGE
# --------------------------------------------------

def get_book_links():

    session = requests.Session()

    params = {
        "action": "query",
        "titles": BOOK_TITLE,
        "prop": "links",
        "plnamespace": 0,
        "pllimit": "max",
        "format": "json",
        "formatversion": 2,
    }

    all_links = []

    while True:

        response = session.get(
            API_URL,
            params=params,
            headers=HEADERS,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        pages = data["query"]["pages"]

        if not pages or "missing" in pages[0]:
            raise ValueError("Book page was not found.")

        page = pages[0]

        if page.get("title") != BOOK_TITLE:
            raise ValueError("Unexpected book page returned.")

        all_links.extend(page.get("links", []))

        # Handle API pagination
        if "continue" not in data:
            break

        params.update(data["continue"])

    return all_links


# --------------------------------------------------
# 4. IDENTIFY VALID CHAPTER PAGES
# --------------------------------------------------

def discover_chapters(links):

    chapters = []

    for link in links:

        title = link["title"]

        # A chapter title must contain exactly:
        # Book title / Volume / Chapter
        parts = title.split("/")

        if len(parts) != 3:
            continue

        book_name, volume_name, chapter_name = parts

        if book_name != BOOK_TITLE:
            continue

        # Extract Bengali volume number
        volume_word = volume_name.removesuffix(" খণ্ড")

        # Extract Bengali chapter number
        chapter_word = chapter_name.removesuffix(" পরিচ্ছেদ")

        if volume_word not in BENGALI_NUMBERS:
            continue

        if chapter_word not in BENGALI_NUMBERS:
            continue

        chapters.append({
            "title": title,
            "volume": volume_name,
            "volume_number": BENGALI_NUMBERS[volume_word],
            "chapter": chapter_name,
            "chapter_number": BENGALI_NUMBERS[chapter_word],
        })

    # Sort by volume first, then chapter
    chapters.sort(
        key=lambda item: (
            item["volume_number"],
            item["chapter_number"]
        )
    )

    return chapters


# --------------------------------------------------
# 5. DISPLAY THE BOOK STRUCTURE
# --------------------------------------------------

def main():

    print("Discovering book chapters...\n")

    links = get_book_links()

    chapters = discover_chapters(links)

    print("Total links retrieved:", len(links))
    print("Valid chapter pages:", len(chapters))

    print("\nBOOK CHAPTER STRUCTURE\n")

    current_volume = None

    for chapter in chapters:

        if chapter["volume_number"] != current_volume:

            current_volume = chapter["volume_number"]

            print(f"\n{chapter['volume']}")

        print(
            f"  {chapter['chapter_number']}. "
            f"{chapter['chapter']}"
        )

    print("\n------------------------------")
    print("Total chapters:", len(chapters))
    print("------------------------------")


if __name__ == "__main__":
    main()
