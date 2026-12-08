import json
import re
import html
import random
from collections import Counter
from pathlib import Path

data = Path(__file__).resolve().parents[1] / "data"

def clean(text):
    text = html.unescape(text)
    text = re.sub(r"</?[A-Za-z][A-Za-z0-9]*(?:\s+[^<>]*?)?\s*/?>", " ", text)
    return " ".join(text.split())

def save(name, rows):
    with (data / name).open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

with (data / "arxiv_raw.jsonl").open(encoding="utf-8") as f:
    raw = [json.loads(line) for line in f]

docs = []
chunks = []
counts = Counter()

for item in raw:
    if not item["published"].startswith("2024") or "cs.LG" not in item["categories"].split():
        continue
    text = clean(item["abstract"])
    if len(text) < 100:
        continue

    doc = {
        "doc_id": item["id"],
        "title": clean(item["title"]),
        "text": text,
        "url": "https://arxiv.org/abs/" + item["id"]
    }
    docs.append(doc)
    counts.update(re.findall(r"[a-z]+", text.lower()))
    words = text.split()

    for n, i in enumerate(range(0, len(words), 210)):
        chunk = doc.copy()
        chunk["chunk_id"] = doc["doc_id"] + "_" + str(n)
        chunk["chunk_number"] = n
        chunk["text"] = " ".join(words[i:i + 250])
        chunks.append(chunk)
        if i + 250 >= len(words):
            break

if len(docs) < 500:
    raise SystemExit("Недостатньо документів")

save("documents.jsonl", docs)
save("chunks.jsonl", chunks)

random.seed(42)
with (data / "sample.txt").open("w", encoding="utf-8") as f:
    for doc in random.sample(docs, 10):
        f.write(doc["doc_id"] + " " + doc["title"] + "\n")
        f.write(doc["url"] + "\n" + doc["text"] + "\n\n")

print("До очищення:", len(raw))
print("Після очищення:", len(docs))
print("Чанків:", len(chunks))
print("Середній розмір:", round(sum(len(c["text"].split()) for c in chunks) / len(chunks), 2))

for word, count in counts.most_common(20):
    print(word, count)
