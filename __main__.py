import sys
from crawler import crawler
from storage import Storage
from ranking import search

SEED = "https://www.cpp.edu/engineering/ce/index.shtml"
NUM_PAGES = 13


def main(args):
    # Based on command-line args, determine whether to crawl and index OR
    # run the search engine by accepting a user query
    if len(args)==1 and args[0] == "crawl":
        storage = Storage(restart=True)
        pages = crawler(SEED, NUM_PAGES)
        print("Crawled pages count:", len(pages))

        for page in pages:
            html_str = page.html.text if hasattr(page.html, "text") else str(page.html)
            storage.store_page(page.url, page.facultyName, html_str)

        storage.calculate_doc_norms()
        print(f"Indexed {len(storage.get_documents())} faculty pages.")

    elif len(args)==0 or args[0] == "search":
        storage = Storage(restart=False)
        query = input("Write your query: ")
        results = search(storage, query)
        print(results)


if __name__ == "__main__":
    main(sys.argv[1:])
