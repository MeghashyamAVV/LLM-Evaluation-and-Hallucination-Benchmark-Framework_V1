"""Scoring functions. All are pure, so they can be unit tested without a model."""
import random
import re

ABSTAIN = ("not found in context", "not in the context", "not mentioned", "not provided",
           "not stated", "does not mention", "does not say", "does not specify",
           "cannot determine", "cannot be determined", "unable to determine", "no information",
           "i don't know", "i do not know", "i don't have", "i do not have", "couldn't find",
           "could not find", "not specified", "does not provide", "doesn't provide",
           "doesn't mention", "doesn't say", "not enough information", "no mention")


def abstained(answer: str) -> bool:
    text = answer.lower().replace("\u2019", "'")
    return any(p in text for p in ABSTAIN)


def has_facts(answer: str, facts: list) -> bool:
    """facts is a list of groups; every group needs one of its variants in the answer."""
    text = answer.lower().replace(",", "")
    return all(
        any(re.search(rf"(?<!\w){re.escape(v.lower().replace(',', ''))}(?!\w)", text) for v in group)
        for group in facts
    )


def is_correct(answer: str, facts: list, answerable: bool) -> bool:
    if answer.startswith("ERROR"):
        return False
    if not answerable:
        return abstained(answer)
    # A right answer followed by a stray "Not found in context" still counts.
    return has_facts(answer, facts)


def final_answer(answer: str) -> str:
    """Keep only the text after the last 'Final answer:' marker, if there is one."""
    parts = re.split(r"final answer\s*:", answer, flags=re.IGNORECASE)
    return parts[-1].strip(" *\n") or answer


def bootstrap_ci(values: list, n: int = 2000, seed: int = 0) -> tuple:
    """95% confidence interval for the mean."""
    rng = random.Random(seed)
    means = sorted(sum(rng.choices(values, k=len(values))) / len(values) for _ in range(n))
    return means[int(0.025 * n)], means[int(0.975 * n) - 1]


def paired_difference(a: dict, b: dict) -> tuple:
    """Mean of b minus a over shared question ids, with a 95% interval."""
    diffs = [b[k] - a[k] for k in sorted(a.keys() & b.keys())]
    low, high = bootstrap_ci(diffs)
    return sum(diffs) / len(diffs), low, high
