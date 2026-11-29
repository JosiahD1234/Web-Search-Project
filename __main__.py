from crawler import crawler
from storage import Storage

SEED = "https://www.cpp.edu/engineering/ce/index.shtml"
NUM_PAGES = 13


def main():
    pages = crawler(SEED, NUM_PAGES)
    print("Crawled pages count:", len(pages))
    storage = Storage(restart=True)

    for page in pages:
        html_str = page.html.text if hasattr(page.html, "text") else str(page.html)
        storage.store_page(page.url, page.facultyName, html_str)

    storage.calculate_doc_norms()
    print(f"Indexed {len(storage.get_documents())} faculty pages.")


if __name__ == "__main__":
    main()
