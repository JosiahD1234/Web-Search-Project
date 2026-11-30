import math
from transformer import tokenize_and_normalize

# Calculate the TF-IDF weight of a term
# Both query and document weights use the same formula.
def calculate_tfidf(tf, idf):
    if tf == 0:
        return 0
    return (1 + math.log10(tf)) * idf


# Rank documents using the Vector Space Model
def rank_documents(storage, query):
    query_frequencies = storage.get_term_frequencies(query)
    N = len(storage.get_documents())

    if N == 0 or not query_frequencies:
        return []

    scores = {}
    query_norm = 0

    # Find documents containing each query term
    for term, frequency in query_frequencies.items():
        entry = storage.get_term_in_index(term)
        if entry is None or not entry["postings"]:
            continue

        postings = entry["postings"]
        df = len(postings)
        idf = math.log10(N / df)
        query_weight = calculate_tfidf(frequency, idf)
        query_norm += query_weight ** 2

        # Calculate the dot product for each matching document
        for posting in postings:
            doc_id = posting["docId"]
            doc_weight = calculate_tfidf(posting["tf"], idf)
            scores[doc_id] = scores.get(doc_id, 0) + query_weight * doc_weight

    query_norm = math.sqrt(query_norm)
    results = []

    # Normalize the scores using cosine similarity
    for doc_id, dot_product in scores.items():
        document = storage.get_document(doc_id)
        if document is None:
            continue

        if "norm" not in document:
            raise ValueError("Run calculate_doc_norms() before ranking.")

        doc_norm = document["norm"]
        score = 0
        if query_norm > 0 and doc_norm > 0:
            score = dot_product / (query_norm * doc_norm)

        results.append({
            "docId": doc_id,
            "score": score,
            "facultyName": document["facultyName"],
            "url": document["url"],
            "content": document["content"]
        })

    # Sort by highest score first, then by document ID for ties
    results.sort(key=lambda result: (-result["score"], str(result["docId"])))
    return results


# Return a short excerpt around the first matching query term
def generate_snippet(storage, content, query):
    query_terms = storage.get_term_frequencies(query)
    words = content.split()
    start = 0

    for i, word in enumerate(words):
        word_terms = storage.get_term_frequencies(word)
        if any(term in query_terms for term in word_terms):
            start = max(0, i - 8)
            break

    return " ".join(words[start:start + 25])


# Return five ranked documents per page
def search(storage, query, page=1):
    if page < 1:
        raise ValueError("Page number must be at least 1.")

    results = rank_documents(storage, query)
    print(results)
    start = (page - 1) * 5
    page_results = results[start:start + 5]

    for result in page_results:
        result["snippet"] = generate_snippet(storage, result["content"], query)
        del result["content"]

    return page_results
