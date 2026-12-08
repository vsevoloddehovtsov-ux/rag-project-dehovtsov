import sys
import chromadb
from pathlib import Path
from sentence_transformers import SentenceTransformer

data = Path(__file__).resolve().parents[1] / "data"
client = chromadb.PersistentClient(path=str(data / "chroma"))
collection = client.get_collection("arxiv", embedding_function=None)
model = SentenceTransformer("all-MiniLM-L6-v2")

def dense_search(query, k=5):
    vector = model.encode(query, normalize_embeddings=True)
    result = collection.query(query_embeddings=[vector.tolist()], n_results=k)
    chunks = []

    for i in range(len(result["ids"][0])):
        chunks.append({
            "chunk_id": result["ids"][0][i],
            "text": result["documents"][0][i],
            "score": 1 - result["distances"][0][i],
            "url": result["metadatas"][0][i]["url"]
        })

    return chunks

if __name__ == "__main__":
    query = " ".join(sys.argv[1:]) or input("Запит: ")
    for chunk in dense_search(query):
        print(chunk["chunk_id"], round(chunk["score"], 4))
        print(chunk["text"])
        print()
