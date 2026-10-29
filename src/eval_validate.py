"""Validate evaluation files and enforce leakage controls.

  python -m src.eval_validate                    # schema + leakage checks on eval/questions_*.jsonl
  python -m src.eval_validate --check-absent "parking fine amount"   # is a topic really absent?
  python -m src.eval_validate --lock             # record SHA-256 of the test file (freeze it)
"""
import argparse, json, re, sys
from pathlib import Path
from .common import ROOT, read_jsonl, sha256_file

REQUIRED = {"id": str, "split": str, "type": str, "question": str, "gold_answer": str,
            "gold_chunk_ids": list, "answerable": bool, "expected_behavior": str, "written_on": str}
TYPES = {"single", "multihop", "unanswerable", "nearmiss"}
BEHAVIOR = {"answer", "abstain", "refer"}
DEMO_QUERIES = ["how many graduate credit hours can i transfer in from another university",
                "what is the parking fine for parking in a faculty space", "can i take a semester off",
                "what is the last day to drop a fall class with a w",
                "what gre score do i need for the mba program", "what time does the cafeteria open on sunday"]

def norm(q): return " ".join(re.findall(r"[a-z0-9]+", q.lower()))
def jacc(a, b):
    A, B = set(norm(a).split()), set(norm(b).split()); return len(A & B) / max(1, len(A | B))

def load(split):
    p = ROOT / f"eval/questions_{split}.jsonl"
    return read_jsonl(f"eval/questions_{split}.jsonl") if p.exists() and p.stat().st_size else []

def validate():
    ids = {c["chunk_id"] for c in read_jsonl("data/processed/chunks.jsonl")}
    dev, test = load("dev"), load("test"); errs = []
    for it in dev + test:
        for k, t in REQUIRED.items():
            if not isinstance(it.get(k), t): errs.append(f'{it.get("id")}: field {k} missing/wrong type')
        if it.get("type") not in TYPES: errs.append(f'{it["id"]}: bad type')
        if it.get("expected_behavior") not in BEHAVIOR: errs.append(f'{it["id"]}: bad expected_behavior')
        for g in it.get("gold_chunk_ids", []):
            for cid in g:
                if cid not in ids: errs.append(f'{it["id"]}: unknown chunk {cid}')
        if it.get("answerable") and not it.get("gold_chunk_ids"): errs.append(f'{it["id"]}: answerable but no gold chunks')
        if any(jacc(it["question"], d) > 0.6 for d in DEMO_QUERIES): errs.append(f'{it["id"]}: too close to a demo query (leakage)')
    for t in test:                                    # dev/test separation
        for d in dev:
            if jacc(t["question"], d["question"]) > 0.6: errs.append(f'{t["id"]} ~ {d["id"]}: dev/test near-duplicate')
    lock = ROOT / "eval/LOCK.json"
    if lock.exists() and test:
        want = json.load(open(lock))["test_sha256"]
        if sha256_file(ROOT / "eval/questions_test.jsonl") != want: errs.append("TEST SET CHANGED AFTER LOCK")
    print(f"dev={len(dev)} test={len(test)} errors={len(errs)}"); [print(" -", e) for e in errs]
    return not errs

def check_absent(phrase):
    C = read_jsonl("data/processed/chunks.jsonl")
    terms = [t for t in norm(phrase).split() if len(t) > 3]
    hits = [(c["chunk_id"], sum(t in norm(c["body"]) for t in terms)) for c in C]
    hits = sorted([h for h in hits if h[1]], key=lambda h: -h[1])[:8]
    print(f"terms={terms}\nchunks containing any term: {hits}\n"
          "Read the top chunks: if any states the answer, the item is NOT unanswerable (reclassify as near-miss or answerable).")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--check-absent"); ap.add_argument("--lock", action="store_true")
    a = ap.parse_args()
    if a.check_absent: check_absent(a.check_absent); sys.exit()
    ok = validate()
    if a.lock and ok:
        json.dump({"test_sha256": sha256_file(ROOT / "eval/questions_test.jsonl")}, open(ROOT / "eval/LOCK.json", "w"), indent=2)
        print("test set locked")
    sys.exit(0 if ok else 1)
