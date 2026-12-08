import re
import sys

def validate_citations(answer, chunks):
    if answer.strip().lower().rstrip(".") == "not enough information":
        return []

    citations = re.findall(r"\[([^\[\]]*)\]", answer)

    if not citations:
        return None

    for c in citations:
        if not re.fullmatch(r"[0-9]+", c) or not 1 <= int(c) <= len(chunks):
            return None

    return [chunks[int(c) - 1]["chunk_id"] for c in citations]

if __name__ == "__main__":
    from generate import generate_answer
    from hybrid import hybrid_search

    query = " ".join(sys.argv[1:]) or input("Запит: ")
    chunks = hybrid_search(query, 5)
    answer = generate_answer(query, chunks)
    print(answer)

    ids = validate_citations(answer, chunks)

    if ids is None:
        print("Увага: відповідь не підтверджена коректними посиланнями.")
    elif ids:
        print("Цитовані чанки:", ", ".join(ids))
    else:
        print("Модель відмовилася від відповіді.")
