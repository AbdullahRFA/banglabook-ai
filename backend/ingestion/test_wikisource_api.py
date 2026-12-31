
import requests


# 1. MediaWiki API endpoint
API_URL = "https://bn.wikisource.org/w/api.php"

# 2. Exact title of our selected book
BOOK_TITLE = "কপালকুণ্ডলা (বঙ্কিমচন্দ্র চট্টোপাধ্যায়, ১৮৭০)"


# 3. Parameters that describe what information we need
params = {
    "action": "query",
    "titles": BOOK_TITLE,
    "prop": "links",
    "plnamespace": 0,
    "pllimit": "max",
    "format": "json",
    "formatversion": 2,
}

# 4. Identify our application to the Wikimedia server
headers = {
    "User-Agent": "BanglaBookAI/0.1 (educational project)"
}


def main():
    # 5. Send the request to Wikisource
    response = requests.get(
        API_URL,
        params=params,
        headers=headers,
        timeout=30
    )

    # 6. Raise an error if the request failed
    response.raise_for_status()

    # 7. Convert the JSON response into a Python dictionary
    data = response.json()

    # 8. Extract the page information
    pages = data["query"]["pages"]
    page = pages[0]

    print("Book title:", page.get("title"))
    print("Page ID:", page.get("pageid"))

    # 9. Extract links found on the book page
    links = page.get("links", [])

    print("\nTotal links retrieved:", len(links))
    print("\nFirst 10 links:\n")

    for index, link in enumerate(links[:10], start=1):
        print(f"{index}. {link['title']}")

    # 10. Check whether the API has more results
    if "continue" in data:
        print("\nMore results are available through API pagination.")
    else:
        print("\nNo additional results indicated by the API.")


if __name__ == "__main__":
    main()
