"""Run the benchmark: python main.py --models llama3.2 --judge llama3.1:8b --runs 3"""
import argparse
import json
import random

from benchmark_data import load_samples
from evaluator import run
from report import summarize


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--models", nargs="+", default=["llama3.2"])
    p.add_argument("--judge", help="model that checks whether answers are supported by context")
    p.add_argument("--runs", type=int, default=1, help="repeats per question, each with its own seed")
    p.add_argument("--limit", type=int, help="random subset, for a quick trial run")
    p.add_argument("--out", default="results_v1.json")
    a = p.parse_args()

    samples = load_samples()
    if a.limit:
        samples = random.Random(0).sample(samples, min(a.limit, len(samples)))
    rows = run(samples, a.models, a.judge, a.runs)
    with open(a.out, "w") as f:
        json.dump(rows, f, indent=2)
    for category in [None] + sorted({r["category"] for r in rows}):
        print(f"\n== {category or 'all'} ==")
        table = summarize(rows, category)
        print(table.to_string(index=False) if len(table) else "No successful calls. Is Ollama running?")


if __name__ == "__main__":
    main()
