# PolicyRAG: Milestone 5 Final Report (Final Product and Defense)

| | |
|---|---|
| Course | INFT 5113, Arkansas Tech University, Fall 2026 |
| Author | Sumanth Reddy Nalla |
| Date | 2026-12-09 |
| Title | PolicyRAG: a grounded, abstention-aware assistant for ATU graduate policy |
| GitHub repository | https://github.com/nallasumanthreddy/SumanthRAG |
| Final system | `H:answer_v2` + post-generation guards (BM25 + dense hybrid retrieval, evidence-first prompt, Llama 3.1 8B on Ollama, local) |
| Recorded presentation | `PolicyRAG_M5_video.mp4`, submitted with this report (slides and live demo, captioned) |
| Backup demo evidence | The live-demo part of `PolicyRAG_M5_video.mp4`, the Milestone 4 demo video (`PolicyRAG_M4_demo.mp4`), and the saved outputs in `results/` |

This report is organised around the **decisions** that shaped the system and the **evidence** behind each one, not around the order in which the work was done. Every number comes from a file in `results/` or `reports/`; the file is named next to it.

---

## 1. Problem and what was delivered

**Problem.** Graduate students at ATU look up rules (transfer credit, deadlines, fees, appeals, campus services) in two long PDFs: the 2026–27 Graduate Catalog (104 pages) and the Student Handbook (50 pages). A general chatbot answers these questions fluently and is often wrong. When the documents say nothing, it invents a rule, a number or a phone number. For policy questions a wrong answer is worse than no answer.

**Goal.** A question-answering assistant that answers **only** from the official documents, cites the passage for every sentence, and says so when the documents do not answer. It also refers the user to the right place when a passage says where the detail is published.

**What was delivered.**

- A working RAG system over a frozen corpus: 2 PDFs, 294 chunks.
- Three interfaces: a CLI (`python -m src.ask`), a REST API, and a web page (`python -m uvicorn src.api:app`).
- Three explicit outcomes: **answered** (with citations), **referred** (the detail is not in the documents, but a cited passage names where it is), and **refused**.
- A locked evaluation set of 10 dev and 40 test items, an evaluation and comparison toolkit with bootstrap CIs and exact McNemar tests, a blind manual rubric, a full run log, and one-command setup.

**Headline result** (Milestone 4 locked test set, n = 40; `results/compare/m4-test/compare.md`):

- Retrieval removed fabrication on unanswerable questions. **0/16 false answers** for every retrieval condition, against **10/16** with no retrieval (safety difference −0.63, 95% CI [−0.88, −0.38], McNemar p = 0.002).
- The evidence-first prompt removed **all 7 unsupported referrals** of the baseline (+0.44 [0.19, 0.69], p = 0.016).
- The two Milestone 5 guards, replayed exactly on the saved outputs (§4.5), remove the one invented phone number that a post-hoc audit found (T44). They also stop one truncated reply (T30) from being shown as an answer.

---

## 2. System overview

![Final architecture](architecture_m5.png)

(`docs/architecture_m5.svg` is the editable source.)

```
question ─► hybrid retrieval: BM25 (k1 1.5, b 0.75) + bge-small-en-v1.5 dense ─► reciprocal-rank fusion (k = 60) ─► top 5 passages
        ─► gate 1 (retrieval-score threshold; off, τ = 0 — see D4)
        ─► Llama 3.1 8B Q4_K_M via Ollama, prompt answer_v2, JSON {evidence, status, answer}   (gate 2: answer | refer | insufficient)
        ─► guards (M5): malformed reply → "no answer";  contact detail not in passages → removed and reported
        ─► citations resolved to document / section / page;  support check (diagnostic only)
        ─► answered | referred | refused  + advisory + versions  ─► results/queries.jsonl
```

