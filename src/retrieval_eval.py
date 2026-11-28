"""Retrieval-only evaluation: compare retrievers without calling the language model (Milestone 4).

  python -m src.retrieval_eval --split dev                  # A, B, H at k = 1, 3, 5, 8
  python -m src.retrieval_eval --split test --final         # held-out test (Milestone 4 formal evaluation)

Retrieval decides what the generator can see, and it costs milliseconds instead of ~1 minute per question,
so the retriever is chosen here on DEV and only then confirmed on test. Reports recall@k, MRR and
all-gold@5 (multi-hop) with bootstrap 95% intervals, and a paired comparison of each retriever with A.
Writes results/retrieval/<run_id>/{retrieval.json, retrieval.md} and logs one record to results/runs.jsonl.
"""
import argparse, json, time, uuid
from .common import ROOT, read_jsonl, log_run, sha256_file
from .metrics import recall_at_k, reciprocal_rank, all_gold_at_k
from .retrievers import get_retriever
from .run_eval import SPLIT_FILES, load_items
from .stats import mean, bootstrap_ci, paired_bootstrap_diff, mcnemar_exact

KS = (1, 3, 5, 8)


def per_item(retriever, items):
    rows = {}
    for it in items:
        ids = [h["chunk_id"] for h in retriever.search(it["question"], max(KS))]
        g = it["gold_chunk_ids"]
        rows[it["id"]] = {"retrieved": ids, "rr": reciprocal_rank(ids, g),
                          **{f"recall@{k}": recall_at_k(ids, g, k) for k in KS},
                          "all_gold@5": all_gold_at_k(ids, g, 5)}
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", required=True, choices=["dev", "test"])
    ap.add_argument("--final", action="store_true")
    ap.add_argument("--retrievers", default="A,B,H")
    a = ap.parse_args()
    items = [i for i in load_items(a.split, a.final) if i.get("gold_chunk_ids")]
    chunks = read_jsonl("data/processed/chunks.jsonl")
    conds = [c.strip() for c in a.retrievers.split(",")]
    res = {c: per_item(get_retriever(c, chunks), items) for c in conds}
    ids = [i["id"] for i in items]
    metrics = ["recall@1", "recall@3", "recall@5", "recall@8", "rr"]
    summary = {}
    for c in conds:
        s = {}
        for m in metrics:
            xs = [res[c][i][m] for i in ids]
            s[m] = {"mean": round(mean(xs), 3), "ci95": bootstrap_ci(xs)}
        mh = [res[c][i]["all_gold@5"] for i in ids if res[c][i]["all_gold@5"] is not None and
              next(it for it in items if it["id"] == i)["type"] == "multihop"]
        if mh:
            s["multihop_all_gold@5"] = {"mean": round(mean(mh), 3), "n": len(mh)}
        if c != conds[0]:
            base = conds[0]
            s["vs_" + base] = {m: paired_bootstrap_diff([res[base][i][m] for i in ids], [res[c][i][m] for i in ids])
                               for m in ("recall@1", "recall@5", "rr")}
            s["vs_" + base]["recall@1_mcnemar"] = mcnemar_exact([int(res[base][i]["recall@1"] == 1) for i in ids],
                                                                 [int(res[c][i]["recall@1"] == 1) for i in ids])
        summary[c] = s
    run_id = f"{time.strftime('%Y%m%d-%H%M%S')}-retr-{a.split}-{uuid.uuid4().hex[:4]}"
    out = ROOT / "results/retrieval" / run_id; out.mkdir(parents=True)
    json.dump({"split": a.split, "n_items": len(ids), "summary": summary, "per_item": res}, open(out / "retrieval.json", "w"), indent=1)
    lines = [f"# Retrieval-only evaluation {run_id} ({a.split}, n={len(ids)} items with gold passages)", "",
             "| retriever | " + " | ".join(metrics).replace("rr", "MRR") + " |", "|---|" + "---|" * len(metrics)]
    for c in conds:
        lines.append(f"| {c} | " + " | ".join(f"{summary[c][m]['mean']:.3f} [{summary[c][m]['ci95'][0]:.2f}, {summary[c][m]['ci95'][1]:.2f}]"
                                            for m in metrics) + " |")
    for c in conds[1:]:
        v = summary[c]["vs_" + conds[0]]
        lines.append(f"\n{c} - {conds[0]}: recall@1 {v['recall@1']['diff']:+.3f} {v['recall@1']['ci95']}, "
                     f"recall@5 {v['recall@5']['diff']:+.3f} {v['recall@5']['ci95']}, MRR {v['rr']['diff']:+.3f} {v['rr']['ci95']}; "
                     f"rank-1 McNemar: {v['recall@1_mcnemar']}")
    lines += ["", "| item | " + " | ".join(f"{c} gold rank" for c in conds) + " |", "|---|" + "---|" * len(conds)]
    for i in ids:
        lines.append(f"| {i} | " + " | ".join(str(round(1 / res[c][i]['rr'])) if res[c][i]["rr"] else ">8" for c in conds) + " |")
    (out / "retrieval.md").write_text("\n".join(lines), encoding="utf-8")
    rid = log_run("retrieval_eval", {"split": a.split, "items_sha256": sha256_file(ROOT / SPLIT_FILES[a.split]),
                                     "retrievers": conds, "results_dir": f"results/retrieval/{run_id}",
                                     "summary": {c: {m: summary[c][m]["mean"] for m in metrics} for c in conds}})
    print("\n".join(lines)); print(f"\nSaved to results/retrieval/{run_id}  (run {rid})")


if __name__ == "__main__":
    main()
