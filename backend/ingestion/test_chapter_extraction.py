
import requests
from bs4 import BeautifulSoup
import re
from discover_chapters import get_book_links, discover_chapters


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

API_URL = "https://bn.wikisource.org/w/api.php"

HEADERS = {
    "User-Agent": "BanglaBookAI/0.1 (educational project)"
}


# --------------------------------------------------
# 2. RETRIEVE RENDERED CHAPTER HTML
# --------------------------------------------------

def get_chapter_html(page_title):

    params = {
        "action": "parse",
        "page": page_title,
        "prop": "text",
        "format": "json",
        "formatversion": 2,
    }

    response = requests.get(
        API_URL,
        params=params,
        headers=HEADERS,
        timeout=60
    )

    response.raise_for_status()

    data = response.json()

    if "error" in data:
        raise ValueError(data["error"])

    parsed_page = data["parse"]

    html = parsed_page["text"]

    return html


# --------------------------------------------------
# 3. CONVERT HTML INTO READABLE TEXT
# --------------------------------------------------


# def html_to_text(html):
    soup = BeautifulSoup(html, "html.parser")

    # Step 1: Find the actual book content.
    content = soup.select_one(".mw-parser-output")

    if content is None:
        raise ValueError("Main chapter content was not found.")

    book_content = content.select_one(".prp-pages-output")

    if book_content is None:
        raise ValueError("ProofreadPage content was not found.")

    # Step 2: Remove elements that are not part of the book.
    for element in book_content.select(
        ".wikisource-header-template, .wst-dhr, .wst-nop, .__nop"
    ):
        element.decompose()

    # Remove styling and resource elements.
    for element in book_content.select("style, link, script"):
        element.decompose()

    # Step 3: Extract meaningful content.
    text_blocks = []

    for element in book_content.find_all(recursive=False):

        # Ordinary Bengali paragraphs.
        if element.name == "p":
            text = element.get_text(" ", strip=True)

        # Centered headings and right-aligned text.
        elif element.name == "div" and (
            "wst-center" in element.get("class", [])
            or "wst-right" in element.get("class", [])
        ):
            text = element.get_text(" ", strip=True)

        # Poetry or other centered literary content.
        elif element.name == "div" and (
            "wst-block-center" in element.get("class", [])
        ):
            text = element.get_text("\n", strip=True)

        else:
            continue

        # Step 4: Normalize unnecessary whitespace.
        text = text.replace("\u200b", "")
        text = text.replace("\xa0", " ")
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r" *\n *", "\n", text)
        text = text.strip()

        if text:
            text_blocks.append(text)

    # Step 5: Separate paragraphs and headings.
    return "\n\n".join(text_blocks)


    soup = BeautifulSoup(html, "html.parser")

    # Find the main rendered page content
    content = soup.select_one(".mw-parser-output")

    if content is None:
        raise ValueError("Main chapter content was not found.")

    # Remove common page interface elements
    for element in content.select(
        ".mw-editsection, .noprint, .metadata, "
        ".navbox, .catlinks, .mw-references-wrap"
    ):
        element.decompose()

    # Remove scripts and styles
    for element in content.select("script, style"):
        element.decompose()

    # Extract readable text
    text = content.get_text(separator="\n")

    # Normalize whitespace
    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    return "\n".join(lines)


# --------------------------------------------------
# 4. TEST ONE CHAPTER
# --------------------------------------------------

def main():

    print("Discovering chapters...\n")

    links = get_book_links()
    chapters = discover_chapters(links)

    if not chapters:
        raise ValueError("No chapters discovered.")

    first_chapter = chapters[0]
    page_title = first_chapter["title"]

    print("Selected chapter:", page_title)
    print("\nRetrieving rendered HTML...\n")

    html = get_chapter_html(page_title)

    print("HTML retrieved successfully!")
    print("HTML character count:", len(html))

    # Save rendered HTML for inspection
    html_path = "backend/data/raw/first_chapter_rendered.html"

    with open(html_path, "w", encoding="utf-8") as file:
        file.write(html)

    # Convert HTML to text
    text = html_to_text(html)

    print("\nText extraction successful!")
    print("Extracted character count:", len(text))

    print("\nFirst 2000 characters:\n")
    print(text[:2000])

    # Save extracted text
    text_path = "backend/data/raw/first_chapter.txt"

    with open(text_path, "w", encoding="utf-8") as file:
        file.write(text)

    print("\nRendered HTML saved to:", html_path)
    print("Extracted text saved to:", text_path)


if __name__ == "__main__":
    main()
