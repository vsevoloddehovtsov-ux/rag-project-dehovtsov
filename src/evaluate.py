import json
import chromadb
from pathlib import Path
from sentence_transformers import SentenceTransformer

root = Path(__file__).resolve().parents[1]
client = chromadb.PersistentClient(path=str(root / "data/chroma"))
collection = client.get_collection("arxiv", embedding_function=None)
model = SentenceTransformer("all-MiniLM-L6-v2")

with (root / "tests/eval-set.jsonl").open(encoding="utf-8") as f:
    tests = [json.loads(line) for line in f]

vectors = model.encode([t["query"] for t in tests], normalize_embeddings=True)
best = (0, 0)
best_ef = 50

for ef in [50, 100, 200]:
    collection.modify(configuration={"hnsw": {"ef_search": ef}})
    r5 = 0
    r10 = 0

    for test, vector in zip(tests, vectors):
        ids5 = collection.query(query_embeddings=[vector.tolist()], n_results=5)["ids"][0]
        ids10 = collection.query(query_embeddings=[vector.tolist()], n_results=10)["ids"][0]

        if test["chunk_id"] in ids5:
            r5 += 1
        if test["chunk_id"] in ids10:
            r10 += 1

    print("ef_search:", ef)
    print("Recall@5:", r5 / len(tests))
    print("Recall@10:", r10 / len(tests))

    if (r5, r10) > best:
        best = (r5, r10)
        best_ef = ef

collection.modify(configuration={"hnsw": {"ef_search": best_ef}})
print("Найкращий ef_search:", best_ef)
