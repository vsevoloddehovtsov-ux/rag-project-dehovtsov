import sys
from transformers import AutoTokenizer, AutoModelForCausalLM
from hybrid import hybrid_search

path = r"D:\Python\PythonProject7\models\qwen2.5-3b"
tokenizer = AutoTokenizer.from_pretrained(path, local_files_only=True)
model = AutoModelForCausalLM.from_pretrained(
    path, torch_dtype="auto", device_map="auto", local_files_only=True
)

def generate_answer(query, chunks):
    context = "\n\n".join(f"[{i}] {c['text']}" for i, c in enumerate(chunks, 1))
    messages = [
        {"role": "system", "content": "Answer in 1-2 short sentences using only the context. End each factual sentence with a source number like [1]. If the context is insufficient, say: Not enough information."},
        {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {query}"}
    ]

    prompt = tokenizer.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True
    )
    inputs = tokenizer(prompt, return_tensors="pt", add_special_tokens=False).to(model.device)
    output = model.generate(**inputs, max_new_tokens=40, do_sample=False)
    return tokenizer.decode(output[0][inputs.input_ids.shape[1]:], skip_special_tokens=True)

if __name__ == "__main__":
    query = " ".join(sys.argv[1:]) or input("Запит: ")
    chunks = hybrid_search(query, 5)
    print(generate_answer(query, chunks))

    for i, chunk in enumerate(chunks, 1):
        print(f"[{i}] {chunk['chunk_id']} {chunk['url']}")
