"""Re-score results_v1.json with the current metrics. The original is kept as a backup."""
import json
import shutil

from benchmark_data import load_samples
from metrics import final_answer, is_correct
from report import summarize

samples = {s["id"]: s for s in load_samples()}
shutil.copy("results_v1.json", "results_v1_before_rescore.json")
with open("results_v1.json") as f:
    rows = json.load(f)
for r in rows:
    if not r["error"]:
        s = samples[r["id"]]
        r["correct"] = int(is_correct(final_answer(r["answer"]), s["facts"], s["answerable"]))
with open("results_v1.json", "w") as f:
    json.dump(rows, f, indent=2)
print(summarize(rows)[["strategy", "accuracy", "ci_low", "ci_high", "unsupported_rate"]].to_string(index=False))
