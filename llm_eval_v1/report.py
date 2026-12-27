"""Turns raw rows into a summary table with confidence intervals."""
import pandas as pd

from metrics import bootstrap_ci, paired_difference


def summarize(rows: list, category: str = None) -> pd.DataFrame:
    df = pd.DataFrame(rows)
    if category:
        df = df[df["category"] == category]
    out = []
    for (model, strategy), g in df.groupby(["model", "strategy"], sort=False):
        ok = g[g["error"].isna()]
        if ok.empty:
            continue
        per_q = ok.groupby("id")["correct"].mean()  # average repeated runs first
        low, high = bootstrap_ci(list(per_q))
        judged = ok["unsupported"].dropna()
        row = {"model": model, "strategy": strategy, "questions": len(per_q),
               "accuracy": round(per_q.mean(), 3), "ci_low": round(low, 3), "ci_high": round(high, 3),
               "unsupported_rate": round(judged.mean(), 3) if len(judged) else None,
               "p50_ms": round(ok["latency_ms"].median()),
               "p95_ms": round(ok["latency_ms"].quantile(0.95)),
               "retrieval_hit": round(ok["retrieval_hit"].dropna().mean(), 3) if ok["retrieval_hit"].notna().any() else None,
               "errors": int(g["error"].notna().sum())}
        base = df[(df["model"] == model) & (df["strategy"] == "Zero-shot") & df["error"].isna()]
        if strategy != "Zero-shot" and not base.empty:
            diff, lo, hi = paired_difference(base.groupby("id")["correct"].mean().to_dict(), per_q.to_dict())
            row["vs_zero_shot"] = f"{diff:+.2f} [{lo:+.2f}, {hi:+.2f}]"
        out.append(row)
    return pd.DataFrame(out)
