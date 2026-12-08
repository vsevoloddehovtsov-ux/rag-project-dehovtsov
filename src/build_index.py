import json
import numpy as np
import chromadb
from pathlib import Path

data = Path(__file__).resolve().parents[1] / "data"

with (data / "chunks.jsonl").open(encoding="utf-8") as f:
    chunks = [json.loads(line) for line in f]

vectors = np.load(data / "embeddings.npy")
path = data / "chroma"

client = chromadb.PersistentClient(path=str(path))
collection = client.get_or_create_collection(
    name="arxiv",
    embedding_function=None,
    configuration={"hnsw": {"space": "cosine"}}
)

collection.upsert(
    ids=[c["chunk_id"] for c in chunks],
    embeddings=vectors.tolist(),
    documents=[c["text"] for c in chunks],
    metadatas=[{
        "doc_id": c["doc_id"],
        "title": c["title"],
        "url": c["url"],
        "chunk_number": c["chunk_number"]
    } for c in chunks]
)

size = sum(f.stat().st_size for f in path.rglob("*") if f.is_file())

print("Векторів:", collection.count())
print("Розмірність:", vectors.shape[1])
print("Розмір індексу (МБ):", round(size / 1024**2, 2))
