import sys
import chromadb
from pathlib import Path
from sentence_transformers import SentenceTransformer

data = Path(__file__).resolve().parents[1] / "data"
client = chromadb.PersistentClient(path=str(data / "chroma"))
collection = client.get_collection("arxiv", embedding_function=None)
model = SentenceTransformer("all-MiniLM-L6-v2")

query = " ".join(sys.argv[1:])
if not query:
    query = input("Запит: ")

vector = model.encode(query, normalize_embeddings=True)
result = collection.query(query_embeddings=[vector.tolist()], n_results=5)

for i in range(len(result["ids"][0])):
    print(result["ids"][0][i], round(1 - result["distances"][0][i], 4))
    print(result["documents"][0][i])
    print()
