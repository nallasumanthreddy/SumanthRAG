"""Uncertainty helpers for small evaluation sets (Milestone 4).

With 10 dev and 40 test items a point estimate alone says little, so every comparison reports:
  - a percentile bootstrap 95% interval for each condition's mean (items resampled with replacement)
  - a PAIRED bootstrap interval for the difference between two conditions (same resampled items for both)
  - an exact McNemar test for binary per-item outcomes (only discordant items carry information)
Seeded, so the intervals in the report can be reproduced exactly.
"""
import random
from math import comb

SEED = 13
B = 10000


def mean(xs):
    return sum(xs) / len(xs) if xs else None


def bootstrap_ci(xs, b=B, seed=SEED, alpha=0.05):
    if not xs:
        return None
    rng = random.Random(seed); n = len(xs)
    ms = sorted(sum(xs[rng.randrange(n)] for _ in range(n)) / n for _ in range(b))
    return [round(ms[int(alpha / 2 * b)], 3), round(ms[int((1 - alpha / 2) * b) - 1], 3)]


def paired_bootstrap_diff(xs, ys, b=B, seed=SEED, alpha=0.05):
    """CI for mean(ys) - mean(xs) over the same items. xs, ys: equal-length per-item scores."""
    assert len(xs) == len(ys) and xs
    rng = random.Random(seed); n = len(xs)
    ds = []
    for _ in range(b):
        idx = [rng.randrange(n) for _ in range(n)]
        ds.append(sum(ys[i] - xs[i] for i in idx) / n)
    ds.sort()
    return {"diff": round(mean(ys) - mean(xs), 3),
            "ci95": [round(ds[int(alpha / 2 * b)], 3), round(ds[int((1 - alpha / 2) * b) - 1], 3)]}


def mcnemar_exact(xs, ys):
    """Two-sided exact McNemar p for binary outcomes (0/1) on the same items."""
    b_ = sum(1 for x, y in zip(xs, ys) if x == 1 and y == 0)
    c_ = sum(1 for x, y in zip(xs, ys) if x == 0 and y == 1)
    n = b_ + c_
    if n == 0:
        return {"baseline_only": 0, "new_only": 0, "p": 1.0}
    p = min(1.0, 2 * sum(comb(n, k) for k in range(0, min(b_, c_) + 1)) / 2 ** n)
    return {"baseline_only": b_, "new_only": c_, "p": round(p, 4)}
