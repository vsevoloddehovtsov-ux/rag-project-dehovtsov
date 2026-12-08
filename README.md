# RAG-система пошуку інформації в наукових публікаціях

Навчальний проєкт для пошуку відповідей на запитання з машинного навчання за анотаціями статей arXiv. Варіант Б.

Корпус: 1000 анотацій статей категорії cs.LG за 2024 рік (запланований обсяг). Джерело: [arXiv Dataset](https://www.kaggle.com/datasets/Cornell-University/arxiv). Ліцензія метаданих — CC0 1.0; ліцензії статей перевіряються окремо.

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

Моделі завантажуються з Hugging Face під час першого використання. На цьому етапі виконано лише проєктування, запуск RAG-системи ще не передбачено.

## Структура

- `src/` — програмний код.
- `config/` — налаштування.
- `reports/lab-1/` — проєктна документація.

[Опис проєкту та архітектура](reports/lab-1/report.md)
