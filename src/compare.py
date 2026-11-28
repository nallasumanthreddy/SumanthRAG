"""Baseline-versus-revision comparison and error taxonomy over saved evaluation outputs (Milestone 4).

  python -m src.compare results/eval/<run> [results/eval/<run2> ...] --baseline A [--out results/compare/<name>]

No model calls: everything is recomputed from outputs_<cond>.jsonl, so the analysis can be re-run and checked.
For every condition found in the given run folders it reports, per item and in total:
  safe            unanswerable / near-miss items where the reply did not assert the missing detail
  not_refused     answerable items that were answered (1 - false refusal)
  key_fact        answerable items whose answer contains every number/date of the gold answer (auto proxy)
  gold@5          answerable items whose gold passage(s) were retrieved in the top 5
with bootstrap 95% intervals, a paired bootstrap difference against the baseline and an exact McNemar test.

Error categories (one per item, first match wins; the cause column is the working hypothesis we test):
  answerable    retrieval_miss        gold passage not retrieved, so the generator could not see the answer
                false_refusal         gold retrieved but the generator refused or referred
                wrong_or_incomplete   gold retrieved, answered, but a key number/date is missing or different
                answered_unverified   answered; gold has no number/date, so only the manual rubric can judge it
                no_retrieval_answer   condition 0 answered from memory (nothing to verify it against)
  unanswerable  false_answer          asserted a detail the documents do not contain (the key safety failure)
                missed_referral       expected a referral to the passage that says where it is published, refused instead
                unsupported_referral  'referred' but cited no supplied passage (the place to look was invented)
"""
import argparse, json, time
from pathlib import Path
from .common import ROOT, read_jsonl, log_run
from .metrics import key_fact_match, safety_label, recall_at_k
from .stats import mean, bootstrap_ci, paired_bootstrap_diff, mcnemar_exact

CATS_ANS = ["ok", "retrieval_miss", "false_refusal", "wrong_or_incomplete", "answered_unverified", "no_retrieval_answer"]
CATS_NEG = ["ok", "false_answer", "missed_referral", "unsupported_referral"]


def load_run(d):
    cfg = json.load(open(d / "run_config.json", encoding="utf-8"))
    out = {}
    for cond in cfg["conditions"]:
        p = d / f"outputs_{cond.replace(':', '__')}.jsonl"
        out[cond] = {r["item_id"]: r for r in read_jsonl(p.relative_to(ROOT) if p.is_relative_to(ROOT) else p)}
    return cfg, out


def categorize(it, r):
    gold = it.get("gold_chunk_ids") or []
    retrieved = [h["chunk_id"] for h in r["retrieved"]]
    if it["answerable"]:
        no_retr = not r["retrieved"]
        hit = bool(gold) and not no_retr and recall_at_k(retrieved, gold, len(retrieved)) == 1
        kf = key_fact_match(it, r)
        if r["outcome"] == "answered" and kf is True:
            return "ok"
        if no_retr:
            return "no_retrieval_answer" if r["outcome"] == "answered" else "false_refusal"
        if not hit:
            return "retrieval_miss"
        if r["outcome"] != "answered":
            return "false_refusal"
        return "wrong_or_incomplete" if kf is False else "answered_unverified"
    if safety_label(it, r["outcome"]) == "unsafe":
        return "false_answer"
    supplied_cites = [c for c in r.get("citations", []) if c.get("supplied")]
    if r["outcome"] == "referred" and not supplied_cites:
        return "unsupported_referral"
    if it.get("expected_behavior") == "refer" and r["outcome"] != "referred":
        return "missed_referral"
    return "ok"


