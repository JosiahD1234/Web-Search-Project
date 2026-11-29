
    
  
import math
import string
import unittest

from ranking import rank_documents, search


# Small replacement for Storage so we can test without MongoDB.
class TestStorage:
    def __init__(self, texts):
        self.documents = {}
        self.index = {}

        for doc_id, content in enumerate(texts, 1):
            self.documents[doc_id] = {
                "_id": doc_id,
                "facultyName": "Faculty " + str(doc_id),
                "url": "https://example.com/faculty/" + str(doc_id),
                "content": content,
                "norm": 0
            }

            for term, tf in self.get_term_frequencies(content).items():
                if term not in self.index:
                    self.index[term] = {"term": term, "postings": []}
                self.index[term]["postings"].append({"docId": doc_id, "tf": tf})

        # Calculate full document norms using the lecture formula.
        N = len(self.documents)
        for entry in self.index.values():
            idf = math.log10(N / len(entry["postings"]))
            for posting in entry["postings"]:
                weight = (1 + math.log10(posting["tf"])) * idf
                self.documents[posting["docId"]]["norm"] += weight ** 2
        for document in self.documents.values():
            document["norm"] = math.sqrt(document["norm"])

    def get_term_frequencies(self, text):
        text = text.lower().translate(str.maketrans("", "", string.punctuation))
        frequencies = {}
        for word in text.split():
            frequencies[word] = frequencies.get(word, 0) + 1
        return frequencies

    def get_documents(self):
        return list(self.documents.values())

    def get_document(self, doc_id):
        return self.documents.get(doc_id)

    def get_term_in_index(self, term):
        return self.index.get(term)


class RankingTests(unittest.TestCase):
    def setUp(self):
        self.storage = TestStorage([
            "earthquake bridge",
            "earthquake concrete",
            "traffic"
        ])

    def test_multi_term(self):
        results = rank_documents(self.storage, "earthquake bridge")
        self.assertEqual([r["docId"] for r in results], [1, 2])
        self.assertAlmostEqual(results[0]["score"], 1.0)
        # Only earthquake overlaps with document 2.
        a = math.log10(3 / 2)
        b = math.log10(3)
        self.assertAlmostEqual(results[1]["score"], a*a / (a*a + b*b))

    def test_single_term(self):
        results = rank_documents(self.storage, "traffic")
        self.assertEqual([r["docId"] for r in results], [3])
        self.assertAlmostEqual(results[0]["score"], 1.0)

    def test_tie(self):
        results = rank_documents(self.storage, "earthquake")
        self.assertEqual([r["docId"] for r in results], [1, 2])
        self.assertAlmostEqual(results[0]["score"], results[1]["score"])

    def test_unknown_term(self):
        self.assertEqual(rank_documents(self.storage, "earthquake unknown"),
                         rank_documents(self.storage, "earthquake"))
        self.assertEqual(rank_documents(self.storage, "unknown"), [])

    def test_empty_query(self):
        self.assertEqual(rank_documents(self.storage, ""), [])

    def test_case_and_punctuation(self):
        self.assertEqual(rank_documents(self.storage, "EARTHQUAKE!"),
                         rank_documents(self.storage, "earthquake"))

    def test_repeated_query_term(self):
        once = rank_documents(self.storage, "earthquake bridge")
        twice = rank_documents(self.storage, "earthquake earthquake bridge")
        self.assertLess(twice[0]["score"], once[0]["score"])
        self.assertGreater(twice[1]["score"], once[1]["score"])

    def test_zero_norm(self):
        storage = TestStorage(["engineering", "engineering"])
        results = rank_documents(storage, "engineering")
        self.assertEqual(len(results), 2)
        self.assertEqual([r["score"] for r in results], [0, 0])

    def test_pagination(self):
        storage = TestStorage(["bridge"] * 7 + ["traffic"])
        first = search(storage, "bridge", 1)
        second = search(storage, "bridge", 2)
        self.assertEqual([r["docId"] for r in first], [1, 2, 3, 4, 5])
        self.assertEqual([r["docId"] for r in second], [6, 7])
        self.assertEqual(search(storage, "bridge", 3), [])

    def test_snippet(self):
        storage = TestStorage(["intro " * 35 + "earthquake bridge", "traffic"])
        result = search(storage, "earthquake")[0]
        self.assertIn("earthquake", result["snippet"])
        self.assertLessEqual(len(result["snippet"].split()), 25)
        self.assertIn("url", result)
        self.assertIn("facultyName", result)

    def test_missing_norm(self):
        del self.storage.documents[1]["norm"]
        with self.assertRaises(ValueError):
            rank_documents(self.storage, "bridge")


if __name__ == "__main__":
    unittest.main(verbosity=2)

