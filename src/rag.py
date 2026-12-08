import sys
import json
from hybrid import hybrid_search
from generate import generate_answer
from validate import validate_citations

def rag(query):
    chunks = hybrid_search(query, 5)[:3]
    answer = generate_answer(query, chunks)
    ids = validate_citations(answer, chunks)

    status = "ok"
    if ids is None:
        status = "unverified"
    elif not ids:
        status = "refused"

    return {
        "query": query,
        "answer": answer,
        "status": status,
        "cited_ids": ids,
        "sources": [
            {"number": i, "chunk_id": c["chunk_id"], "url": c["url"]}
            for i, c in enumerate(chunks, 1)
        ]
    }

if __name__ == "__main__":
    query = " ".join(sys.argv[1:]) or input("Запит: ")
    result = rag(query)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["status"] == "unverified":
        print("Увага: відповідь не підтверджена коректними посиланнями.")
