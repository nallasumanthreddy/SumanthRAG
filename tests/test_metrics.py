"""Synthetic sanity tests for metric code (no real evaluation questions are used here)."""
from src.metrics import recall_at_k, all_gold_at_k, reciprocal_rank, abstention_rates

def test_recall_with_alternative_ids():
    gold = [["X-1", "X-9"]]                       # either duplicate counts
    assert recall_at_k(["A", "X-9", "B"], gold, 1) == 0
    assert recall_at_k(["A", "X-9", "B"], gold, 3) == 1

def test_multihop_strict_vs_partial():
    gold = [["A"], ["B"]]
    assert recall_at_k(["A", "C", "D"], gold, 3) == 0.5
    assert all_gold_at_k(["A", "C", "D"], gold, 3) == 0.0

def test_mrr():
    assert reciprocal_rank(["Q", "R", "A"], [["A"]]) == 1 / 3
    assert reciprocal_rank(["Q"], [["A"]]) == 0.0
    assert reciprocal_rank(["Q"], []) is None

def test_abstention():
    items = [{"answerable": False, "abstained": False}, {"answerable": False, "abstained": True},
             {"answerable": True, "abstained": True}, {"answerable": True, "abstained": False}]
    r = abstention_rates(items)
    assert r["false_answer_rate"] == 0.5 and r["false_refusal_rate"] == 0.5
