import pprint
from storage import Storage
from transformer import tokenize_and_normalize

storage = Storage(restart=False)
pp = pprint.PrettyPrinter(indent=2, width=110)

docs = storage.get_documents()
all_normalized_tokens = set()

print(f"=== DOCUMENTS ({len(docs)}) ===")
for doc in docs:
    content = doc.get("content", "")
    tokens = tokenize_and_normalize(content)
    all_normalized_tokens.update(tokens)

    print(f"_id: {doc.get('_id')}")
    print(f"url: {doc.get('url')}")
    print(f"facultyName: {doc.get('facultyName')}")
    #print(f"norm: {doc.get('norm')}")
    print(f"content ({len(content)} chars): {content}")
    print(f"tokens ({len(tokens)}): {tokens}")
    print("-" * 60)

index_entries = list(storage.inverted_index.find({}).sort("term", 1))
print(f"\n=== INVERTED INDEX ({len(index_entries)} terms) ===")
for entry in index_entries:
    pp.pprint(entry)

sorted_normalized_tokens = sorted(all_normalized_tokens)
print(f"\n=== ALL NORMALIZED TOKENS ({len(sorted_normalized_tokens)} unique) ===")
for token in sorted_normalized_tokens:
    print(token)