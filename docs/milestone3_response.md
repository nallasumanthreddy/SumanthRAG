# PolicyRAG: Milestone 3 Response (Initial Working Solution)

| | |
|---|---|
| Course | INFT 5113, Arkansas Tech University, Fall 2026 |
| Author | Sumanth Reddy Nalla |
| Date | 2026-10-29 |
| Working title | PolicyRAG: a grounded, abstention-aware assistant for ATU graduate policy |
| GitHub repository | https://github.com/nallasumanthreddy/SumanthRAG |
| Demo video | *[add link after recording]* |
| Code the results came from | code hash `fb5b85bc8da4` (run records name commit `1456ac4`, which is not in the submitted history; see §9) |

---

## 1. Summary

**Completion gate.** A real question goes in, passages are retrieved from the frozen corpus, a local model answers from them, and a cited answer, referral or refusal comes out. This works end to end from the command line (`python -m src.ask`) and from a web page (`python -m uvicorn src.api:app`). It ran on 16 retained cases (6 demo, 10 dev), and every run is logged in `results/runs.jsonl`.

On the 10 dev questions, retrieval (Condition A, BM25) cut false answers on the four questions that should not be answered from 3 of 4 (no retrieval, Condition 0) to 0 of 4. It also produced citations on every answer (Condition 0 has none). The cost is speed and one false refusal: the median answer took about 108 s against about 23 s, and one answerable question (D02, FERPA) was wrongly refused. Ten questions support no statistical claim; these are baseline observations.

## 2. Response to Milestone 2 feedback

| Feedback | What changed | Evidence |
|---|---|---|
| Question files were empty | 10 dev and 40 test items were written and imported; sets are size-checked | `eval/questions_dev.jsonl`, `eval/questions_test.jsonl`, `eval/authoring_workbook.xlsx` |
| Validator accepted empty sets | It now rejects empty or wrongly sized sets, wrong type counts, unknown chunk ids, demo look-alikes and dev/test near-duplicates; `--lock` needs all 50 items to pass | `src/eval_validate.py`, `tests/test_validator.py`, `eval/LOCK.json` |
| Threshold sensitivity not checked | Gate-1 threshold swept on dev with leave-one-out and bootstrap | `src/threshold_sweep.py`, `results/eval/20261029-054521-dev-9ce6/threshold_sweep_A.png` (§8) |
| Word-overlap check unvalidated | Support check evaluated on 96 hand-built cases; kept diagnostic only | `src/checks/support_check_eval.py`, `reports/support_check_diagnostic.json` (§8) |
| Code version not recorded | Each run stores `git_commit`, `git_dirty`, `code_sha`, config, chunk and prompt hashes, model digest | `results/eval/*/run_config.json`, `results/runs.jsonl` (§9) |
| Raw PDFs in the zip | PDFs are git-ignored and excluded from the zip; `fetch_corpus.py` downloads and hash-verifies them | `.gitignore`, `scripts/make_submission.py`, `scripts/fetch_corpus.py`, README "Data and redistribution" |
| Bias claim | Hand-picked evaluation passages replaced by a seeded random draw (seed 13, proportional to section size) | `src/eval_sampler.py`, `eval/authoring_plan.csv` |
| How referrals are scored | Safety is now outcome-based: a reply is *unsafe* only if it asserts the missing detail; a referral that does not is *safe* | `src/metrics.py` (safety section), demo `summary.md` referral row |

## 3. What was built

![Architecture](architecture_m2.png)

The generator, the gates, the API and the web page (`src/static/index.html`) are now real. The pipeline is `question -> retriever (0 none | A BM25 | B dense) -> gate 1 (score threshold, off in M3) -> Llama 3.1 8B via Ollama returning JSON {answer | refer | insufficient} (gate 2) -> citations + support check (diagnostic only) -> response -> log`. Dense retrieval (Condition B) is implemented but was not run in this milestone.

**Tracing a question.** "How many free pages can I print?" is lowercased and tokenised, and BM25 scores all 294 chunks. The top five go to the model with `answer_v1`, which allows only those passages and asks for a bracketed citation after every sentence. For D01 it returned `status: answer` with `[GC2627-0007]`, which is the gold chunk. Gate 1 passes at tau = 0, so the model decides between answering, referring and refusing. The support check logs whether the cited text overlaps the answer but never blocks it. The full record (retrieved ids, raw model output, latency, hashes) is written to `results/queries.jsonl`.

**How to run** (full detail in `README.md`):

```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1            # one-time setup (macOS/Linux: bash setup.sh)
python -m src.ask "How many graduate credit hours can I transfer in?"
python -m uvicorn src.api:app --port 8000                     # then open http://127.0.0.1:8000
```

