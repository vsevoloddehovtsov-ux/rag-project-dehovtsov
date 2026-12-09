import json
from pathlib import Path
from hybrid import hybrid_search
from generate import generate_answer
from validate import validate_citations

path = Path(__file__).resolve().parents[1] / "tests/gold-set.jsonl"

with path.open(encoding="utf-8") as f:
    tests = [json.loads(line) for line in f]

hits = valid = refused = positive = negative = 0

for i, test in enumerate(tests, 1):
    query = test["query"]
    chunks = hybrid_search(query, 5)
    found = {c["chunk_id"] for c in chunks}

    if test["type"] == "negative":
        negative += 1
    else:
        positive += 1
        hits += bool(found.intersection(test["chunk_ids"]))

    answer = generate_answer(query, chunks[:3])
    ids = validate_citations(answer, chunks[:3])

    valid += bool(ids)
    if test["type"] == "negative" and ids == []:
        refused += 1

    print(f"{i}/{len(tests)}: {query}", flush=True)
    print(answer, flush=True)
    print("Цитати:", ids, flush=True)

print("Recall@5:", round(hits / positive, 4))
print("Валідні цитати:", round(valid / len(tests), 4))
print("Коректні відмови:", round(refused / negative, 4))