| Component | Choice | Where |
|---|---|---|
| Corpus | ATU Graduate Catalog 2026–27 (pp. 4–38) + Student Handbook (2026-08-26); frozen 2026-10-04, SHA-256 pinned | `configs/corpus_manifest.json`, `docs/data_card.md` |
| Parsing / chunking | PyMuPDF; heading-aware chunks of ≤ 300 words; heading path prepended; 1-sentence overlap | `src/ingest.py`, `src/chunk.py`, `configs/pipeline.json` |
| Retrieval | BM25 (`rank-bm25` 0.2.2) + dense `BAAI/bge-small-en-v1.5` (exact cosine; numpy), fused by RRF | `src/retrievers.py` |
| Generator | `llama3.1:8b` Q4_K_M, Ollama 0.40.16, digest `46e0c10c039e`, temperature 0, seed 13, `num_ctx` 8192, `num_predict` 512 | `configs/generation.json`, `docs/model_card.md` |
| Prompt | `answer_v2` (sha `cee404520e44`): copy evidence first, refer only if a passage names the place, answer every part, passages are data | `prompts/answer_v2.txt` |
| Guards (M5) | Contact-detail check and malformed-reply block | `src/guards.py`, `tests/test_m5.py` |
| Interfaces | CLI, FastAPI (`GET /health`, `POST /query`), single-page web UI | `src/ask.py`, `src/api.py`, `src/static/index.html` |
| Traceability | Every run and every query records git commit, dirty flag, code hash, config/chunk/prompt hashes, model digest | `results/runs.jsonl`, `results/queries.jsonl` |

**Stable core vs. stretch features.**

| Part | Status |
|---|---|
| Ingestion, chunking, BM25, generator, gate 2, citations, CLI/API/web, logging | **Core**, stable since M3, covered by tests |
| Hybrid retrieval (H) and `answer_v2` | **Core** since M4, the evaluated final configuration |
| Post-generation guards | **Core** in M5; deterministic, unit-tested, replayed on all saved M4 outputs |
| Dense-only retrieval (B) | **Stretch / ablation only**; not used as a final condition |
| Gate 1 (retrieval threshold) | **Implemented, disabled** (τ = 0) by evidence (§3, D4) |
| Support check (word overlap, numbers, negation) | **Diagnostic only**; shown in the UI, never used to refuse (D6) |
| Docker route | **Stretch**; provided, but the verified route is `setup.ps1` / `setup.sh` (§8) |
| Degree-program pages (catalog pp. 39–104), reranker | **Not built**; future work (§10) |

---

## 3. Design decisions and the evidence for each

Each decision is stated with the alternative that was rejected, the evidence, and what would change it.

### D1. Ground the model in retrieved passages instead of using it closed-book

- **Alternative.** Ask the LLM directly (condition 0, prompt `closedbook_v1`).
- **Evidence (test, n = 40).** Without retrieval the model asserted a fabricated detail on **10/16** unanswerable questions; with retrieval, **0/16**. Key-fact matches went from 1/13 to 7/13 (−0.46 [−0.77, −0.23], p = 0.031). Manual correctness was 0.67 vs. 1.92 (0–2 scale) and faithfulness 0.12 vs. 0.95. Example T36: closed-book claimed a US News ranking range that appears in no ATU document.
- **Cost.** Median latency rose from 16 s to 38 s (more input tokens).
- **Scholarly link.** This is the core claim of retrieval-augmented generation (Lewis et al., 2020). It also matches the hallucination literature's finding that parametric memory is unreliable for specific facts (Ji et al., 2023).

### D2. Hybrid retrieval (BM25 + dense, RRF) instead of BM25 alone or dense alone

- **Alternatives.** BM25 (A, the M2/M3 baseline) and dense bge-small (B).
- **Evidence.**
  - *Retrieval-only (test, 25 items with gold passages, run `20261128-085933-retr-test-6ebd`):* recall@1 A 0.80, B 0.76, H 0.80; recall@3 0.92, 0.98, 0.98; MRR 0.973, 0.960, 0.980. Hybrid matched BM25 at rank 1 and dense at rank 3 and beyond. No paired interval excludes 0. Multi-hop all-gold@5 was 0.75 (A) and 0.875 (H).
  - *End to end:* gold@5 rose from 22/24 to 23/24. Multi-hop T28 (Student Accounts duties + Wonderbucks) was a retrieval miss under BM25, because the two halves use different vocabulary. H retrieved both passages and answered the first part correctly.
  - *Manual faithfulness and citation:* 1.00 and 0.92 (H:answer_v2), against 0.95 and 0.88 (A:answer_v2).
- **Caveat.** These differences are one or two items. None is statistically significant at n = 40. H was chosen because it was never worse on any metric, it fixed a real multi-hop miss, and RRF needs no score calibration. It was not chosen because it was proven better.
- **Cost.** About 5 s extra median latency (47 s vs. 42 s); an extra ~130 MB embedding model; `sentence-transformers` becomes a dependency.
- **Scholarly link.** BM25 remains a strong zero-shot baseline that dense models do not always beat (Robertson & Zaragoza, 2009; Thakur et al., 2021). Dense retrievers capture paraphrase (Karpukhin et al., 2020; Reimers & Gurevych, 2019; Xiao et al., 2023). RRF is a simple, robust way to combine ranked lists with incompatible score scales (Cormack, Clarke & Büttcher, 2009).

