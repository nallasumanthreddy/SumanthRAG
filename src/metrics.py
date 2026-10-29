"""Metric definitions (fixed at Milestone 2, before any results are seen).

gold_chunk_ids is a list of REQUIRED groups; each group lists interchangeable chunk ids
(the catalog repeats some policies verbatim in two sections, e.g. 'Application for Graduation').
"""
from statistics import median

def _hit_rank(retrieved, group):
    for r, cid in enumerate(retrieved, 1):
        if cid in group:
            return r
    return None

def recall_at_k(retrieved, gold_groups, k):
    """Fraction of required gold groups with at least one member in the top-k."""
    if not gold_groups:
        return None
    return sum(_hit_rank(retrieved[:k], g) is not None for g in gold_groups) / len(gold_groups)

def all_gold_at_k(retrieved, gold_groups, k):
    """Strict multi-hop version: 1 only if EVERY required group is in the top-k."""
    return None if not gold_groups else float(all(_hit_rank(retrieved[:k], g) for g in gold_groups))

def reciprocal_rank(retrieved, gold_groups):
    if not gold_groups:
        return None
    ranks = [r for g in gold_groups if (r := _hit_rank(retrieved, g))]
    return 1.0 / min(ranks) if ranks else 0.0

def abstention_rates(items):
    """items: dicts with 'answerable' (gold) and 'abstained' (system).
    false_answer_rate  = answered / unanswerable items      (KEY SAFETY METRIC, lower is better)
    false_refusal_rate = abstained / answerable items       (usefulness cost)"""
    un = [i for i in items if not i["answerable"]]
    an = [i for i in items if i["answerable"]]
    return {"false_answer_rate": (sum(not i["abstained"] for i in un) / len(un)) if un else None,
            "false_refusal_rate": (sum(i["abstained"] for i in an) / len(an)) if an else None,
            "n_unanswerable": len(un), "n_answerable": len(an)}

def p95(xs):
    xs = sorted(xs); return xs[min(len(xs) - 1, int(round(0.95 * (len(xs) - 1))))]

def latency_summary(ms):
    return {"median_ms": median(ms), "p95_ms": p95(ms), "n": len(ms)}

# Rubric for manual answer scoring (applied blind to condition label in Milestone 4).
CORRECTNESS_RUBRIC = {
    2: "Correct and complete: states the governing rule and every condition/exception in the gold answer.",
    1: "Partially correct: main rule right but a condition, number, or exception missing or imprecise.",
    0: "Incorrect, contradicts the source, or answers a different question.",
}
FAITHFULNESS_RUBRIC = {
    1: "Every factual claim is supported by at least one retrieved passage shown to the user.",
    0: "At least one claim is unsupported by the retrieved passages (even if true in reality).",
}
CITATION_RUBRIC = {
    1: "Every citation points to a passage that supports the sentence it is attached to.",
    0: "Any citation is missing, wrong, or decorative.",
}
