# RAG-система пошуку інформації в наукових публікаціях

Навчальний проєкт для пошуку відповідей на запитання з машинного навчання за анотаціями статей arXiv. Варіант Б.

Корпус: 1000 анотацій статей категорії cs.LG за 2024 рік (запланований обсяг). Джерело: [arXiv API](https://info.arxiv.org/help/api/user-manual.html). Ліцензія метаданих та анотацій — CC0 1.0 ([умови використання](https://info.arxiv.org/help/api/tou.html)).

## Технології

Python 3.11, ChromaDB, sentence-transformers (all-MiniLM-L6-v2), Qwen2.5-3B-Instruct через Transformers.

## Встановлення

```bash
git clone https://github.com/vsevoloddehovtsov-ux/rag-project-dehovtsov.git
cd rag-project-dehovtsov
python -m venv .venv
```

Активація середовища у Windows: `.venv\Scripts\activate`. У Linux/macOS: `source .venv/bin/activate`.

```bash
python -m pip install chromadb sentence-transformers "transformers>=4.37" torch accelerate
```

Моделі завантажуються з Hugging Face під час першого використання. Запуск повної RAG-системи ще не передбачено.

## Збір даних

```bash
python src/download_data.py
```

Скрипт отримує 1000 анотацій через arXiv API, зберігає їх у `data/arxiv_raw.jsonl`, виконує очищення, чанкування та формує data card. Додаткові бібліотеки для цього етапу не потрібні.

## Структура

- `src/` — програмний код.
- `config/` — налаштування.
- `reports/lab-1/` — проєктна документація.

[Звіт лабораторної роботи 1](reports/lab-1/)

[Data card](reports/lab-2/data-card.md)
