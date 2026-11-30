from flask import Flask, jsonify, request
from flask_cors import CORS
from crawler import crawler
from storage import Storage
from ranking import search as rank_search

SEED = "https://www.cpp.edu/engineering/ce/index.shtml"
NUM_PAGES = 13

app = Flask(__name__)
CORS(app)

@app.route("/api/crawl", methods=["POST"])
def crawl_and_index():
    storage = Storage(restart=True)
    pages = crawler(SEED, NUM_PAGES)
    print("Crawled pages count:", len(pages))

    for page in pages:
        html_str = page.html.text if hasattr(page.html, "text") else str(page.html)
        storage.store_page(page.url, page.facultyName, html_str)

    storage.calculate_doc_norms()
    output = f"Indexed {len(storage.get_documents())} faculty pages."
    print(output)
    return jsonify(output)

@app.route("/api/search")
def search():
    query = request.args.get('query')
    if query is None:
        return None

    try:
        page = int(request.args.get('page', '1'))
    except ValueError:
        return jsonify({"error": "Page must be a positive integer."}), 400
    if page < 1:
        return jsonify({"error": "Page must be a positive integer."}), 400

    storage = Storage(restart=False)
    results = rank_search(storage, query, page)
    # Jsonify doesn't automatically serialize ObjectId
    for i in range(len(results)):
        results[i]["docId"] = str(results[i]["docId"])
    return jsonify(results)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
