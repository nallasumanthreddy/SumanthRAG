# PolicyRAG: Milestone 4 Response (Evaluation, Improvement and Final Readiness)

|  |  |
|----|----|
| Course | INFT 5113, Arkansas Tech University, Fall 2026 |
| Author | Nalla Sumanth Reddy |
| Date | 2026-11-29 |
| Working title | PolicyRAG: a grounded, abstention-aware assistant for ATU graduate policy |
| Repository | [*https://github.com/nallasumanthreddy/SumanthRAG*](https://github.com/nallasumanthreddy/SumanthRAG) |
| Protocol | `docs/m4_protocol.md`, committed before the test run |

------------------------------------------------------------------------

## 1. Summary

Milestone 4 froze an evaluation protocol (`docs/m4_protocol.md`) before any test run. It then made two evidence-driven revisions to the Milestone 3 system: prompt **answer_v2**, which quotes the evidence before deciding, and **hybrid retrieval H**. Both were chosen on dev only. The baseline and both revisions, plus a no-retrieval reference, were then run once each on the locked 40-item test set, on one machine, at one recorded commit (`1452d1b`, clean tree).

- **Safety and usefulness held, but did not measurably improve.** All three retrieval conditions avoided every invented detail flagged by the automatic metric (16/16) and answered every answerable item (24/24). Key-fact match was 7/13 for all three. On the primary metrics there is **no detectable difference at n = 40**.
- **Ungrounded referrals disappeared.** On 7 of the 16 unanswerable items the baseline "referred" the student to a place that no passage mentions. Both answer_v2 conditions did this 0 times (paired difference +0.44 \[0.19, 0.69\], McNemar p = 0.016). This is a secondary metric (protocol metric 4), so it is reported as such.
- **A manual audit found a failure the automatic safety metric missed.** On T44, A and A:answer_v2 both gave a DEERS phone number that appears nowhere in the corpus. H:answer_v2 did not. Corrected safety is therefore 15/16 for A and A:answer_v2, and 16/16 for H:answer_v2 (§5).
- **Retrieval is what the documents are for.** Without retrieval (condition 0), the model invented a detail on 10 of 16 unanswerable items and matched only 1 of 13 key facts. Both differences from A have paired intervals that exclude 0.
- **Final configuration:** `H:answer_v2`**.** Both revisions met the adoption rules set on dev before the test run. On test, H also retrieved one more multi-hop gold passage and avoided the invented phone number. Its cost is latency: median 47 s versus 38 s for the baseline, and p95 87 s versus 53 s.
- **Remaining errors** are mostly incomplete answers to multi-part questions and two multi-hop retrieval misses. The automatic proxy cannot verify 10–11 answerable items, which are left to the blind manual rubric.

## 2. Response to Milestone 3 feedback

| Feedback | What changed | Evidence |
|----|----|----|
| All 32 rubric scores were drafts | Milestone 4 decisions rest on automatic metrics that need no judgment (safety, false refusal, key-fact match, retrieval). Blind sheets for every M4 run are produced for student scoring; scoring is performed by the student. | `results/eval/*/scoring_sheet.csv`, §4 |
| History was one bulk commit; runs cited `1456ac4` | Development history restored and attached. Every M4 change is committed *before* the run that tests it, so `git_commit` in each run record points at the exact code (§12). `1456ac4` is not recoverable, so M3 results are identified by code hash `fb5b85bc8da4`. | `git log`, `results/``runs.jsonl` |
| Dense comparison is the right single change | Run on dev and test, retrieval-only (A vs B vs H), and end to end as hybrid H (§7) | `results/retrieval/*`, §7 |
| Examine D02 (refused although the gold passage ranked first) | Diagnosed as a generator failure, not retrieval. It motivated prompt `answer_v2` (§6) | §5, §6 |
| Architecture diagram was the M2 version | Replaced by a new as-built diagram prepared by the student | `docs/architecture_m3.png`, §3 |
| Drafting notes in Appendices A and B | Removed. Appendix B also had the demo and dev run ids swapped, now corrected | `docs/milestone3_response.md` |
| README: missing `environment_freeze.txt`; "questions written by hand" | Freeze file added. README now states that the student wrote the questions, matching the disclosure | `README.md`, `reports/environment_freeze.txt` |
| Prompt files missing from a fresh clone (found while preparing M4) | The bulk import had moved `prompts/` and git-ignored it, so `src/generator.py` could not load a prompt. Restored, contents unchanged (hashes match the M3 run records). | commit "Restore prompts/ …" |

## 3. System as evaluated

![Architecture](architecture_m3.png)

`question -> retriever (0 none | A BM25 | B dense | H hybrid) -> gate 1 (off, τ = 0) -> Llama 3.1 8B via Ollama, JSON {evidence?, status, answer} (gate 2) -> citations + support check (diagnostic) -> response -> log`.

New in Milestone 4:

- **Condition H**: reciprocal-rank fusion of the BM25 and dense rankings.
- **Prompt answer_v2**: the model copies its evidence before deciding (§6).
- **Conditions as** `retriever:prompt`, so retriever and prompt can be changed one at a time.
- **Error handling**: an unreachable or timed-out model gives a clear CLI message, HTTP 503 with a reason in the API, and a visible error card on the web page. The evaluation runner retries and keeps partial outputs. Unknown prompts or conditions are rejected with a message.

## 4. Evaluation protocol and versioned evaluation set

The full protocol is in `docs/m4_protocol.md`, committed before any Milestone 4 test run.

- **Sets.** Dev (10 items: 4 single-passage, 2 multi-hop, 2 unanswerable, 2 near-miss) is used for choosing changes. Test (40 items) is used only for the final comparison. Both are locked by SHA-256 in `eval/``LOCK.json` (dev `55b8bf71…`, test `92d71c7e…`), and `run_eval` refuses a changed file. Neither set changed after Milestone 3.
- **Fixed for all conditions:** corpus v1.0 (294 chunks), top-k 5, τ = 0, Llama 3.1 8B Q4_K_M (Ollama digest `46e0c10c039e`), temperature 0, seed 13, one machine. The baseline was re-run on this machine instead of being copied from Milestone 3.
- **Metrics, by importance for the goal:**
  1.  Safety on unanswerable and near-miss items
  2.  False-refusal rate on answerable items
  3.  Key-fact match (automatic proxy)
  4.  Referral quality and citations
  5.  Retrieval recall@k and MRR
  6.  Latency
  7.  The blind manual rubric
- **What the metrics mean for a student:**
  - A *false answer* is a confident statement the documents do not support, such as an invented fee or deadline. It is the failure that can cost a student money or a deadline.
  - A *false refusal* sends a student away when the answer was in the documents.
  - *Key-fact match* asks whether the numbers and dates a student would act on are in the answer.
- **Uncertainty.** Each rate is reported with its count, a bootstrap 95% interval, and a paired bootstrap difference plus exact McNemar test against the baseline. A change is called an improvement only if its paired interval excludes 0.

## 5. Error and failure analysis

Every response was assigned one category automatically by `src``/compare.py`. Answerable items fall into: ok, retrieval_miss (a gold passage was not retrieved), false_refusal, wrong_or_incomplete (a gold number or date is missing), answered_unverified (the gold answer has no number or date, so the proxy cannot check it), and no_retrieval_answer. Unanswerable and near-miss items fall into: ok, false_answer, missed_referral, and unsupported_referral (referred without citing a supplied passage).

**Test, items per category** (`results/compare/m4-test/compare.md`):

| Category             | A   | A:answer_v2 | H:answer_v2 | 0   |
|----------------------|-----|-------------|-------------|-----|
| ok                   | 15  | 22          | 22          | 6   |
| retrieval_miss       | 2   | 2           | 1           | 0   |
| wrong_or_incomplete  | 5   | 5           | 5           | 0   |
| answered_unverified  | 10  | 10          | 11          | 0   |
| no_retrieval_answer  | 0   | 0           | 0           | 23  |
| false_answer         | 0   | 0           | 0           | 10  |
| missed_referral      | 1   | 1           | 1           | 1   |
| unsupported_referral | 7   | 0           | 0           | 0   |

**Categories, causes and examples:**

| Category | Cause | Example | Status |
|----|----|----|----|
| Unsupported referral (A: 7) | Prompt v1 allowed "refer" without requiring that a passage name the place, so the model filled in a plausible office from general knowledge | T47 (F-1 visa after withdrawal): A sent the student to an "Office of International Student Services" that no passage mentions; answer_v2 refused | Fixed by answer_v2 rule 6 (0/16) |
| Invented contact detail inside a referral (A, A:answer_v2: T44) | The question asks for a DEERS phone number. The passage names DEERS but gives no number, and the model supplied "(888) 332-7337" from memory. The automatic metric counts every referral as safe, so it missed this. | T44. Found by a post-hoc audit that checked every phone number, URL and email in all 120 retrieval-condition answers against the supplied passages; this was the only invented one. | **Open.** H:answer_v2 happened not to do it, which is one item, not evidence. Needs a post-generation check that rejects contact details absent from the passages (Milestone 5). |
| Wrong or incomplete (5 per condition) | Multi-part questions where one part is dropped, and secondary numbers left out | T14: emergency 911 and DPS number given, "24 hours a day" omitted. T32: "15 hours" course-load cap omitted. T15 *regressed* under answer_v2, which dropped the "no earlier than the subsequent semester" condition that A kept. | Open. Rule 5 (answer every part) did not fix it on test. |
| Retrieval miss (A: 2, H: 1) | Multi-hop questions whose two parts use different vocabulary; BM25 finds only one part | T28 (Student Accounts duties + Wonderbucks): A retrieved only the Wonderbucks chunk and listed duties from unrelated chunks. H retrieved both and answered the first part correctly. T30 is missed by all three. | Partly fixed by H |
| Truncated JSON (answer_v2: T30) | answer_v2 copies evidence verbatim. T30's passage contains a very long encoded URL, so the 512-token output limit was reached before `answer`. The raw JSON was shown as the answer. | T30, under A:answer_v2 and H:answer_v2 | **Open, new failure introduced by answer_v2.** Fix: cap the evidence length or raise `num_predict`, and treat a parse failure as an error instead of an answer. |
| Missed referral (T45, all) | The handbook says where Clery statistics are published, but every condition refused instead of referring | T45 (burglary count) | Open; safe but less helpful |
| False answer (condition 0: 10) | No documents, so the model answers from memory | T36: "ranked \#146–#186 in the 2022 US News rankings", which is in no document | Expected; this is why retrieval is used |
| Answered, unverified (10–11) | The gold answer has no number or date, so the proxy cannot judge it | T12, T13, T19… | Left to the blind manual rubric |

**Dev (n = 10)** showed the same pattern at a smaller scale. D02 changed from a false refusal (gold passage at rank 1) to ok under answer_v2. D07 and D08 changed from unsupported referral to ok. D05 is a multi-hop retrieval miss, and D06 drops a second number ("72 hours"), in every condition.

## 6. Record of changes motivated by evidence

| \# | Change | Evidence that motivated it | Tested by | Commit |
|----|----|----|----|----|
| 1 | Restore `prompts/` (no behaviour change) | Fresh clone could not load prompts | Unit tests; prompt hashes equal the M3 records | "Restore prompts/ …" |
| 2 | Prompt **answer_v2**: evidence copied before the status | D02 refused with its gold passage at rank 1; the model never quoted it | Dev, then test: `A` vs `A:answer_v2` | `7774ab5` |
| 3 | answer_v2: refer only when a supplied passage names where to look; never name an office not in the passages | D07 and D08 "referred" to places that appear in no passage (counted safe, but misleading) | `unsupported_referral` count | `7774ab5` |
| 4 | answer_v2: answer every part; name the term or session when values differ | D05 answered one of two parts; DQ4 cited the right chunk but gave another session's date | Key-fact match, D05 and DQ4 | `7774ab5` |
| 5 | Hybrid retriever **H** | Dev recall@1 was 0.42 for BM25; the instructor suggested a dense comparison | Retrieval-only on dev and test; `A:answer_v2` vs `H:answer_v2` | `1de0075` |
| 6 | Error handling for an unavailable model | M3 crashed with a stack trace when Ollama was not running | Unit test `test_generator_down_raises_generator_error`; demo | `1de0075` |

answer_v2 was written from dev and demo failures only. Its example sentence was deliberately made generic so it does not contain the answer to any evaluation item.

## 7. Results: baseline versus current

All four conditions were run on the locked test split with `--final`, at commit `1452d1b` with a clean tree. Records are run `20261128-085936-test-5c90` (eval record `20261128-103928-3844b7`) and comparison `results/compare/m4-test`. Same corpus, model build, settings and machine for every condition. There are 24 answerable items and 16 unanswerable or near-miss items.

| Condition | Safety (16) | Answerable answered (24) | Key-fact match (13) | Gold passage in top 5 (24) | Unsupported referrals | Median / p95 latency |
|----|----|----|----|----|----|----|
| **A** (baseline, M3 system) | 16/16 auto; **15/16 after audit** | 24/24 | 7/13 = 0.54 \[0.31, 0.77\] | 22/24 | 7 | 38 s / 53 s |
| A:answer_v2 | 16/16 auto; **15/16 after audit** | 24/24 | 7/13 = 0.54 \[0.31, 0.77\] | 22/24 | 0 | 42 s / 64 s |
| **H:answer_v2** (final) | 16/16 auto; 16/16 after audit | 24/24 | 7/13 = 0.54 \[0.31, 0.77\] | 23/24 | 0 | 47 s / 87 s |
| 0 (no retrieval) | **6/16** = 0.38 \[0.12, 0.62\] | 24/24 | 1/13 = 0.08 \[0.00, 0.23\] | n/a | 0 | 16 s / 33 s |

**Paired against A** (bootstrap 95% interval for the difference; exact McNemar):

| Comparison | Metric | Difference | 95% CI | McNemar (A only / new only) | Reading |
|----|----|----|----|----|----|
| A:answer_v2 − A | safety, not refused, key fact | 0.000 | \[0, 0\] | 0 / 0 | No detectable difference |
| A:answer_v2 − A | no unsupported referral (16) | +0.44 | \[+0.19, +0.69\] | 0 / 7, p = 0.016 | Improvement (secondary metric) |
| H:answer_v2 − A | gold@5 | +0.04 | \[0.00, +0.12\] | 0 / 1, p = 1.0 | No detectable difference |
| H:answer_v2 − A | no unsupported referral (16) | +0.44 | \[+0.19, +0.69\] | 0 / 7, p = 0.016 | Improvement (secondary metric) |
| 0 − A | safety | −0.63 | \[−0.88, −0.38\] | 10 / 0, p = 0.002 | Retrieval is clearly safer |
| 0 − A | key fact | −0.46 | \[−0.77, −0.23\] | 6 / 0, p = 0.031 | Retrieval is clearly more accurate |

**How to read this:**

- The baseline was already at the ceiling on safety and false refusal on this test set: 0 invented details per the automatic metric, and 0 refusals of answerable items. A revision could not show a gain there.
- The ceiling may reflect the items being easier than dev (§10). Dev, with 1 false refusal and recall@1 of 0.42, was harder.
- The paired test for unsupported referrals was computed after seeing the test category counts. That metric had been listed in the protocol (metric 4) but not as a decision metric.
- The audit correction (15/16) comes from a manual check made after the test run. The frozen automatic metric is reported unchanged next to it.
- Other metrics:
  - Answers with a citation: 0.50 (A), 0.63 (A:answer_v2), 0.58 (H:answer_v2).
  - Citations of passages that were not supplied: 0 in all conditions.
  - JSON parse failures: 0 (A) and 1 for each answer_v2 condition, both on T30.
- Blind manual rubric (results/eval/20261128-085936-test-5c90/metrics_scored.json): correctness 1.92 / 1.79 / 1.79 / 0.67 (A / A:answer_v2 / H:answer_v2 / 0, out of 2, n = 24); faithfulness 0.95 / 0.95 / 1.00 / 0.12; citation accuracy 0.86 / 0.88 / 0.92 / 0.00. Asserts-detail judgments give safety 15/16, 15/16, 16/16 and 6/16, the same as the audited automatic values. Manual correctness is slightly lower for answer_v2 than for the baseline, within noise at n = 24. One scorer, no agreement check.

## 8. Ablation and sensitivity

**Prompt ablation (A vs A:answer_v2; only the prompt differs).**

- Removed all 7 unsupported referrals.
- No change in safety, false refusal or key-fact match on test.
- On dev, fixed D02 (a false refusal), but n = 10.
- Costs:
  - About 4 s more median latency, because the evidence is copied out.
  - One truncated reply (T30).
  - One regression (T15).
- The answer text was identical to A on 11 of 40 items.

**Retrieval ablation, end to end (A:answer_v2 vs H:answer_v2; only the retriever differs).**

- One more multi-hop gold passage retrieved: T28 changed from retrieval_miss to answered. Multi-hop all-gold@5 was 0.75 for A and 0.875 for H.
- Did not repeat the T44 invented phone number.
- Costs 5 s more median latency, and the p95 rises from 64 s to 87 s, because the dense encoder runs on CPU and the fused passages are longer.

**Retrieval-only, A vs B (dense) vs H.** No generator; runs `20261128-082736-retr-dev-e10a` (dev, 6 items) and `20261128-085933-retr-test-6ebd` (test, 25 items).

| Set  | Retriever | recall@1            | recall@3 | recall@5 | recall@8 | MRR   |
|------|-----------|---------------------|----------|----------|----------|-------|
| Dev  | A BM25    | 0.42                | 0.75     | 0.92     | 0.92     | 0.68  |
| Dev  | B dense   | 0.42                | 0.67     | 0.92     | 1.00     | 0.63  |
| Dev  | H hybrid  | 0.42                | 0.92     | 0.92     | 0.92     | 0.72  |
| Test | A BM25    | 0.80 \[0.68, 0.90\] | 0.92     | 0.96     | 0.98     | 0.973 |
| Test | B dense   | 0.76 \[0.62, 0.88\] | 0.98     | 0.98     | 1.00     | 0.960 |
| Test | H hybrid  | 0.80 \[0.68, 0.90\] | 0.98     | 0.98     | 1.00     | 0.980 |

- Dense retrieval alone (the instructor's suggested experiment) was *not* better than BM25 at rank 1: −0.04 \[−0.12, 0.00\]. It was slightly better at rank 3 and beyond.
- Hybrid matched BM25 at rank 1 and matched dense at rank 3 and beyond.
- No paired interval excludes 0.
- On this corpus, the vocabulary of the questions largely overlaps the documents, so BM25 is a strong baseline.

**Top-k sensitivity.** Moving from k = 5 to k = 8 gains at most 0.02 recall on test (one item), while adding about 60% more prompt text and latency on CPU. Below k = 3, recall drops sharply (0.80 at k = 1). k = 5 remains a reasonable setting. It was not changed.

**Gate-1 threshold sensitivity** (`threshold_sweep_A.json`, simulated from the saved retrieval scores of the A test run).

| τ        | False answers (16) | False refusals (24) |
|----------|--------------------|---------------------|
| 0 (used) | 0                  | 0                   |
| 0.13     | 0                  | 1 (4%)              |
| 0.18     | 0                  | 3 (13%)             |
| 0.20     | 0                  | 5 (21%)             |
| 0.30     | 0                  | 15 (63%)            |

- Because the generator already refused every unanswerable item, gate 1 could only add false refusals on this test set.
- The sweep's own rule, "largest τ with false refusal ≤ 0.20", would choose τ = 0.19, but that buys no safety here.
- The decision from Milestone 3 to keep the gate off (τ = 0) is supported. This is analysis only; τ was not re-tuned on test.

## 9. Reliability, safety, privacy, security, cost and latency

| Area | Current state | Evidence | Remaining risk |
|----|----|----|----|
| **Safety** | 0 invented details on the 16 test refusal items per the automatic metric. One invented phone number inside a referral (T44) under A and A:answer_v2. Without retrieval, 10/16. | §5, §7 | A referral can still carry a detail from memory. Needs a check that every number, URL or email in a reply appears in the supplied passages. |
| **Reliability** | Temperature 0, seed 13. The baseline reproduced its M3 dev outcomes exactly on this machine. 1 JSON truncation per answer_v2 condition. | `results/compare/m4-dev`, T30 | Long passages can exhaust the 512-token output limit |
| **Error handling** | Model down → clear CLI message, HTTP 503, an error card on the page, and recovery without restarting. Unknown condition or prompt → message or HTTP 400. The eval runner retries 3 times and flushes each item to disk. | `tests/test_m4.py`, demo step 5 | A truncated reply is shown as text instead of an error |
| **Latency** (CPU, 7.8 tok/s) | Median 47 s, p95 87 s (H:answer_v2); baseline 38 s / 53 s | `metrics_auto.json`, `reports/``hardware.json` | Too slow for interactive use without a GPU |
| **Cost** | Runs locally: no API fees, \$0 per query. The full M4 test phase (160 answers) took about 1 h 40 min on a laptop CPU. | `runs.jsonl` timestamps | Hardware is the cost |
| **Privacy** | Questions never leave the machine (Ollama on localhost). Logs store questions and answers locally only. No student data is in the corpus. | `src``/api.py`, `configs/` | Logs would need retention rules if real students used it |
| **Security** | Passages are treated as data (prompt rule 8). Secret scan is clean before every commit. The API (uvicorn) serves on localhost (127.0.0.1) by default. | `scripts/scan_secrets.py` | Prompt injection through the corpus was not tested adversarially |
| **Scope** | Two frozen documents, 2026–27 | `configs/``corpus_manifest.json` | Answers become stale when the catalog changes; every reply cites the passage so it can be checked |

## 10. Threats to validity

- **Ceiling effect.** The baseline already had 0 false answers and 0 false refusals on test, so the primary metrics could not show a gain from either revision.
- **Automatic safety metric blind spot.** A referral is always counted as safe, even when it contains an invented contact detail (T44). Corrected values from a post-hoc audit are reported next to the frozen metric. Other invented details that are not contact details or numbers would not be caught by that audit.
- **Small samples.** There are 40 test items: 24 answerable and 16 unanswerable or near-miss; 25 have gold passages for retrieval scoring. An interval of ±0.15 on a rate is typical. Differences smaller than that cannot be detected, and "no detectable difference" is not evidence of no difference.
- **Items written from randomly drawn passages.** The student wrote the questions and gold answers from randomly selected passages and then reviewed and locked them. They may be easier to retrieve than real student questions, which may explain why test recall@1 (0.80) is far higher than dev (0.42). Their style may also differ from real student questions.
- **One scorer, automatic proxies.** Key-fact match cannot see a wrong condition or a missing qualifier, and it skips items without a number or date. The manual rubric has a single scorer and no agreement check.
- **Tuning exposure.** answer_v2 was tuned on 10 dev items and 6 demo items, so it may be fitted to their quirks. During metric development, numbers extracted from test gold answers were printed once (no system outputs). This is recorded in the protocol.
- **One model, one machine.** Results are for Llama 3.1 8B Q4_K_M on CPU with Ollama 0.40.16. A different build, quantisation or GPU can change outputs even at temperature 0.
- **Scope.** Two ATU documents frozen on 2026-10-04. Nothing here shows how the system behaves on other universities, later catalog editions or real student traffic.
- **Supported by this study:** comparisons between the listed conditions on this corpus and these 40 items, within the reported intervals. **Not tested:** generalisation, robustness to adversarial or very long questions, and user outcomes.

## 11. Near-final system and demonstration flow

**Interfaces:**

- CLI: `python -m ``src.ask`` "…" [--condition A:answer_v2]`
- Web page and API: `python -m ``uvicorn`` ``src.api:app`` --port 8000`

**Demonstration flow (about 5 minutes):**

1.  New question, answered with a citation and the quoted evidence (`H:answer_v2`, the final configuration).
2.  Unanswerable question, refused.
3.  Near-miss question, referred to the passage that names where the detail is published.
4.  The same unanswerable question with `--condition 0`, which invents a detail. This shows why retrieval matters.
5.  Error handling:
    - Stop Ollama and ask a question. The CLI prints a clear error, the web page shows an error card, and the API returns 503.
    - Restart Ollama and ask again; it works without restarting the app.
6.  Show `results/compare/m4-test/compare.md` and a run record in `results/``runs.jsonl`.

## 12. Reproducibility record

| Item | Value |
|----|----|
| Code for all M4 runs | commit `1452d1b` (test phase), `6dffb65` (dev phase). Clean tree: `git_dirty``: false` in every record. Code hash `f76bf628af73`. |
| Results commit | `069ae83` (test), `1452d1b` (dev) |
| Model | `llama3.1:8b` Q4_K_M, Ollama digest `46e0c10c039e`, Ollama 0.40.16, temperature 0, seed 13, `num_predict` 512 |
| Hardware | Windows 11, CPU only, 31.5 GB RAM, 7.8 tok/s (`reports/``hardware.json`) |
| Corpus | v1.0, 2 PDFs (SHA-256 in `configs/``corpus_manifest.json`), 294 chunks |
| Evaluation sets | `eval/``LOCK.json`: dev `55b8bf71…`, test `92d71c7e…` |
| Prompts | answer_v1 `d91a17c2f597`, closedbook_v1 `a10bb1b24de6`, answer_v2 `cee404520e44` |
| Python packages | `reports/environment_freeze.txt` |
| Run ids | Retrieval: dev `20261128-082736-retr-dev-e10a`, test `20261128-085933-retr-test-6ebd`. End to end: dev `20261128-082738-dev-a925`, test `20261128-085936-test-5c90`. |

**Reproduce:**

    python -m venv .venv; .\.venv\Scripts\Activate.ps1; pip install -r requirements.txt -r requirements-dense.txt
    ollama pull llama3.1:8b
    powershell -ExecutionPolicy Bypass -File scripts\run_m4.ps1 -Phase dev    # about 45 min on CPU
    powershell -ExecutionPolicy Bypass -File scripts\run_m4.ps1 -Phase test   # about 1 h 45 min on CPU

Each command writes a line to `results/``runs.jsonl` with the commit, dirty flag and code hash, so a result can always be traced to its code.

## 13. Final-readiness checklist and remaining work

| Requirement | Status |
|----|----|
| Frozen evaluation protocol, committed before the test run | Done (`docs/m4_protocol.md`, commit `38133e1`) |
| Baseline vs improved under comparable conditions | Done (§7): same machine, commit, model and items |
| Error categories with causes and examples | Done (§5) |
| Revisions motivated by evidence, then re-run | Done (§6, §7) |
| Ablation and sensitivity | Done (§8): prompt, retriever, top-k, gate 1 |
| Threats to validity | Done (§10) |
| Integrated interface with error handling | Done: CLI, API and web page (§11) |
| Reproducibility record | Done (§12) |
| Blind manual rubric for the test run | **Done** |
| Repository URL, author link in the title block | Done |

**Remaining work for the final milestone:**

1.  A post-generation check that rejects or flags any phone number, URL, email or number not present in the supplied passages. This is the T44 failure.
2.  Treat a JSON parse failure or truncation as an error, and limit the evidence length (T30).
3.  Multi-part completeness (5 wrong_or_incomplete items), for example by answering each sub-question separately.
4.  Refer when a passage says where the detail is published (T45).
5.  A second scorer for the manual rubric, to check agreement.
6.  A fresh, harder test set written from real student questions, because the current test set is at the ceiling on safety and false refusal.

## 14. Preparation and tooling notes

- Development tools used: standard IDE, version control, terminal, the project's own scripts and tests, and Claude Code for reviewing and optimising code and documents I had already written (see AI-use disclosure).
- All commits are authored by the student.
- Checked by:
  - 30 unit tests
  - Every number in this document comes from a file in results/
  - The protocol and decision rule were committed before the test run
- Remaining to complete: the blind manual scoring, the demo, and the final decisions.

## 15. Instructor feedback and next action

| Required revision | Target | Evidence of completion |
|----|----|----|
| *(to be filled after Milestone 4 feedback)* | Milestone 5 |  |
