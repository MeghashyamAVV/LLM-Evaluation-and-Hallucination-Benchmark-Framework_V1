"""Re-score the original saved answers on correctness (no model needed)."""
import json

from benchmark_data import load_samples
from metrics import final_answer, is_correct

samples = {s["question"]: s for s in load_samples()[:20]}
scores = {}
for r in json.load(open("eval_results.json")):
    s = samples[r["question"]]
    scores.setdefault(r["strategy"], []).append(is_correct(final_answer(r["generated_answer"]), s["facts"], True))
for name, v in scores.items():
    print(f"{name:<30} {sum(v)}/{len(v)}")
