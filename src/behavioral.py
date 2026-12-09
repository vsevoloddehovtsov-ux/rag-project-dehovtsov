from rag import rag

tests = [
    ("What cryptographic technique does SecFormer use?",
     "2401.00793_0", ["smpc", "secure multi-party", "secure multiparty"]),
    ("Which algorithm updates weights in the proposed LLM pruning method?",
     "2401.02938_0", ["admm", "alternating direction method"]),
    ("Which methods does HyperNEO combine?",
     "2401.00688_0", ["dimensionality reduction"])
]

paraphrases = [
    "What secure computation approach is used by SecFormer?",
    "How are pruned LLM layer weights updated in the proposed method?"
]

def check(query, chunk_id, words):
    result = rag(query)
    answer = result["answer"].lower()
    passed = (result["status"] == "ok"
              and chunk_id in (result["cited_ids"] or [])
              and any(word in answer for word in words))

    print(query, flush=True)
    print(result["answer"], flush=True)
    print("Цитати:", result["cited_ids"], flush=True)
    return passed

results = []

for query, chunk_id, words in tests:
    passed = check(query, chunk_id, words)
    results.append(passed)
    print("MFT:", "PASS" if passed else "FAIL", flush=True)

for i, query in enumerate(paraphrases):
    _, chunk_id, words = tests[i]
    passed = check(query, chunk_id, words) and results[i]
    results.append(passed)
    print("INV:", "PASS" if passed else "FAIL", flush=True)

print(f"Пройдено тестів: {sum(results)}/{len(results)}")
