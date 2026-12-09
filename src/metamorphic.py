from hybrid import hybrid_search
from generate import generate_answer
from validate import validate_citations

tests = [
    ("How does SecFormer accelerate privacy-preserving inference for Transformer models?",
     "How does SecFormer make private Transformer inference faster?",
     "2401.00793_0"),
    ("How can ADMM be used to update the weights of pruned large language models?",
     "How does ADMM update pruned LLM weights?",
     "2401.02938_0"),
    ("How can soft community memberships in hypergraphs be visualized?",
     "How does HyperNEO visualize overlapping hypergraph communities?",
     "2401.00688_0")
]

def check(query, chunk_id):
    chunks = hybrid_search(query, 5)
    hit = int(chunk_id in [c["chunk_id"] for c in chunks])
    answer = generate_answer(query, chunks[:3])
    ids = set(validate_citations(answer, chunks[:3]) or [])
    print(query, flush=True)
    print(answer, flush=True)
    print("Цитати:", sorted(ids), flush=True)
    return hit, ids

before = after = stable = 0
overlaps = []

for q1, q2, chunk_id in tests:
    r1, ids1 = check(q1, chunk_id)
    r2, ids2 = check(q2, chunk_id)

    before += r1
    after += r2
    stable += int(r1 == r2)

    common = ids1 & ids2
    union = ids1 | ids2
    overlap = len(common) / len(union) if union else 0
    overlaps.append(overlap)

    print("Recall@5:", r1, "->", r2)
    print("Спільні чанки:", sorted(common))
    print("Jaccard:", round(overlap, 4), flush=True)

print("Recall@5 до:", round(before / len(tests), 4))
print("Recall@5 після:", round(after / len(tests), 4))
print("Інваріантність пошуку:", round(stable / len(tests), 4))
print("Середній Jaccard:", round(sum(overlaps) / len(tests), 4))