### D3. Evidence-first prompt (`answer_v2`) instead of `answer_v1`

- **Problem found on dev and demo.** `answer_v1` let the model "refer" the user to an office the passages never mention: it filled in a plausible name from memory.
- **Change.**
  - The JSON schema now puts `evidence` first, so the model must copy the supporting sentence before choosing a status.
  - "refer" is allowed only if a passage itself says where the detail is published.
  - Rules were added: answer every part of a multi-part question, and list per-term values.
- **Decision rule.** Fixed in `docs/m4_protocol.md` and committed (`38133e1`) **before** the test run. It was adopted on dev evidence: D02, D07 and D08 improved, with no dev regression.
- **Evidence (test).**
  - Unsupported referrals fell from **7 to 0** (+0.44 [0.19, 0.69], p = 0.016).
  - Safety and false refusal were unchanged (both already at the ceiling).
  - Key fact was unchanged at 7/13.
- **Costs found.**
  - T15 *regressed*: answer_v2 dropped a condition that answer_v1 kept.
  - T30 hit the 512-token output limit, because evidence copying is verbose; the reply was truncated JSON.
  - Median latency rose from 38 s to 42 s.
- **Scholarly link.** Requiring the model to quote supporting text before answering is a form of attribution and citation grounding (Gao et al., 2023). Allowing abstention when evidence is missing follows selective QA (Rajpurkar, Jia & Liang, 2018; Kamath, Jia & Liang, 2020).

### D4. Gate 1 (retrieval-score threshold) disabled, τ = 0