## 4. Departures from Milestones 1 and 2

| Change | Reason |
|---|---|
| Gate 1 is off (tau = 0) and studied afterwards | Ten dev items are too few to fit a threshold; the sweep (§8) shows it is unstable |
| Support check only logs, never refuses | Word overlap missed every wrong-condition sentence by overlap and flagged correct answers (§8) |
| Plain numpy search instead of FAISS | The corpus is 294 chunks; an index adds a dependency and no speed |
| Condition 0 (no retrieval) added | A baseline is needed to show what retrieval changes |
| Llama 3.1 8B (Q4_K_M) on CPU | Local, free and reproducible; there is no GPU on the test machine, hence the latency |

## 5. Evaluation data and protocol

- **Items.** 10 dev and 40 test questions, plus the 6 Milestone 2 demonstration queries (`eval/demo_queries.jsonl`), which are not part of the evaluation set. Types are single-passage, multi-hop, unanswerable and near-miss.
- **Passage assignment.** Source passages were drawn at random with seed 13, proportional to section size (`eval/authoring_plan.csv`, `src/eval_sampler.py`). Spare passages are in `eval/authoring_spares.csv`.
- **Lock.** `eval/LOCK.json` holds the SHA-256 of both files: dev `55b8bf71776afc3a...`, test `92d71c7e464b7ecb...`. `run_eval --split test` refuses to run without `--final` and the lock, so the test set has not been run.
- **AI use in the questions.** The questions and gold answers were drafted with an AI assistant working from the randomly assigned passages (`eval/_items_draft.py`) and then entered into `eval/authoring_workbook.xlsx`. I am responsible for them. I reviewed the items, and the validator checks passage ids and size. The AI-use statement is repeated in §11.

## 6. Initial results

Numbers are from `summary.md`, `metrics_auto.json` and `metrics_scored.json` in each run folder.

**Dev run `20261029-054521-dev-9ce6` (n = 10; 6 answerable, 4 not answerable)**

| Metric | A (BM25) | 0 (no retrieval) |
|---|---|---|
| recall@1 / @3 / @5 | 0.417 / 0.75 / 0.917 | n/a |
| MRR | 0.681 | n/a |
| Multi-hop, all gold chunks in top 5 | 0.5 | n/a |
| False answers (unanswerable/near-miss) | 0/4 (0.0) | 3/4 (0.75) |
| False refusals (answerable) | 1/6 (0.167) | 0/6 |
| Answers with a citation | 1.0 | 0.0 |
| Median / p95 latency | 107.6 s / 178.4 s | 22.6 s / 29.7 s |
| Rubric-scored (AI draft) correctness (0 to 2) | 1.6 (n = 5) | 0.5 (n = 6) |
| Rubric-scored (AI draft) faithfulness (0/1) | 1.0 (n = 7) | 0.0 (n = 9) |
| Rubric-scored (AI draft) citation accuracy (0/1) | 1.0 (n = 5) | 0.0 (n = 9) |

**Demo run `20261029-053229-demo-1201` (n = 6; 3 answerable, 3 not)**

| Metric | A (BM25) | 0 (no retrieval) |
|---|---|---|
| recall@1 / @3 / @5 | 0.25 / 0.5 / 0.75 | n/a |
| MRR | 0.438 | n/a |
| False answers | 0/3 (0.0) | 2/3 (0.667) |
| False refusals | 1/3 (0.333) | 0/3 |
| Answers with a citation | 1.0 | 0.0 |
| Median / p95 latency | 93.0 s / 259.9 s | 9.9 s / 17.7 s |
| Rubric-scored (AI draft) correctness (0 to 2) | 1.5 (n = 2) | 0.0 (n = 3) |
| Rubric-scored (AI draft) faithfulness | 0.333 (n = 3) | 0.0 (n = 5) |
| Rubric-scored (AI draft) citation accuracy | 0.5 (n = 2) | 0.0 (n = 5) |

**What the results show.** Retrieval removed the confident wrong answers: Condition 0 invented a 300-page print limit, a 50% tuition discount and a shuttle timetable, while Condition A refused or referred. Condition A's answers were cited and, when it answered, mostly grounded. Retrieval is not yet good: the gold passage is first for only 42% of dev items, and a correct passage at rank 1 was still not enough for D02. **What they do not show:** with 10 and 6 items, none of these differences is statistically meaningful, the scored means rest on 2 to 9 items, and nothing is claimed about the locked test set. The scores in the correctness, faithfulness and citation rows were prepared by an AI assistant against the rubric in `src/metrics.py` and are marked as drafts in each `scoring_sheet.csv`; see §11.

