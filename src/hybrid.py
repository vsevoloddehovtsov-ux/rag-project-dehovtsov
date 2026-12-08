import sys
from dense import dense_search
from sparse import sparse_search

def hybrid_search(query, k=5):
    scores = {}
    chunks = {}

    dense = dense_search(query, k)
    sparse = sparse_search(query, k)

    for results in [dense, sparse]:
        for rank, chunk in enumerate(results, 1):
            id = chunk["chunk_id"]
            chunks[id] = chunk
            scores[id] = scores.get(id, 0) + 1 / (60 + rank)

    ids = sorted(scores, key=scores.get, reverse=True)[:k]
    result = []

    for id in ids:
        chunk = chunks[id].copy()
        chunk["score"] = scores[id]
        result.append(chunk)

    return result

if __name__ == "__main__":
    query = " ".join(sys.argv[1:]) or input("Запит: ")
    for chunk in hybrid_search(query):
        print(chunk["chunk_id"], round(chunk["score"], 5))
        print(chunk["text"])
        print()
