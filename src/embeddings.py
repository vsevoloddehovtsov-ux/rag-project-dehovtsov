import json
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer

data = Path(__file__).resolve().parents[1] / "data"

with (data / "chunks.jsonl").open(encoding="utf-8") as f:
    chunks = [json.loads(line) for line in f]

model = SentenceTransformer("all-MiniLM-L6-v2")
texts = [chunk["text"] for chunk in chunks]
vectors = model.encode(texts, normalize_embeddings=True, show_progress_bar=True)

np.save(data / "embeddings.npy", vectors)

print(vectors.shape)
