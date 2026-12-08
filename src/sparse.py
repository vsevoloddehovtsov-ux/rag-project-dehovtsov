import json
import re
import sys
from pathlib import Path
from rank_bm25 import BM25Okapi

data = Path(__file__).resolve().parents[1] / "data"

with (data / "chunks.jsonl").open(encoding="utf-8") as f:
    chunks = [json.loads(line) for line in f]

words = [re.findall(r"\w+", c["text"].lower()) for c in chunks]
bm25 = BM25Okapi(words)

def sparse_search(query, k=5):
    scores = bm25.get_scores(re.findall(r"\w+", query.lower()))
    indices = scores.argsort()[::-1][:k]
    result = []

    for i in indices:
        chunk = chunks[i].copy()
        chunk["score"] = float(scores[i])
        result.append(chunk)

    return result

if __name__ == "__main__":
    query = " ".join(sys.argv[1:]) or input("Запит: ")
    for chunk in sparse_search(query):
        print(chunk["chunk_id"], round(chunk["score"], 4))
        print(chunk["text"])
        print()
