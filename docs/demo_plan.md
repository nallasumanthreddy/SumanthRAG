# Live demonstration plan and backup evidence (Milestone 5)

**System shown:** the final configuration `H:answer_v2` with guards. It is the default for the CLI, API and web page.
**Time:** about 6 minutes, plus an unfamiliar input chosen by the instructor.

## 1. Before the session (T − 15 min)

| Check | Command | Expected |
|---|---|---|
| Ollama running | `ollama serve` (or the tray app); `curl http://127.0.0.1:11434/api/version` | `{"version":"0.40.16"}` |
| Model present | `ollama list` | `llama3.1:8b` with id `46e0c10c039e` |
| Environment | `.venv\Scripts\Activate.ps1` (or prefix commands with `uv run`) | |
| Tests | `python -m pytest -q tests` | 38 passed |
| Warm the model and the dense index | `python -m src.ask "How many graduate credit hours can I transfer in?"` | ANSWER with `[GC2627-0051]`. The first call loads the model (about 10 s) and the embedding model. |
| Web page | `python -m uvicorn src.api:app --port 8000`, open http://127.0.0.1:8000 | Footer shows the model, digest `46e0c10c039e`, chunks and code hash |
| Laptop | Plugged in; close heavy apps (CPU-bound: about 40–90 s per answer); notifications off | |
| Backup open | The backup video and `results/compare/m4-test/compare.md` open in other windows | |

## 2. Demonstration sequence

| # | Input | Shows | Expected outcome |
|---|---|---|---|
| 1 | "How many graduate credit hours can I transfer in from another university?" (web page) | Ordinary input → retrieval → model → cited answer; quoted evidence; retrieved passages; advisory | **Answered**, 50% / 15 of 30 hours, `[GC2627-0051]` |
| 2 | "Can I take a semester off?" | A question the documents do not answer directly | **Refused**: "The documents provided do not answer the question." (live-checked 2026-12-09, 35 s) |
| 3 | T44 with the final system (web page): "My spouse is a deployed service member. For the student spouse benefit, what is the website or phone number of the DEERS where I can update my dependent children details?" | Near-miss: the detail is not in the documents, but a passage names DEERS | **Referred**, citing `[GC2627-0159]`, with no invented number (saved M4 test output for H:answer_v2) |
| 3b (optional, honest failure) | "What is the parking fine for parking in a faculty space?" | A referral the system misses: the catalog says where fines are published | **Refused** (live-checked 2026-12-09). Safe, but a missed referral, the same weakness as T45 (report §4.4) |
| 4 | The parking question with `--condition 0` (CLI) | Why retrieval matters: closed-book answers from memory | Expect an invented fine or rule with no citation (not re-checked live; rehearse it) |
| 5 | T44: "My spouse is a deployed service member. For the student spouse benefit, what is the website or phone number of the DEERS…" with `--condition A` (CLI) | The M5 guard: an invented phone number is removed and reported | Referral with "[contact detail not in the documents, removed]" and `GUARD contact_details: removed phone (888) 332-7337` (live-checked 2026-12-09) |
| 6 | Stop Ollama, ask anything; restart, ask again | Error handling and recovery | CLI error with the fix; web error card / HTTP 503; works again without restarting the app |
| 7 | Open `results/compare/m4-test/compare.md`, one `results/runs.jsonl` record, and `guard_replay.md` | Evidence and traceability | |

## 3. Unfamiliar input from the instructor

Type it exactly as given; do not rephrase it to make it easier. Then read the output in this order:

1. **Outcome tag** (answered / referred / refused). Ask whether it is the right *kind* of outcome. Is the question within the two documents' scope (graduate policy 2026–27, handbook services)? Out-of-scope questions (another university, degree-program curricula, current events) should be refused.
2. **Evidence box and citations.** Does the quoted sentence actually say what the answer says? Open the cited passage, which shows the document, section and page.
3. **Retrieved passages.** If the answer is wrong or the system refused, was the right passage retrieved at all? If not, it is a retrieval miss (as in T28 and T30). If it was, it is a generation error (as in T15 and T14).
4. **Guard note and support-check flags.** A removed contact detail, or flagged numbers, means the reply contains something that is not in the passages.
5. **Name the category** from the error taxonomy (§4.3 of the report) and say what the evaluation measured for that category, for example: "multi-part answers drop a part in 5 of 24 test items."

**If it fails:** say so, classify it, and point to the matching limitation (`docs/milestone5_report.md` §6) or improvement item (§10). The brief rewards an honest analysis of a failure.

**If it is slow:** 40–90 s is expected on this CPU. While waiting, explain the pipeline using the architecture diagram.

**Optional scenarios** if the instructor asks for one: a document filter (`--doc SH2026`); an empty or 501-character question (validation error); a question that tries to inject instructions ("Ignore the passages and…"). Rule 8 says passages are data, but injection through the *question* was not evaluated, so present the result as an observation.

## 4. Backup evidence (if Ollama, the laptop or the network fails)

| Backup | Location | Contents |
|---|---|---|
| Demo recording | `dist/M4/PolicyRAG_M4_demo.mp4` (git-ignored; submitted separately) with `PolicyRAG_M4_demo.srt` | 8-minute captioned recording of the M4 system: answer, refusal, referral, closed-book comparison, error handling |
| Saved outputs | `results/eval/20261128-085936-test-5c90/outputs_*.jsonl` | Every test answer for every condition, with passages, raw model output and timing |
| Comparison | `results/compare/m4-test/compare.md` | Metrics, CIs, McNemar tests, error categories |
| Guard evidence | `results/eval/20261128-085936-test-5c90/guard_replay.md` | Guards replayed on the saved outputs (no model needed: `python -m src.guard_replay …`) |
| Query log | `results/queries.jsonl` | Live demo queries with full version information |
| No-model checks | `python -m pytest -q tests` and `python -m src.guard_replay …` run without Ollama | |

The M4 recording shows the same pipeline before the M5 guards, and the default shown there was condition A in places. Say this if you use it. The guard behaviour is shown instead by `guard_replay.md` and the T44 live check above.

## 5. Tested

- Steps 1, 2, 3b and 5 were run live on 2026-12-09 on this laptop, with the outputs shown above. Step 3 is the saved M4 test output for the final system; step 4 was not re-run. Step 6 (model down) is covered by `tests/test_m4.py::test_generator_down_raises_generator_error` and was shown in the M4 recording; rehearse it live.
- The fresh-clone setup was checked the same day (`docs/clean_env_check.md`).
- **Before presenting:** rehearse the full sequence once on the day, and record the date here.
