
import re
from bs4 import BeautifulSoup


def html_to_text(html):
    """
    Convert rendered Wikisource chapter HTML into readable text.
    Preserve paragraphs, headings, and poetry line breaks.
    """

    soup = BeautifulSoup(html, "html.parser")

    content = soup.select_one(".mw-parser-output")

    if content is None:
        raise ValueError("Main chapter content was not found.")

    book_content = content.select_one(".prp-pages-output")

    if book_content is None:
        raise ValueError("ProofreadPage content was not found.")

    # Remove metadata, navigation and non-printing elements.
    for element in book_content.select(
        ".wikisource-header-template, .wst-dhr, .wst-nop, .__nop"
    ):
        element.decompose()

    # Remove HTML resources and styling.
    for element in book_content.select("style, link, script"):
        element.decompose()

    text_blocks = []

    # Process only the direct children of the book content.
    for element in book_content.find_all(recursive=False):

        if element.name == "p":
            text = element.get_text(" ", strip=True)

        elif element.name == "div" and (
            "wst-center" in element.get("class", [])
            or "wst-right" in element.get("class", [])
        ):
            text = element.get_text(" ", strip=True)

        elif element.name == "div" and (
            "wst-block-center" in element.get("class", [])
        ):
            text = element.get_text("\n", strip=True)

        else:
            continue

        # Normalize invisible and unusual whitespace characters.
        text = text.replace("\u200b", "")
        text = text.replace("\xa0", " ")

        # Remove unnecessary spaces without destroying line breaks.
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r" *\n *", "\n", text)

        text = text.strip()

        if text:
            text_blocks.append(text)

    return "\n\n".join(text_blocks)
