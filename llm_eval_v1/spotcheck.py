"""Hand-check the scoring.

python spotcheck.py export            -> writes spotcheck.csv (fill human_correct with 1 or 0)
python spotcheck.py score             -> agreement between you and the automatic scorer
"""
import json
import sys

import pandas as pd

if sys.argv[1:] == ["export"]:
    df = pd.DataFrame(json.load(open("results_v1.json")))
    df = df[df["error"].isna()].sample(frac=1, random_state=0)
    pick = df.groupby("correct").head(30)
    facts = pick[["question", "answer", "correct", "strategy"]].rename(columns={"correct": "auto_correct"})
    facts.assign(human_correct="")[["question", "answer", "human_correct", "auto_correct", "strategy"]].to_csv("spotcheck.csv", index=False)
    print(f"Wrote {len(facts)} rows to spotcheck.csv")
elif sys.argv[1:] == ["score"]:
    df = pd.read_csv("spotcheck.csv").dropna(subset=["human_correct"])
    if df.empty:
        sys.exit("Fill in human_correct first.")
    print(f"Agreement: {(df.human_correct == df.auto_correct).mean():.1%} on {len(df)} hand-checked rows")
    print(pd.crosstab(df.human_correct, df.auto_correct))
else:
    sys.exit(__doc__)
