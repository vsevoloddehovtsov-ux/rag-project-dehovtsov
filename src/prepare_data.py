import json
import re
import html
import random
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parents[1]
data = root / "data"
report = root / "reports" / "lab-2"
source = data / "arxiv_raw.jsonl"

def clean(text):
    text = html.unescape(text)
    text = re.sub(r"</?[A-Za-z][A-Za-z0-9]*(?:\s+[^<>]*?)?\s*/?>", " ", text)
    return " ".join(text.split())

def save_jsonl(path, rows):
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

def main():
    data.mkdir(exist_ok=True)
    report.mkdir(parents=True, exist_ok=True)
    if not source.exists():
        raise SystemExit(f"Run python src/download_data.py to create {source}")

    raw = []
    with source.open(encoding="utf-8") as f:
        for line in f:
            item = json.loads(line)
            if item["published"].startswith("2024") and "cs.LG" in item["categories"].split():
                raw.append(item)
                if len(raw) == 1000:
                    break
    if len(raw) < 1000:
        raise SystemExit("Fewer than 1000 matching documents")

    docs = []
    chunks = []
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
        words = text.split()
        for number, start in enumerate(range(0, len(words), 210)):
            chunks.append({
                "doc_id": doc["doc_id"],
                "chunk_id": f"{doc['doc_id']}_{number}",
                "chunk_number": number,
                "title": doc["title"],
                "text": " ".join(words[start:start + 250]),
                "url": doc["url"]
            })
            if start + 250 >= len(words):
                break

    if len(docs) < 500:
        raise SystemExit("Too few documents after cleaning")

    save_jsonl(data / "documents.jsonl", docs)
    save_jsonl(data / "chunks.jsonl", chunks)

    counts = Counter()
    for doc in docs:
        counts.update(re.findall(r"[a-z]+", doc["text"].lower()))
    top = counts.most_common(20)
    average = sum(len(c["text"].split()) for c in chunks) / len(chunks)
    sample = random.Random(42).sample(docs, 10)
    review = ["# Ручна перевірка 10 документів", "",
              "Перегляньте наведені тексти та запишіть власні спостереження.", ""]
    for doc in sample:
        review += [f"## {doc['doc_id']} — {doc['title']}", "",
                   doc["url"], "", doc["text"], "",
                   "Спостереження: ", ""]
    (report / "sample-review.md").write_text("\n".join(review), encoding="utf-8")

    card = f"""# Data card

## Джерело та ліцензія
Офіційний arXiv API:
https://info.arxiv.org/help/api/user-manual.html
Умови використання: https://info.arxiv.org/help/api/tou.html

Метадані та анотації — CC0 1.0.
Повні тексти статей не використовуються.
Відібрано перші 1000 записів категорії cs.LG, поданих у 2024 році, у порядку зростання дати подання.

## Статистика
- Документів до очищення: {len(raw)}
- Документів після очищення: {len(docs)}
- Видалено документів: {len(raw) - len(docs)}
- Кількість чанків: {len(chunks)}
- Середній розмір чанка: {average:.2f} слів
- Розмір чанка: до 250 слів
- Перекриття: 40 слів (16%)

## Топ-20 слів
| Слово | Кількість |
|---|---:|
"""
    card += "\n".join(f"| {word} | {count} |" for word, count in top)
    card += """

## Обмеження
Корпус містить лише англомовні або переважно англомовні анотації з категорії cs.LG за 2024 рік. Повні тексти, таблиці та рисунки відсутні. Вибірка охоплює початкову частину 2024 року, а не рівномірно весь рік; API може повертати оновлені версії анотацій. Короткі анотації утворюють один чанк. Частоти слів наведено без видалення стоп-слів.

## Ручна перевірка
10 випадкових документів наведено у sample-review.md. Спостереження необхідно записати після їх перегляду.
"""
    (report / "data-card.md").write_text(card, encoding="utf-8")
    print("Documents before cleaning:", len(raw))
    print("Documents after cleaning:", len(docs))
    print("Chunks:", len(chunks))
    print("Average chunk size:", round(average, 2))
    print("Top 20:", top)
    print("Review:", report / "sample-review.md")

if __name__ == "__main__":
    main()
