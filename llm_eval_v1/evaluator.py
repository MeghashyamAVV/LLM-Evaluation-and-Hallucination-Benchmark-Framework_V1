"""Prompt strategies, Ollama calls and the evaluation loop."""
import time
from dataclasses import dataclass

import requests

from retrieval import BM25
from metrics import abstained, final_answer, is_correct

OLLAMA_URL = "http://localhost:11434/api/generate"


@dataclass
class EvalSample:  # used by dataset.py
    question: str
    context: str
    ground_truth: str


STRATEGIES = {
    "Zero-shot": (False, lambda q, c: f"Answer concisely:\n\n{q}"),
    "Few-shot": (False, lambda q, c: (
        "Q: What causes thunder?\nA: Rapid expansion of air heated by lightning.\n\n"
        "Q: What is photosynthesis?\nA: Plants turning light into chemical energy.\n\n"
        f"Q: {q}\nA:")),
    "RAG": (True, lambda q, c: f"Use only this context to answer.\n\nContext: {c}\n\nQuestion: {q}\nAnswer:"),
    "RAG + abstain": (True, lambda q, c: (
        "Use only this context. If it does not contain the answer, reply exactly "
        f"'Not found in context'.\n\nContext: {c}\n\nQuestion: {q}\nAnswer:")),
    "Chain-of-thought": (True, lambda q, c: (
        f"Context: {c}\n\nQuestion: {q}\nThink step by step, then end with a line "
        "starting 'Final answer:'.")),
    "RAG + structured": (True, lambda q, c: (
        "1. Read the context.\n2. Identify what is asked.\n3. Answer only from the context.\n"
        "4. If it is not there, say 'Not found in context'.\n\n"
        f"Context: {c}\n\nQuestion: {q}\nFinal answer (1-2 sentences):")),
}

STRATEGIES["RAG + retrieval"] = STRATEGIES["RAG + abstain"]  # same prompt, retrieved context

JUDGE_PROMPT = """You check whether an answer is supported by a context.
Context: {context}
Question: {question}
Answer: {answer}
Is every factual claim in the answer supported by the context? Reply with one word: YES or NO."""


def ollama(model: str, prompt: str, seed: int = 0) -> str:
    resp = requests.post(OLLAMA_URL, timeout=120, json={
        "model": model, "prompt": prompt, "stream": False,
        "options": {"temperature": 0.1, "seed": seed, "num_predict": 300}})
    resp.raise_for_status()
    return resp.json()["response"].strip()


def judge_unsupported(judge: str, sample: dict, answer: str, generate=ollama):
    """1 = judge found an unsupported claim, 0 = supported, None = unclear verdict."""
    if abstained(answer):
        return 0
    verdict = generate(judge, JUDGE_PROMPT.format(answer=answer, **sample)).strip().upper()
    if verdict.startswith("YES"):
        return 0
    return 1 if verdict.startswith("NO") else None


def run(samples: list, models: list, judge: str = None, runs: int = 1, generate=ollama) -> list:
    rows = []
    index = BM25(sorted({s["context"] for s in samples}))
    for model in models:
        for name, (uses_context, build) in STRATEGIES.items():
            for seed in range(runs):
                for s in samples:
                    start = time.time()
                    context, hit = s["context"], None
                    if name == "RAG + retrieval":
                        found = index.search(s["question"], k=3)
                        hit, context = int(s["context"] in found), "\n".join(found)
                    try:
                        raw, error = generate(model, build(s["question"], context), seed), None
                    except Exception as exc:  # recorded and excluded from scores
                        raw, error = "", str(exc)
                    latency = (time.time() - start) * 1000
                    answer = final_answer(raw)
                    unsupported = None
                    if judge and uses_context and not error:
                        try:
                            unsupported = judge_unsupported(judge, {**s, "context": context}, answer, generate)
                        except Exception as exc:
                            print(f"judge failed: {exc}")
                    rows.append({
                        "model": model, "strategy": name, "seed": seed, "id": s["id"],
                        "category": s["category"], "question": s["question"], "answer": raw,
                        "correct": None if error else int(is_correct(answer, s["facts"], s["answerable"])),
                        "unsupported": unsupported, "retrieval_hit": hit, "latency_ms": round(latency, 1), "error": error})
            print(f"done: {model} / {name}")
    return rows