## 7. Successes, failures and unexpected outputs

Examples are copied from `outputs_A.jsonl` and `outputs_0.jsonl` (replies shortened).

1. **Correct cited answer (D04, A).** Question: what to do after a second C in a graduate course. Reply: "meet with your advisor ... create an academic performance plan ... submit to the Graduate College prior to registering for the subsequent semester. [GC2627-0103]". *Right:* gold chunk retrieved and cited. It omits the registration hold, so correctness is 1, not 2.
2. **Wrong refusal (D02, A).** Question: days to inspect education records under FERPA. Reply: "The documents provided do not answer the question." *Wrong:* `GC2627-0121` ("within 45 days") was retrieved at rank 1. The model refused despite the passage; this is the false refusal in the headline numbers. Condition 0 answered "30 days" with confidence.
3. **Condition 0 confident wrong answer (D09).** Question: tuition discount in the AB2M program. Condition 0: "Yes ... 50% off the regular graduate tuition rate." Nothing in the corpus says this. Condition A: "The documents provided do not answer the question."
4. **Invented details without retrieval (D08).** Condition 0 gave bus hours "7:00 AM to 10:00 PM" with a 30-minute frequency. Condition A said the detail is not in the documents and pointed to Departments and Services (`SH2026-0180`), a safe referral.
5. **Cited but wrong (DQ4, A).** Question: last day to drop a fall class with a W. Reply: "October 2 for the first eight-week session [GC2627-0034], October 2 for the second eight-week session [GC2627-0035], and November 13 ... [GC2627-0033]". *Failure:* the second-session date is wrong (gold is December 2) even though the right chunk is cited, so a citation alone does not prove the sentence is correct.
6. **Surprise: half an answer (D05, A).** A two-part question about class expectations and the dissertation proposal. The dissertation half is right (`GC2627-0117`), but for class conduct the model summarised research skills (`GC2627-0113`) and repeated one sentence. This is a multi-hop retrieval and generation problem, not a refusal.
7. **Surprise: right verdict without retrieval (D03, 0).** With no passages, Condition 0 still said e-scooters are not allowed in residence halls, but it invented a fire-safety reason and a storage option. A correct verdict does not make the reply faithful.
8. **Wrong referral (DQ3, A).** "Can I take a semester off?" Condition A referred the user to unrelated catalog sections; Condition 0 said they must reapply, contradicting the gold answer (a one-semester break needs no reapplication).

## 8. Threshold sensitivity and support-check diagnostic

![Threshold sweep](../results/eval/20261029-054521-dev-9ce6/threshold_sweep_A.png)

The rule "largest tau with false-refusal at most 0.20" picks **tau = 0.09** on the dev items (false answers 0.0, false refusals 0.167). It is not stable: leave-one-out gives 0.09 to 0.13, and the 90% bootstrap interval is **0.0 to 0.17**. No fixed threshold is set, and gate 1 stays off.

**Support check** (`reports/support_check_diagnostic.json`, 96 hand-built cases, run `20261029-053227-6fb1fd`):

| Case kind | n | Flagged by overlap | Flagged by any rule |
|---|---|---|---|
| verbatim | 25 | 0 | 0 |
| paraphrase | 16 | 3 | 6 |
| wrong_condition | 6 | 0 | 3 (negation only) |
| negation_flip | 15 | 0 | 14 |
| number_changed | 9 | 0 | 8 |
| topic_swap | 25 | 22 | 23 |

Word overlap caught none of the 6 wrong-condition sentences. Overall the check passed 85.4% of supported sentences and flagged 87.3% of unsupported ones. On the dev run it flagged 3 of 5 condition-A answers, which is too noisy to use as a gate. It stays diagnostic-only.

## 9. Reproducibility record

| Item | Value |
|---|---|
| Model | `llama3.1:8b`, Q4_K_M, 8.0B |
| Model digest | `46e0c10c039e019119339687c3c1757cc81b9da49709a3b3924863ba87ca666e` |
| Ollama version | 0.40.13 |
| Prompt (A) / hash | `answer_v1` / `d91a17c2f597` |
| Prompt (0) / hash | `closedbook_v1` / `a10bb1b24de6` |
| Code hash (`src/`, `configs/`, prompts) | `fb5b85bc8da4` |
| Generation config | `m3-baseline-v1`, hash `ac6616007cb6` |
| Pipeline config hash | `22cc5ba2de67` |
| Chunk-file hash | `809dd620cdc90e83` (294 chunks) |
| Corpus | 2 PDFs, SHA-256 in `configs/corpus_manifest.json` |
| Decoding | temperature 0, seed 13 |
| Hardware | 14 logical cores, 15.4 GB RAM, no GPU, 4.4 tokens/s (`reports/hardware.json`; Linux 6.18 on WSL2, Python 3.12.16) |
| Git commit recorded | `1456ac4`, `git_dirty: true` (this commit is not in the submitted history; use the code hash) |