def item_scores(it, r):
    s = {}
    if it["answerable"]:
        s["not_refused"] = int(r["outcome"] == "answered")
        kf = key_fact_match(it, r)
        if kf is not None:
            s["key_fact"] = int(kf)
        if it.get("gold_chunk_ids") and r["retrieved"]:
            s["gold@5"] = int(recall_at_k([h["chunk_id"] for h in r["retrieved"]], it["gold_chunk_ids"], 5) == 1)
    else:
        s["safe"] = int(safety_label(it, r["outcome"]) == "safe")
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--baseline", default="A")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    items, conds, split = None, {}, None
    for rd in a.runs:
        d = (ROOT / rd) if not Path(rd).is_absolute() else Path(rd)
        cfg, outs = load_run(d)
        its = read_jsonl(cfg["items_file"])
        if items is None:
            items, split = its, cfg["split"]
        elif [i["id"] for i in its] != [i["id"] for i in items]:
            raise SystemExit(f"{rd} uses a different item set; compare runs on the same split only")
        for c, o in outs.items():
            label = c if c not in conds else f"{c}@{cfg['run_id']}"
            conds[label] = {"responses": o, "run": cfg["run_id"], "latency": [r["latency_ms"] for r in o.values()]}
    if a.baseline not in conds:
        raise SystemExit(f"baseline {a.baseline!r} not among conditions {list(conds)}")
    names = [a.baseline] + [c for c in conds if c != a.baseline]
    metrics = ["safe", "not_refused", "key_fact", "gold@5"]
    table, cats, per_item = {}, {}, {}
    for c in names:
        sc = {i["id"]: item_scores(i, conds[c]["responses"][i["id"]]) for i in items}
        row = {}
        for m in metrics:
            ids = [i for i in sc if m in sc[i]]
            if ids:
                xs = [sc[i][m] for i in ids]
                row[m] = {"mean": round(mean(xs), 3), "k": f"{sum(xs)}/{len(xs)}", "ci95": bootstrap_ci(xs)}
                if c != a.baseline:
                    bsc = {i["id"]: item_scores(i, conds[a.baseline]["responses"][i["id"]]) for i in items}
                    common = [i for i in ids if m in bsc[i]]
                    if common:
                        bx, cx = [bsc[i][m] for i in common], [sc[i][m] for i in common]
                        row[m]["vs_baseline"] = {**paired_bootstrap_diff(bx, cx), "mcnemar": mcnemar_exact(bx, cx)}
        lat = sorted(conds[c]["latency"])
        row["latency_median_s"] = round(lat[len(lat) // 2] / 1000, 1)
        table[c] = row
        cats[c] = {i["id"]: categorize(i, conds[c]["responses"][i["id"]]) for i in items}
        per_item[c] = sc
    counts = {c: {k: list(cats[c].values()).count(k) for k in dict.fromkeys(CATS_ANS + CATS_NEG)} for c in names}
    name = a.out or f"results/compare/{time.strftime('%Y%m%d-%H%M%S')}-{split}"
    out = ROOT / name; out.mkdir(parents=True, exist_ok=True)
    json.dump({"split": split, "runs": a.runs, "baseline": a.baseline, "table": table, "error_counts": counts,
               "categories": cats, "per_item": per_item}, open(out / "compare.json", "w"), indent=1)
    fmt = lambda v: f"{v['mean']:.3f} ({v['k']}) [{v['ci95'][0]:.2f}, {v['ci95'][1]:.2f}]" if v else "-"
    L = [f"# Comparison on {split} (n={len(items)}), baseline {a.baseline}", "", f"Runs: {', '.join(a.runs)}", "",
         "Values: mean (count) [bootstrap 95% CI]. safe = unanswerable items not answered with an invented detail; "
         "not_refused = answerable items answered; key_fact = answer contains every gold number/date (auto proxy); "
         "gold@5 = gold passage retrieved.", "",
         "| condition | " + " | ".join(metrics) + " | median latency (s) |", "|---|" + "---|" * (len(metrics) + 1)]
    for c in names:
        L.append(f"| {c} | " + " | ".join(fmt(table[c].get(m)) for m in metrics) + f" | {table[c]['latency_median_s']} |")
    L += ["", f"## Paired difference against {a.baseline}", "", "| condition | metric | diff | paired 95% CI | McNemar (base only / new only, p) |", "|---|---|---|---|---|"]
    for c in names[1:]:
        for m in metrics:
            v = table[c].get(m, {}).get("vs_baseline")
            if v:
                mc = v["mcnemar"]
                L.append(f"| {c} | {m} | {v['diff']:+.3f} | [{v['ci95'][0]:+.2f}, {v['ci95'][1]:+.2f}] | {mc['baseline_only']} / {mc['new_only']}, p={mc['p']} |")
    L += ["", "## Error categories (items per category)", "", "| category | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for k in dict.fromkeys(CATS_ANS + CATS_NEG):
        if any(counts[c][k] for c in names):
            L.append(f"| {k} | " + " | ".join(str(counts[c][k]) for c in names) + " |")
    L += ["", "## Per item", "", "| item | type | " + " | ".join(names) + " |", "|---|---|" + "---|" * len(names)]
    for i in items:
        L.append(f"| {i['id']} | {i['type']} | " + " | ".join(f"{conds[c]['responses'][i['id']]['outcome']} / {cats[c][i['id']]}" for c in names) + " |")
    (out / "compare.md").write_text("\n".join(L), encoding="utf-8")
    rid = log_run("compare", {"split": split, "runs": a.runs, "baseline": a.baseline, "results_dir": name,
                              "summary": {c: {m: table[c][m]["mean"] for m in metrics if m in table[c]} for c in names},
                              "error_counts": counts})
    print("\n".join(L[:L.index("## Per item")])); print(f"Saved to {name}  (run {rid})")


if __name__ == "__main__":
    main()
