"""Replay the Milestone 5 post-generation guards on a saved evaluation run (no model needed).

    python -m src.guard_replay results/eval/20261128-085936-test-5c90

The guards depend only on the saved reply, its parse status and the supplied passages, so the result is
exactly what the guarded system would have shown for the same model outputs. Writes guard_replay.json and
guard_replay.md into the run folder.
"""
import json, sys
from pathlib import Path
from .common import read_jsonl
from .generator import parse_reply
from .guards import apply_guards


def replay(run_dir):
    run_dir = Path(run_dir)
    out = {"run": run_dir.name, "conditions": {}}
    for f in sorted(run_dir.glob("outputs_*.jsonl")):
        cond = f.stem[len("outputs_"):].replace("__", ":")
        rows, fired = read_jsonl(f), []
        for r in rows:
            gen = r.get("generation")
            if not gen:                        # gate-1 refusal: nothing to guard
                continue
            parsed = parse_reply(gen["raw"])
            texts = [p["body"] for p in r.get("passages", [])]
            ans, status, rep = apply_guards(parsed["answer"], parsed["status"], parsed["parse_ok"], texts)
            if rep:
                fired.append({"item_id": r["item_id"], "item_type": r["item_type"], "before_status": parsed["status"],
                              "after_status": status, **rep, "answer_after": ans})
        out["conditions"][cond] = {"n": len(rows), "fired": len(fired),
                                   "contact_details_removed": sum(x["guard"] == "contact_details" for x in fired),
                                   "malformed_blocked": sum(x["guard"] == "malformed_reply" for x in fired),
                                   "items": fired}
    (run_dir / "guard_replay.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    lines = [f"# Guard replay on {run_dir.name}", "",
             "| condition | answers | contact details removed | malformed replies blocked |", "|---|---|---|---|"]
    for c, v in out["conditions"].items():
        lines.append(f"| {c} | {v['n']} | {v['contact_details_removed']} | {v['malformed_blocked']} |")
    lines += ["", "| condition | item | type | guard | detail | status before -> after |", "|---|---|---|---|---|---|"]
    for c, v in out["conditions"].items():
        for x in v["items"]:
            det = "; ".join(f"{d['kind']} {d['value']}" for d in x.get("details", [])) or "-"
            lines.append(f"| {c} | {x['item_id']} | {x['item_type']} | {x['guard']} | {det} | {x['before_status']} -> {x['after_status']} |")
    (run_dir / "guard_replay.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


if __name__ == "__main__":
    res = replay(sys.argv[1])
    print((Path(sys.argv[1]) / "guard_replay.md").read_text(encoding="utf-8"))