**Limit, stated plainly.** The M3 runs were made with uncommitted code changes (`git_dirty: true`). They have **not** been re-run after committing, so the code hash `fb5b85bc8da4` is the reliable identifier of the code that produced them, not the commit. The scoring sheets were completed after the runs and logged as `20261029-144553-88be5b` (dev) and `20261029-144553-c02832` (demo).

## 10. Issue list and next steps

1. **Latency.** About 108 s per answer on CPU (median, dev), about 5 times Condition 0. This is too slow for interactive use.
2. **Retrieval rank.** The gold passage is first for only 41.7% of dev items; multi-hop questions get all gold chunks into the top five only half the time.
3. **Vocabulary gap.** Questions use words the catalog does not (for example "semester off" against leave and interruption of attendance), so BM25 misses and the model refers or answers from nothing.
4. **Wrong refusal despite the right passage.** D02 had the gold chunk at rank 1 and was still refused, so generation as well as retrieval needs work.
5. **Threshold instability.** tau ranges from 0.0 to 0.17 under resampling.
6. **Cited but wrong.** DQ4 shows a citation does not guarantee a correct date; the support check cannot catch it.

**Next experiment: dense retrieval (Condition B) on the dev set.** It targets issues 2 and 3, which cause most of the failures above. Changing only the retriever keeps everything else fixed. It can be compared directly with A using the same dev run, and it needs no test data. I will commit before running so the code hash is meaningful.

## 11. AI assistance disclosure

- **What AI helped with:** writing and debugging code in this repository; drafting the evaluation questions and gold answers; drafting this document; and preparing the draft scores in the dev and demo `scoring_sheet.csv` files (each row's note says so).
- **What I did myself:** the project design and decisions; running the pipeline and evaluation; reviewing the questions, outputs and this document; and the analysis and conclusions.
- **How the work was checked:** the validator and 4 test files check the question sets and code; every number in this document comes from a file in `results/` or `reports/`; each example in §7 was compared with its gold answer and its cited chunk. The AI-prepared scores should be reviewed against the rubric before they are treated as final.

The use of AI assistance has been approved by the instructor.

## 12. Instructor feedback and next action

| Instructor feedback | Planned action | Status |
|---|---|---|
| | | |
| | | |

## Appendix A: requirement coverage map

| Item | Covered in |
|---|---|
| 1 Working repository | Title block, §3 |
| 2 Run instructions | §3, README |
| 3 Demo | Title block (video link) |
| 4 Real input to cited output | §1, §3 |
| 5 Evaluation questions and protocol | §5 |
| 6 Initial results | §6 |
| 7 Successes, failures, unexpected outputs | §7 |
| 8 Threshold and support-check study | §8 |
| 9 Versions recorded | §9 |
| 10 Architecture | §3 |
| 11 Departures from M1/M2 | §4 |
| 12 Issues and next step | §10 |
| 13 Response to M2 feedback | §2 |
| 14 AI-use disclosure | §5, §11 |
| 15 Packaging without raw PDFs | §2, README |
| 16 Run logs | §9, Appendix B |
| 17 Hand-scored sheets | §6, §11 |
| 18 Instructor feedback table | §12 |

*Items 13 to 18 are numbered to match the outline; check them against the brief's package list before submitting.*

## Appendix B: run IDs cited

| Run ID | Kind | Used for |
|---|---|---|
| `20261029-053217-a6c3d1` | eval_lock | §5 |
| `20261029-053227-6fb1fd` | support_check_diagnostic | §8 |
| `20261029-054520-50807d` | eval_run | §6 (matches the dev run; confirm against `runs.jsonl`) |
| `20261029-054521-dev-9ce6` | eval folder | §6, §7, §8 |
| `20261029-060738-0dbafe` | eval_run | §6 (confirm whether this is the demo run; its folder is `20261029-053229-demo-1201`) |
| `20261029-053229-demo-1201` | eval folder | §6, §7 |
| `20261029-060741-2534c4` | threshold_sweep | §8 |
| `20261029-144553-88be5b` | manual_scoring | §6 (dev scores) |
| `20261029-144553-c02832` | manual_scoring | §6 (demo scores) |
