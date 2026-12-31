
from bs4 import BeautifulSoup

HTML_PATH = "backend/data/raw/first_chapter_rendered.html"


def main():
    with open(HTML_PATH, "r", encoding="utf-8") as file:
        html = file.read()

    soup = BeautifulSoup(html, "html.parser")

    content = soup.select_one(".mw-parser-output")

    if content is None:
        raise ValueError("Main chapter content was not found.")

    book_content = content.select_one(".prp-pages-output")

    if book_content is None:
        raise ValueError("ProofreadPage content was not found.")

    print("PROOFREADPAGE INTERNAL STRUCTURE\n")

    for index, element in enumerate(
        book_content.find_all(recursive=False),
        start=1
    ):
        text = element.get_text(" ", strip=True)

        print(f"\n{index}. TAG: {element.name}")
        print("   CLASS:", element.get("class"))
        print("   ID:", element.get("id"))
        print("   TEXT:", text[:250])

    print("\n\nPARAGRAPH AND TEXT ELEMENTS\n")

    for selector in ["p", "div", "span", "br", "hr", "a"]:
        elements = book_content.select(selector)

        print(f"\n{selector}: {len(elements)} elements")

        for element in elements[:8]:
            print("  ", element.get_text(" ", strip=True)[:200])


if __name__ == "__main__":
    main()