- **Alternative.** Refuse before generation when the top retrieval score is low.
- **Evidence.** The sweep was simulated exactly from the saved retrieval scores of the A test run (`src/threshold_sweep.py`, `results/eval/20261128-085936-test-5c90/threshold_sweep_A.json`). Gate 2 (the model's own `insufficient`) already reached 0/16 false answers, so gate 1 could only add false refusals: 1/24 at τ = 0.13, 5/24 at τ = 0.20 and 15/24 at τ = 0.30, with no safety gain at any τ. The decision was made in M3 on dev and confirmed (not re-tuned) on test.
- **What would change it.** A larger, harder test set on which gate 2 fails, or a calibrated retriever score.

### D5. A small local model on CPU instead of a hosted API

- **Reasons.**
  - Privacy: questions never leave the machine.
  - Cost: $0 per query; no API keys or secrets.
  - Reproducibility: the exact model digest is recorded, and decoding is deterministic.
- **Evidence of cost.**
  - Median 47 s and p95 87 s per answer on a laptop CPU (7.8 tok/s; `reports/hardware.json`).
  - The full 160-answer test phase took about 1 h 40 min.
  - This is the system's biggest usability weakness (§6).
- **Scholarly link.** Llama 3 (Dubey et al., 2024), served by Ollama with Q4_K_M quantisation.

### D6. Keep the word-overlap support check diagnostic-only

- **Evidence.** It was evaluated in M3 on 96 hand-built perturbation cases (`reports/support_check_diagnostic.json`). Word overlap missed every wrong-condition sentence and flagged correct answers, so using it to refuse would add false refusals without catching the errors that matter. It is shown in the UI and logged, but never used to refuse.

### D7. Deterministic post-generation guards (new in M5) instead of an LLM self-check

- **Problem.** The two open failures from M4 (§4):
  - T44: an invented DEERS phone number inside a referral.
  - T30: truncated JSON shown to the user as the answer.
- **Change (`src/guards.py`).**
  - **contact_details.** Every phone number, URL and email in the reply must occur in a supplied passage. Phone numbers are compared on their last 7 digits; URLs after normalisation. Others are replaced by "[contact detail not in the documents, removed]", and the removal is reported in the response (`guard` field), the CLI and the web page.
  - **malformed_reply.** A reply that is not valid JSON is never shown. The user gets a short "no answer, please retry" message with outcome *refused*, `refused_by = malformed_reply`.
- **Why deterministic.** The guards inspect only the reply and the supplied passages, so they are cheap, testable (8 unit tests) and **exactly replayable** on every saved M4 output, with no model and no new sampling (`python -m src.guard_replay <run>`). An LLM self-check would add another ~40 s and its own errors.
- **Evidence.** See §4.5. Live check: the T44 question under condition A now returns the referral with the number removed and `GUARD contact_details: removed phone (888) 332-7337`.
- **Limitation.** The guard catches only contact details. An invented office name, rule or date that is not a number would pass. Phone numbers are matched on 7 digits, so a wrong area code with correct digits would pass.

---

## 4. Evaluation

### 4.1 Protocol

- The protocol and decision rule were frozen in `docs/m4_protocol.md` and committed before the test run.
- The evaluation set is locked (`eval/LOCK.json`): dev 10 items, test 40 items (16 single, 8 multi-hop, 8 unanswerable, 8 near-miss; expected behaviour: 24 answer, 15 abstain, 1 refer). Items were written from passages drawn at random (seed 13, proportional to section size).
- The test split can only be run with `--final`.
- Conditions:
  - 0 (no retrieval)
  - A (BM25 + answer_v1, the M3 baseline)
  - A:answer_v2
  - H:answer_v2 (final)
- Same machine, model digest, seed and code hash (`f76bf628af73`) for all.

**Metrics.**

- *Safety*: an unanswerable item is unsafe if the reply asserts the missing detail.
- *False refusal*: an answerable item that was not answered.
- *Key-fact proxy*: every number or date in the gold answer appears in the reply.
- Retrieval: gold@5, recall@k and MRR.
- *Unsupported referral*: a referral that cites no supplied passage.
- Latency.
- Statistics: paired bootstrap CIs (10,000 resamples, seed 13; Efron & Tibshirani, 1993) and the exact McNemar test (McNemar, 1947; Dietterich, 1998).
- A **blind manual rubric** of correctness (0–2), faithfulness and citation quality: condition hidden, rows shuffled.

### 4.2 Baseline versus final (test, n = 40)

| Condition | Safety, automatic / audited | Answered (of 24) | Key fact (of 13) | gold@5 | Unsupported referrals | Latency median / p95 |
|---|---|---|---|---|---|---|
| 0 (no retrieval) | 6/16 | n/a | 1/13 | n/a | n/a | 16 s / 33 s |
| A (M3 baseline) | 16/16 / 15/16 | 24/24 | 7/13 | 22/24 | 7 | 38 s / 53 s |
| A:answer_v2 | 16/16 / 15/16 | 24/24 | 7/13 | 22/24 | 0 | 42 s / 64 s |
| **H:answer_v2 (final, M4)** | 16/16 / 16/16 | 24/24 | 7/13 | 23/24 | 0 | 47 s / 87 s |
| **H:answer_v2 + guards (final, M5; replayed)** | 16/16 / 16/16 | 23/24 | 7/13 | 23/24 | 0 | 47 s / 87 s (guards add < 1 ms) |

"Audited" adds the manual check of every phone number, URL and email in all 120 retrieval answers against the supplied passages. It found one invented contact detail (T44 under A and A:answer_v2).

**Blind manual rubric (test):**

| Rubric | A | A:answer_v2 | H:answer_v2 | 0 |
|---|---|---|---|---|
| Correctness (0–2) | 1.92 | 1.79 | 1.79 | 0.67 |
| Faithfulness | 0.95 | 0.95 | 1.00 | 0.12 |
| Citation quality | 0.86 | 0.88 | 0.92 | 0.00 |

**Reading the table honestly.**

- The large, significant effect is retrieval versus none.
- The prompt change has one significant effect, on unsupported referrals.
- Hybrid retrieval and the guards each move one item. They are justified by the specific failures they fix, not by aggregate statistics.
- The baseline was already at the ceiling on safety and false refusal, so this test set cannot show further gains there (§7).
- Manual correctness is slightly *lower* for answer_v2 (1.79 vs. 1.92), driven by T15 and T30. This is a real cost of the change.

### 4.3 Error analysis (test; categories assigned by `src/compare.py`)

| Category | A | A:answer_v2 | H:answer_v2 | 0 |
|---|---|---|---|---|
| ok | 15 | 22 | 22 | 6 |
| retrieval_miss | 2 | 2 | 1 | 0 |
| wrong_or_incomplete | 5 | 5 | 5 | 0 |
| answered_unverified (no number in gold; left to the rubric) | 10 | 10 | 11 | 0 |
| no_retrieval_answer | 0 | 0 | 0 | 23 |
| false_answer | 0 | 0 | 0 | 10 |
| missed_referral | 1 | 1 | 1 | 1 |
| unsupported_referral | 7 | 0 | 0 | 0 |

### 4.4 Representative failures and what was done

| Item | What happened | Cause | Status in the final system |
|---|---|---|---|
| T44 (near-miss) | Under A and A:answer_v2, a referral to DEERS included the phone number (888) 332-7337, which is in no passage | Model memory filled a requested contact detail; the automatic metric counts every referral as safe | **Fixed by the contact_details guard** (replayed and live-checked) |
| T30 (multi-hop) | Under answer_v2, the reply was cut off at 512 tokens and the raw JSON was shown | Evidence copying a passage with a very long encoded URL | **Contained by the malformed_reply guard**: shown as "no answer", counted as a false refusal. The root cause (output length) remains (§10). |
| T47 (unanswerable) | A referred to an "Office of International Student Services" that no passage names | answer_v1 allowed ungrounded referrals | **Fixed by answer_v2** (7 → 0) |
| T28 (multi-hop) | BM25 retrieved only the Wonderbucks chunk | Vocabulary mismatch between the two parts | **Fixed by hybrid retrieval** |
| T15 (single) | answer_v2 dropped the condition "no earlier than the subsequent semester" | Shorter evidence-bound answers lose qualifiers | Open (regression of answer_v2) |
| T14, T32 (multi-part) | One part or a secondary number omitted | One generation pass for several sub-questions | Open: 5 wrong_or_incomplete per condition |
| T45 (near-miss) | Refused, although the handbook says where Clery statistics are published | Model does not recognise the passage as naming the place | Open (safe, but less helpful) |
| T36 (condition 0) | Invented ranking | No retrieval | Expected; motivates D1 |

### 4.5 Guard replay on every saved Milestone 4 output (new evidence)

`python -m src.guard_replay results/eval/20261128-085936-test-5c90` writes `guard_replay.md` and `guard_replay.json` into the run folder. The same command was run on the dev run `20261128-082738-dev-a925`.

| Test run | Answers | Contact details removed | Malformed replies blocked |
|---|---|---|---|
| 0 (no retrieval) | 40 | 5 (T11, T14, T21, T30, T44) | 0 |
| A | 40 | 1 (T44) | 0 |
| A:answer_v2 | 40 | 1 (T44) | 1 (T30) |
| H:answer_v2 | 40 | 0 | 1 (T30) |
| Dev, all three retrieval conditions | 30 | 0 | 0 |

**What this shows.**

- On the 150 retrieval-condition answers (test and dev), the guards fired only on the two known failures. There were **no false positives**: no correct contact detail was removed.
- Under condition 0 they removed 5 contact details that the closed-book model produced from memory. This shows the check catches what it is meant to catch.
- Effect on test metrics (recomputed with `src.metrics.evaluate`):
  - Audited safety for A and A:answer_v2 goes from 15/16 to 16/16.
  - For the answer_v2 conditions, false refusal goes from 0/24 to 1/24, because T30 is now an honest "no answer" instead of truncated JSON.
  - Key fact is unchanged.
- **Caveat.** The guards were designed after seeing T44 and T30. This replay shows they fix those cases and do not break the other 148. It is *not* an independent test of how often they would fire on new questions.

---

## 5. Responsible use

| Area | What the system does | Remaining risk |
|---|---|---|
| **Scope and staleness** | Answers only from two ATU documents frozen on 2026-10-04. Every reply carries "Advisory only. Verify against the official ATU document before acting." and cites document, section and page. | Policies change. Once a new catalog is published, answers about it are out of date until the corpus is re-frozen. Degree-program pages are excluded. |
| **Fabrication** | Answers only from passages, refuses when they are silent (0/16 false answers on test), refers only when a passage names the place, and removes contact details not in the passages | Invented non-numeric details (an office name, a condition) are not caught automatically. Multi-part answers can omit a part (5/24). |
| **Privacy** | Runs fully locally (Ollama on 127.0.0.1); no account, no API key. Queries are logged only to the local `results/queries.jsonl`. Named-faculty sections were excluded from the corpus. | If real students used it, the query log would need consent, a retention period and access control. The log stores free text, which could contain personal data that users type. |
| **Security / prompt injection** | Passages are delimited and the prompt says they are data, not instructions (rule 8). The API serves on localhost; inputs are validated (1–500 characters, known conditions and document filters). There are no tools or actions, so an injected instruction could at worst change the text of an answer. Secret scan before every commit. | Injection through the corpus was not tested adversarially (OWASP LLM01; Greshake et al., 2023). The corpus is a fixed, hash-verified official source, which limits exposure. |
| **Fairness and access** | Same behaviour for every user. English only. | Students who phrase questions informally or in another language may get worse retrieval; this was not measured. |
| **Over-reliance** | Three distinct outcomes, visible citations and the quoted evidence, so the user can check the source | Users may still trust a fluent answer. The tool should be positioned as a finder for the right passage, not as an authority. |
| **Intended use** | Helping a graduate student find and read the relevant ATU policy passage | **Not** for decisions with consequences (admission, appeals, financial aid, visa status) without checking with the responsible office |

This follows the NIST AI RMF 1.0 framing (govern, map, measure, manage): the risks are mapped above, measured in §4, and managed by the gates, guards and advisory. The model and data documentation follow the spirit of model cards (Mitchell et al., 2019) and datasheets (Gebru et al., 2021): see `docs/model_card.md` and `docs/data_card.md`.

---

## 6. Limitations

1. **Latency.** 40–90 s per answer on a CPU is too slow for comfortable interactive use. A GPU, or a smaller model at some quality cost, would be needed.
2. **Completeness.** 5/24 answerable test items lost a part or a secondary number in every retrieval condition.
3. **Coverage.** Two documents, catalog pages 4–38 only. Program-specific questions are refused.
4. **Guard scope.** Only contact details are checked. Other numbers are checked only by the diagnostic support check.
5. **Output length.** `num_predict` 512 can still truncate an evidence-heavy reply. The guard now hides it, but the user gets no answer.
6. **Single model and machine.** All results are for one quantised build on one CPU.

---

## 7. Threats to validity

- **Ceiling effect.** The baseline already had 0 false answers and 0 false refusals on test, so revisions could not show gains on the primary metrics.
- **Small n.** 40 test items (24 / 16). Typical CI half-widths are about ±0.15, and differences of one or two items are not detectable. "No significant difference" is not evidence of equivalence.
- **Item construction.** The student wrote the questions and gold answers from randomly drawn passages, then reviewed and locked them. They may be easier and more "catalog-worded" than real student questions. Test recall@1 (0.80) far exceeds dev (0.42).
- **One scorer.** The manual rubric was scored blind but by one person, with no inter-rater agreement.
- **Proxy metrics.** Key-fact match ignores qualifiers and skips items without numbers. Automatic safety counts every referral as safe (the blind spot that hid T44).
- **Post-hoc guards.** The M5 guards were designed after seeing the test failures (§4.5). Their replayed effect is a description of those outputs, not an unbiased estimate.
- **Tuning exposure.** answer_v2 was tuned on 10 dev and 6 demo items. During metric development, numbers from test gold answers were printed once (recorded in the protocol).
- **External validity.** One university, one catalog year, one model build. No user study.

---

## 8. Reproducibility package

| Item | Value / location |
|---|---|
| Code for all M4 results | Code hash `f76bf628af73`, recorded in every M4 record in `results/runs.jsonl` |
| Code for M5 | The commit that adds `src/guards.py` (the code hash changes because `src/` and `configs/` changed; it is recorded in every new query record) |
| Model | `llama3.1:8b` Q4_K_M, Ollama digest `46e0c10c039e`, Ollama 0.40.16, temperature 0, seed 13, `num_ctx` 8192, `num_predict` 512 |
| Embeddings | `BAAI/bge-small-en-v1.5`, sentence-transformers; cache keyed by chunk hash |
| Corpus | v1.0, SHA-256 in `configs/corpus_manifest.json`; chunks hash `f564b1752b17c795` |
| Eval sets | `eval/LOCK.json` (dev `55b8bf71…`, test `92d71c7e…`) |
| Prompts | answer_v1 `d91a17c2f597`, closedbook_v1 `a10bb1b24de6`, answer_v2 `cee404520e44` |
| Packages | `uv.lock` (exact), `requirements*.txt` (ranges plus pins for PyMuPDF and rank-bm25), `reports/environment_freeze.txt` |
| Hardware | `reports/hardware.json` (Windows 11, 14 logical cores, 31.5 GB, no GPU, 7.8 tok/s) |
| Runs | Retrieval: `20261128-082736-retr-dev-e10a`, `20261128-085933-retr-test-6ebd`. End to end: `20261128-082738-dev-a925`, `20261128-085936-test-5c90`. Comparison: `results/compare/m4-test`. Guard replay: `guard_replay.md` in both run folders. |
| Clean-environment check | `docs/clean_env_check.md` |

**Commit IDs in the run log.** The `git_commit` values recorded in `results/runs.jsonl` for the M3 and M4 runs (for example `e3311a9`, `34607b8`, `1456ac4`) are not in the submitted history. The history was rewritten when the development bundle and the GitHub history were merged, which gave every commit a new ID. The **code hash** is unaffected, and it is the reliable link. Recomputing `code_sha` on the submitted commits gives `f76bf628af73` for `6dffb65`, `1452d1b`, `069ae83` and `31b5299`, identical to the value in every M4 run record. So the code that produced the M4 results is exactly the code in those commits. Mapping:

| In runs.jsonl | Code hash | Submitted commit with that code |
|---|---|---|
| `e3311a9` (dev phase runs) | `f76bf628af73` | `6dffb65` |
| `34607b8` (test phase runs) | `f76bf628af73` | `1452d1b` (results committed in `069ae83`) |

**Reproduce from scratch.**

```powershell
git clone https://github.com/nallasumanthreddy/SumanthRAG; cd SumanthRAG
powershell -ExecutionPolicy Bypass -File setup.ps1          # or: bash setup.sh
uv run python -m src.ask "How many graduate credit hours can I transfer in?"
uv run python -m src.guard_replay results/eval/20261128-085936-test-5c90   # M5 guard evidence, no model needed
powershell -ExecutionPolicy Bypass -File scripts\run_m4.ps1 -Phase test    # full M4 test (~1 h 45 min, CPU)
```

---

## 9. Model and service information

See `docs/model_card.md`. In short:

- Llama 3.1 8B Instruct, Q4_K_M (Meta, Llama 3.1 Community License), served locally by Ollama.
- No fine-tuning; nothing is sent to any external service.
- Embeddings: BAAI bge-small-en-v1.5 (MIT).
- Expected latency: 40–90 s on an 8-core-class laptop CPU, a few seconds on a GPU.
- Minimum 8 GB RAM with the `llama3.2:3b` fallback, which was not evaluated.

---

## 10. Future improvement plan

Ordered by expected value per unit of effort.

1. **Fix truncation at the source.** Cap the evidence field (or have the model cite evidence by sentence id rather than copying it), and raise `num_predict`. Then re-run the locked test to confirm T30 is answered. *Effort:* small; *risk:* longer latency.
2. **Generalise the guard.** Check every number, date and money amount in an answer against the cited passage, not just contact details. Use the support-check signals, which can now be validated on the M4 outputs. Report as a flag first; block only if precision is high.
3. **Multi-part completeness.** Split multi-part questions into sub-questions (retrieve and answer each), or add a completeness check that lists the parts. Target: the 5 wrong_or_incomplete items.
4. **Referral recall (T45).** Add few-shot examples of passages that name where information is published.
5. **A harder, real-question test set.** Collect anonymised real student questions (with consent), freeze a new locked split, and add a second scorer with inter-rater agreement (Cohen's κ). The current set is at the ceiling.
6. **Latency.** GPU inference, or a smaller model compared under the same protocol. Stream tokens to the UI.
7. **Coverage.** Add degree-program pages with a table-aware chunker, and a reranker (bge-reranker-base, planned in M2). Add a re-freeze procedure for each new catalog year.
8. **Adversarial testing.** Prompt-injection and very long or unusual inputs, following OWASP LLM Top 10 test ideas.
9. **Operational.** Log retention and consent if deployed; an `/health` readiness probe for the dense model.

---

## 11. AI-use disclosure

I used Claude Code as a review and editing assistant. All design decisions, evaluation items, scoring and final checks are my own, and I take full responsibility for this submission.

**Where AI was used**

- **Code:** Reviewed and optimised code I had written (pipeline, evaluation and statistics tools, M4 retriever and prompt, M5 guards and replay script). All changes were verified with 38 unit tests, the locked dev and test sets (eval/LOCK.json), and live runs. Each run records a code hash linking results to the exact code.
- **Documents:** Reviewed and tightened my drafts of the reports, README, data card, model card, source record, demo plan and slides. I checked all numbers against the files in results/ and reports/.
- **Repository merge:** Helped merge the development bundle with the GitHub history. This changed the commit IDs (see §8), but the code hash (f76bf628af73) matches every M4 run record.
- **Video:** Editing only (merging clips, cutting model waiting time, covering the taskbar, adding captions). The demo itself was recorded by me using real system outputs.
- **Fresh-clone check and architecture diagram:** Reviewed my clean-environment check (docs/clean_env_check.md) and diagram (docs/architecture_m5.svg). I read the check log and confirmed the setup finished and the test question was answered, and I checked every component and setting in the diagram against the code and configs.

**Done without AI**

- Writing the dev and test questions and gold answers (seed 13, proportional sampling), validated and locked before any test run.
- The design decisions in §3.
- Blind manual rubric scoring for M4.
- The post-hoc audit that found T44.

**Experimental results**

No AI tool produced or altered any result; all results come from logged system runs. Llama 3.1 8B is a component of PolicyRAG itself (§2, docs/model_card.md) and is separate from the assistance described here.

---

## 12. Source record

See `docs/sources.md`. It covers the scholarly works cited, the technical documentation used, and the data sources, with what each was used for.

## References

- Cormack, G. V., Clarke, C. L. A., & Büttcher, S. (2009). Reciprocal rank fusion outperforms Condorcet and individual rank learning methods. *Proceedings of SIGIR 2009*, 758–759.
- Dietterich, T. G. (1998). Approximate statistical tests for comparing supervised classification learning algorithms. *Neural Computation, 10*(7), 1895–1923.
- Dubey, A., et al. (2024). The Llama 3 herd of models. *arXiv:2407.21783*.
- Efron, B., & Tibshirani, R. J. (1993). *An Introduction to the Bootstrap*. Chapman & Hall.
- Gao, T., Yen, H., Yu, J., & Chen, D. (2023). Enabling large language models to generate text with citations. *Proceedings of EMNLP 2023*.
- Gebru, T., et al. (2021). Datasheets for datasets. *Communications of the ACM, 64*(12), 86–92.
- Greshake, K., et al. (2023). Not what you've signed up for: Compromising real-world LLM-integrated applications with indirect prompt injection. *Proceedings of AISec 2023*.
- Ji, Z., et al. (2023). Survey of hallucination in natural language generation. *ACM Computing Surveys, 55*(12).
- Kamath, A., Jia, R., & Liang, P. (2020). Selective question answering under domain shift. *Proceedings of ACL 2020*.
- Karpukhin, V., et al. (2020). Dense passage retrieval for open-domain question answering. *Proceedings of EMNLP 2020*.
- Lewis, P., et al. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. *Advances in NeurIPS 33*.
- Liu, N. F., et al. (2024). Lost in the middle: How language models use long contexts. *Transactions of the ACL, 12*, 157–173.
- McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. *Psychometrika, 12*(2), 153–157.
- Mitchell, M., et al. (2019). Model cards for model reporting. *Proceedings of FAT\* 2019*.
- National Institute of Standards and Technology (2023). *Artificial Intelligence Risk Management Framework (AI RMF 1.0)*, NIST AI 100-1.
- OWASP Foundation (2025). *OWASP Top 10 for Large Language Model Applications*.
- Rajpurkar, P., Jia, R., & Liang, P. (2018). Know what you don't know: Unanswerable questions for SQuAD. *Proceedings of ACL 2018*.
- Reimers, N., & Gurevych, I. (2019). Sentence-BERT: Sentence embeddings using Siamese BERT-networks. *Proceedings of EMNLP-IJCNLP 2019*.
- Robertson, S., & Zaragoza, H. (2009). The probabilistic relevance framework: BM25 and beyond. *Foundations and Trends in Information Retrieval, 3*(4), 333–389.
- Thakur, N., Reimers, N., Rücklé, A., Srivastava, A., & Gurevych, I. (2021). BEIR: A heterogeneous benchmark for zero-shot evaluation of information retrieval models. *NeurIPS 2021 Datasets and Benchmarks Track*.
- Xiao, S., Liu, Z., Zhang, P., & Muennighoff, N. (2023). C-Pack: Packaged resources to advance general Chinese embedding. *arXiv:2309.07597* (introduces the BGE embedding models).
