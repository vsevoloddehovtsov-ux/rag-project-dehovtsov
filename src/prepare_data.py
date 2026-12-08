import json
import re
import html
import random
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parents[1]
data = root / "data"
source = data / "arxiv_raw.jsonl"
report = root / "reports" / "lab-2"


def clean(text):
    text = html.unescape(text)
    text = re.sub(r"</?[A-Za-z][A-Za-z0-9]*(?:\s+[^<>]*?)?\s*/?>", " ", text)
    return " ".join(text.split())


def save(path, rows):
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def main():
    report.mkdir(parents=True, exist_ok=True)

    with source.open(encoding="utf-8") as f:
        raw = [json.loads(line) for line in f]

    docs = []
    chunks = []
    counts = Counter()

    for item in raw:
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
        number = 0

        for i in range(0, len(words), 210):
            chunk = doc.copy()
            chunk["text"] = " ".join(words[i:i + 250])
            chunk["chunk_id"] = doc["doc_id"] + "_" + str(number)
            chunk["chunk_number"] = number
            chunks.append(chunk)
            number += 1

            if i + 250 >= len(words):
                break

    if len(docs) < 500:
        raise SystemExit("Too few documents")

    save(data / "documents.jsonl", docs)
    save(data / "chunks.jsonl", chunks)

    top = counts.most_common(20)
    avg = sum(len(c["text"].split()) for c in chunks) / len(chunks)

    random.seed(42)
    sample = random.sample(docs, 10)

    if not (report / "sample-review.md").exists():
        with (report / "sample-review.md").open("w", encoding="utf-8") as f:
            f.write("# Ручна перевірка 10 документів\n\n")
            for doc in sample:
                f.write(f"## {doc['doc_id']} — {doc['title']}\n\n")
                f.write(doc["url"] + "\n\n")
                f.write(doc["text"] + "\n\nСпостереження: \n\n")

    with (report / "data-card.md").open("w", encoding="utf-8") as f:
        f.write(f"""# Data card

Джерело: https://info.arxiv.org/help/api/user-manual.html
Ліцензія метаданих та анотацій: CC0 1.0.
Умови: https://info.arxiv.org/help/api/tou.html

Категорія cs.LG, перші 1000 статей за датою подання у 2024 році.

## Статистика
- Документів до очищення: {len(raw)}
- Документів після очищення: {len(docs)}
- Видалено документів: {len(raw) - len(docs)}
- Кількість чанків: {len(chunks)}
- Середній розмір чанка: {avg:.2f} слів
- Розмір чанка: 250 слів
- Перекриття: 40 слів (16%)

## Топ-20 слів
| Слово | Кількість |
|---|---:|
""")
        for word, count in top:
            f.write(f"| {word} | {count} |\n")
        f.write("\n## Обмеження\n")
        f.write("Лише анотації, переважно англійською мовою. ")
        f.write("Вибірка охоплює початок 2024 року. Стоп-слова не видалялися.\n")
        f.write("\nРучна перевірка: sample-review.md.\n")

    print("Documents before cleaning:", len(raw))
    print("Documents after cleaning:", len(docs))
    print("Chunks:", len(chunks))
    print("Average chunk size:", round(avg, 2))
    print("Top 20:", top)
    print("Review:", report / "sample-review.md")


if __name__ == "__main__":
    main()
