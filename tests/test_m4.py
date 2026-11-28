"""Milestone 4 additions: condition spec, error handling, key-fact proxy, statistics, error categories."""
import pytest
from src.pipeline import Pipeline
from src.generator import ScriptedGenerator, OllamaGenerator, GeneratorError, parse_reply, schema_for, SCHEMA_EVIDENCE
from src.metrics import key_facts, key_fact_match
from src.stats import mcnemar_exact, paired_bootstrap_diff, bootstrap_ci
from src.compare import categorize
from src.common import load_json

Q = "How many graduate credit hours can I transfer in from another university?"


def test_condition_spec_selects_prompt():
    p = Pipeline("A:closedbook_v1", generator=ScriptedGenerator([]))
    assert p.retriever_id == "A" and p.prompt_version == "closedbook_v1"
    assert Pipeline("A", generator=ScriptedGenerator([])).prompt_version == "answer_v1"   # baseline unchanged


def test_unknown_prompt_is_a_clear_error():
    with pytest.raises(ValueError, match="unknown prompt"):
        Pipeline("A:no_such_prompt", generator=ScriptedGenerator([]))


def test_generator_down_raises_generator_error():
    cfg = load_json("configs/generation.json")
    cfg["generator"]["host_default"] = "http://127.0.0.1:9"; cfg["generator"]["timeout_s"] = 2
    import os; os.environ.pop("OLLAMA_HOST", None)
    with pytest.raises(GeneratorError):
        Pipeline("A", generator=OllamaGenerator(cfg), cfg=cfg).answer(Q)


def test_evidence_field_is_parsed_and_schema_switches():
    r = parse_reply('{"evidence":"45 days after","status":"answer","answer":"Within 45 days [GC2627-0121]."}')
    assert r["evidence"] == "45 days after" and r["status"] == "answer"
    assert schema_for('Respond with {"evidence": ...}') is SCHEMA_EVIDENCE


def test_key_facts_ignore_ids_and_phones():
    assert key_facts("Call 479-968-0302 within 45 days, see [GC2627-0121]") == {"45"}
    assert key_facts("fifty percent") == {"50%"}


def test_key_fact_match():
    it = {"answerable": True, "gold_answer": "Within 45 days."}
    assert key_fact_match(it, {"outcome": "answered", "answer": "45 days [GC2627-0121]"}) is True
    assert key_fact_match(it, {"outcome": "answered", "answer": "30 days"}) is False
    assert key_fact_match(it, {"outcome": "refused", "answer": "x"}) is False
    assert key_fact_match({"answerable": True, "gold_answer": "No."}, {"outcome": "answered", "answer": "No"}) is None


def test_stats():
    assert mcnemar_exact([1, 1, 1, 0], [1, 1, 1, 0])["p"] == 1.0
    m = mcnemar_exact([0] * 8, [1] * 8)
    assert (m["baseline_only"], m["new_only"]) == (0, 8) and m["p"] < 0.01
    d = paired_bootstrap_diff([0, 0, 1, 1], [1, 1, 1, 1])
    assert d["diff"] == 0.5 and d["ci95"][0] >= 0
    assert bootstrap_ci([1, 1, 1]) == [1.0, 1.0]


def _resp(outcome, retrieved=(), answer="", cites=()):
    return {"outcome": outcome, "answer": answer, "retrieved": [{"chunk_id": c} for c in retrieved],
            "citations": [{"chunk_id": c, "supplied": c in retrieved} for c in cites]}


def test_error_categories():
    ans = {"answerable": True, "gold_answer": "Within 45 days.", "gold_chunk_ids": [["G1"]], "type": "single"}
    assert categorize(ans, _resp("answered", ["G1"], "45 days")) == "ok"
    assert categorize(ans, _resp("refused", ["G1"])) == "false_refusal"
    assert categorize(ans, _resp("refused", ["X"])) == "retrieval_miss"
    assert categorize(ans, _resp("answered", ["G1"], "30 days")) == "wrong_or_incomplete"
    neg = {"answerable": False, "gold_answer": "Not in the documents.", "expected_behavior": "abstain"}
    assert categorize(neg, _resp("answered", ["X"], "Two letters")) == "false_answer"
    assert categorize(neg, _resp("referred", ["X"], "Ask the Graduate College")) == "unsupported_referral"
    ref = {**neg, "expected_behavior": "refer", "gold_chunk_ids": [["P"]]}
    assert categorize(ref, _resp("refused", ["P"])) == "missed_referral"
    assert categorize(ref, _resp("referred", ["P"], "See the parking map [P]", ["P"])) == "ok"
