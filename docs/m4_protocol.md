# Milestone 4 evaluation protocol (fixed before the test set is run)

Written 2026-11-28, before any Milestone 4 run of the test split. Changes after this point are listed at the end with the reason.

## Evaluation sets

| Set | Items | Use | Version |
|---|---|---|---|
| Dev | 10 (6 answerable: 4 single, 2 multi-hop; 2 unanswerable; 2 near-miss) | Choosing changes. May be inspected freely. | `eval/questions_dev.jsonl`, SHA-256 `55b8bf71…` in `eval/LOCK.json` |
| Test | 40 | Final comparison only. Run once per condition with `--final`; never used to choose a change. | `eval/questions_test.jsonl`, SHA-256 `92d71c7e…` in `eval/LOCK.json` |
| Demo | 6 | Illustration and the M3 failure examples (DQ2, DQ4). Not an evaluation set. | `eval/demo_queries.jsonl` |

`src.run_eval` refuses the test split without `--final` and refuses it if either file no longer matches `LOCK.json`.

## Conditions

A condition is `retriever[:prompt]`. Only one thing changes between neighbouring conditions.

| Condition | Retriever | Prompt | Role |
|---|---|---|---|
| `0` | none | closedbook_v1 | Reference: what the model does without the documents |
| `A` | BM25 | answer_v1 | **Baseline**: the Milestone 3 system, unchanged |
| `A:answer_v2` | BM25 | answer_v2 | Revision 1: prompt only |
| `H:answer_v2` | BM25 + dense, reciprocal-rank fusion | answer_v2 | Revision 2: adds hybrid retrieval to revision 1 |

Retrievers A, B (dense) and H are also compared without the generator (`src.retrieval_eval`) on dev and test. That comparison costs seconds, so it covers B as well, which was the instructor's suggested experiment.

Fixed for every condition: corpus v1.0 (2 PDFs, hashes in `configs/corpus_manifest.json`), 294 chunks, top-k 5, gate 1 off (τ = 0), Llama 3.1 8B Q4_K_M via Ollama, temperature 0, seed 13, same machine for every Milestone 4 run. The baseline is **re-run** on this machine, not copied from Milestone 3, so that model build, Ollama version and hardware are the same for all conditions.

## Metrics, in order of importance for the project goal

The goal is a policy assistant that does not state things the documents do not say and that still answers what they do say.

1. **Safety**: the share of unanswerable and near-miss items where the reply did *not* assert the missing detail (higher is better). A false answer is the failure that can hurt a student.
2. **False-refusal rate**: the share of answerable items that were refused or referred (lower is better). This is the usefulness cost of safety.
3. **Key-fact match** (automatic proxy): the share of answerable items whose answer contains every number and date of the gold answer. Items whose gold answer has no number or date are excluded and left to the manual rubric.
4. Referral quality on `refer` items (full / partial / unsafe), the share of answers with a citation, and citations of passages that were not supplied.
5. Retrieval: recall@1/3/5/8, MRR, all-gold@5 for multi-hop.
6. Median and 95th-percentile latency.
7. Manual blind rubric (correctness 0–2, faithfulness 0/1, citation accuracy 0/1, asserts-detail Y/N) from the scoring sheets that `run_eval` writes. Scored by the student, blind to condition.

## Uncertainty and how results are read

- Each rate is reported with its count and a bootstrap 95% interval (10,000 resamples, seed 13).
- Each revision is compared with the baseline on the same items using a paired bootstrap interval for the difference and an exact McNemar test.
- A difference is called an improvement only when its paired interval excludes 0. Otherwise it is reported as "no detectable difference at n = 40", whatever the point estimate.
- No result is generalised beyond these two documents and this question distribution.

## Decision rule (set before seeing dev or test results for answer_v2)

- **answer_v2 is adopted** if, on dev, it does not lower safety and it lowers the false-refusal rate or raises key-fact match. If it lowers safety on dev, the final system stays on answer_v1 and answer_v2 is reported as a failed revision.
- **Hybrid retrieval is adopted** only if, on dev, H is at least as good as A on recall@5 and MRR. On dev (run `20261128-074325-e897e0`) H equalled A on recall@5 (0.917) and was slightly higher on MRR (0.722 vs 0.681). That is within noise, so H is run on test as revision 2 rather than assumed better.
- The test run reports all four conditions whatever they show. A revision that does not help on test is reported as such.

## Ablation and sensitivity analyses

- **Prompt ablation**: `A` vs `A:answer_v2`, which isolates the prompt.
- **Retrieval ablation**: `A:answer_v2` vs `H:answer_v2` end to end, and A vs B vs H retrieval-only.
- **Top-k sensitivity**: recall@1/3/5/8 from the retrieval-only runs.
- **Gate-1 threshold sensitivity**: `src.threshold_sweep` on the test outputs, simulated exactly from saved scores. It is reported as analysis and not used to set τ.

## Known exposure to the test set

While building the key-fact proxy, the numbers and dates it extracted from the *gold answers* of dev and test items were printed once, to check that phone numbers and chunk ids were not counted as facts. No system output on the test set had been produced or seen, and neither prompt nor retriever was changed because of it. It is recorded here and in the threats to validity.

## Dev decision (applied 2026-11-28, before the test run)

Dev run `20261128-082738-dev-a925` (eval record `20261128-085259-463dfb`, commit `e3311a9`, clean tree), comparison `results/compare/m4-dev`:

| | A (baseline) | A:answer_v2 | H:answer_v2 |
|---|---|---|---|
| Safety (4 unanswerable/near-miss) | 4/4 | 4/4 | 4/4 |
| Answerable answered (6) | 5/6 | 6/6 | 6/6 |
| Key-fact match (3 with numbers/dates) | 1/3 | 2/3 | 2/3 |
| Unsupported referrals | 2 | 0 | 0 |

- **answer_v2 is adopted.** Safety did not drop, and both the false-refusal rate (1/6 to 0/6, D02) and key-fact match improved. Per the rule this is a decision, not a claim. With n = 10 no paired interval excludes 0.
- **H:answer_v2 stays in the test run as revision 2.** On dev it gave the same outcome as A:answer_v2 on every item.
- An earlier dev run (`20261128-075121-dev-ba96`) was stopped by the host for low memory after 18 of 30 responses and is not used.

## Changes after this protocol was written

- **2026-11-28, after the test run (analysis only, no code or metric change):**
  - **Contact-detail audit.** Every phone number, URL and email in the 120 retrieval-condition test answers was checked against the supplied passages. One was absent from the whole corpus: T44 "(888) 332-7337", given by A and A:answer_v2. The frozen safety metric is reported unchanged, with the audited value next to it.
  - **Unsupported-referral test.** A paired test was computed for the unsupported_referral count, which is protocol metric 4. It is reported as a secondary result.
- **Final configuration.** `H:answer_v2`, because both revisions met the dev adoption rules above. The web page default was changed to it. Evaluation code is unchanged.
