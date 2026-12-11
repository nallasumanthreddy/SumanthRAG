# PolicyRAG: a grounded, abstention-aware assistant for ATU graduate policy

INFT 5113 semester project (Fall 2026), Sumanth Reddy Nalla. The repository is at **Milestone 5: final product**. Final report: [`docs/milestone5_report.md`](docs/milestone5_report.md).

A question goes in. The system retrieves passages from the frozen ATU policy corpus, asks a local LLM to answer **only** from those passages, and returns one of three outcomes. It answers with citations, refers the user to where a missing detail is published, or refuses. Every response is logged with the data, code, config, prompt and model versions that produced it.

![Final architecture](docs/architecture_m5.png)

```
question -> hybrid retrieval: BM25 + bge-small dense, reciprocal-rank fusion -> top 5 passages
         -> gate 1 (score threshold; off, tau = 0)
         -> Llama 3.1 8B via Ollama, prompt answer_v2, JSON {evidence, status: answer|refer|insufficient, answer}  (gate 2)
         -> guards: malformed reply -> no answer; contact detail not in the passages -> removed
         -> citations + support check (diagnostic only) -> answer / referral / refusal -> log
```

**Final system:** condition `H:answer_v2` with guards, the default for the CLI, API and web page. `A` is the Milestone 3 baseline (BM25 + `answer_v1`) and `0` is the closed-book reference.

| Document | Contents |
|---|---|
| [`docs/milestone5_report.md`](docs/milestone5_report.md) | Final report: decisions and evidence, evaluation, failures, responsible use, threats to validity, reproducibility, future work |
| [`docs/data_card.md`](docs/data_card.md) | Corpus, safe acquisition, processing, evaluation sets |
| [`docs/model_card.md`](docs/model_card.md) | Models, settings, intended use, performance, failure modes, resources |
| [`docs/demo_plan.md`](docs/demo_plan.md) | Live demo script, unfamiliar-input procedure, backup evidence |
| [`docs/sources.md`](docs/sources.md) | Research and technical source record |
| [`docs/clean_env_check.md`](docs/clean_env_check.md) | Setup verified in a fresh clone |
| [`docs/m4_protocol.md`](docs/m4_protocol.md), [`docs/milestone4_response.md`](docs/milestone4_response.md) | Frozen evaluation protocol and the M4 evaluation |

## One-command setup (recommended)

Nothing needs to be installed beforehand. The script installs `uv` (which fetches Python 3.12 itself), the locked dependencies, Ollama and the `llama3.1:8b` model, then fetches and hash-verifies the corpus, rebuilds the chunks, runs the tests and asks one real question. Re-running it skips finished steps.

| OS | Command |
|---|---|
| Windows 10/11 | `powershell -ExecutionPolicy Bypass -File setup.ps1` |
| macOS / Linux | `bash setup.sh` |

Options: `-Model llama3.2:3b` / `--model llama3.2:3b` (8 GB machines; not evaluated), `-NoDense` / `--no-dense` (skip the dense-retrieval packages, about 1 GB with PyTorch; then use `--condition A:answer_v2`), `-SkipModel` / `--skip-model` (no Ollama; corpus and tests only). Dense packages are installed by default because the final system needs them. A Docker route also exists: `docker compose up -d ollama`, `docker compose --profile tools run --rm ollama-pull`, then `docker compose run --rm app python -m src.ask "..."`.

**One manual step may remain.** The graduate catalog host (`catalog.atu.edu`) sits behind bot protection that can answer scripted downloads with an empty page. If that happens, `scripts/fetch_corpus.py` says so and tells you which file to save from your browser into `data/raw/`; the SHA-256 check then confirms it is the frozen snapshot. The student handbook downloads normally.

## Quick start (Windows, PowerShell; manual route used for Milestones 3–4)

1. Install **Python 3.10–3.13** and **Ollama** (https://ollama.com/download). Start Ollama.
2. From this folder run:
   ```powershell
   powershell -ExecutionPolicy Bypass -File scripts\run_m3.ps1
   ```
   This creates `.venv`, installs dependencies, pulls `llama3.1:8b` (about 4.9 GB) and fetches and hash-verifies the corpus. It then rebuilds the chunks, runs the tests, records the hardware, runs the baseline on the demo and dev questions, and packages the submission. Everything printed is saved to `reports\run_m3_console.txt`.
   Add `-Dense` to include Condition B, or `-Model llama3.2:3b` on a machine with 8 GB RAM.
3. Ask your own question (activate the env first: `.venv\Scripts\Activate.ps1`):
   ```powershell
   python -m src.ask "How many graduate credit hours can I transfer in from another university?"   # final system
   python -m uvicorn src.api:app --port 8000        # then open http://127.0.0.1:8000
   ```

macOS/Linux: `bash scripts/run_m3.sh [--dense]`.

## Commands

| Purpose | Command |
|---|---|
| Fetch + verify corpus | `python scripts/fetch_corpus.py` |
| Rebuild chunks | `python -m src.ingest` then `python -m src.chunk` |
| One question (CLI) | `python -m src.ask "..." [--condition A] [--doc GC2627\|SH2026] [--json]` (condition = `0\|A\|B\|H[:prompt]`; default `H:answer_v2` is the final system, `A` the M3 baseline) |
| Replay the M5 guards on a saved run (no model needed) | `python -m src.guard_replay results/eval/20261128-085936-test-5c90` |
| Web UI + API | `python -m uvicorn src.api:app --port 8000` (`GET /health`, `POST /query`) |
| Run a question set | `python -m src.run_eval --split demo\|dev --conditions A,0[,B]` |
| Milestone 4 protocol run | `powershell -ExecutionPolicy Bypass -File scripts\run_m4.ps1 -Phase dev\|test` (protocol: `docs/m4_protocol.md`) |
| Retrieval-only A/B/H | `python -m src.retrieval_eval --split dev` (test needs `--final`) |
| Compare conditions (CIs, paired tests, error categories) | `python -m src.compare results/eval/<run> --baseline A --out results/compare/<name>` |
| Gate-1 sensitivity | `python -m src.threshold_sweep results/eval/<run> --condition A` |
| Blind manual scoring | fill `results/eval/<run>/scoring_sheet.csv`, then `python -m src.score_import results/eval/<run>` |
| Support-check diagnostic | `python -m src.checks.support_check_eval` |
| Write evaluation items | edit `eval/authoring_workbook.xlsx`, then `python -m src.eval_import [--split dev]` |
| Validate / lock eval set | `python -m src.eval_validate [--split dev]`; `python -m src.eval_validate --lock` |
| Tests | `python -m pytest -q tests` |
| Hardware + speed record | `python scripts/hw_probe.py` -> `reports/hardware.json` |
| Submission package | `python scripts/make_submission.py` -> `dist/` |

## Evaluation data and leakage rules

- `eval/authoring_plan.csv` assigns a randomly drawn passage (seed 13) to each of the 50 items: 10 dev and 40 test. The questions and gold answers were written by the student from those passages, assembled with eval/_items_draft.py and entered in `eval/authoring_workbook.xlsx`.
- The validator rejects empty or wrongly sized sets, wrong type counts, unknown chunk ids, demo look-alikes and dev/test near-duplicates. `--lock` refuses unless all 50 items pass.
- `src.run_eval --split test` refuses to run without `--final` and `eval/LOCK.json` (Milestone 4 only).
- `eval/demo_queries.jsonl` holds the six Milestone 2 demonstration queries. They are labelled for demonstration and are not part of the evaluation set.

## Data and redistribution

The corpus is two public ATU PDFs, frozen 2026-10-04 and identified by SHA-256 in `configs/corpus_manifest.json`. **They are not redistributed**: `data/raw/*.pdf` is git-ignored and excluded from the submission zip in `dist/`. `scripts/fetch_corpus.py` downloads them and refuses a file whose hash differs. (The Milestone 2 zip included them by mistake; this is corrected from Milestone 3 on.) Derived passages (`data/processed/chunks.jsonl`) are regenerated by `src.ingest` + `src.chunk`.

## Reproducibility

Each record in `results/runs.jsonl` and each `results/eval/<run>/run_config.json` stores the following:

- `git_commit`, `git_dirty` and `code_sha`, a content hash of `src/`, `configs/` and `prompts/`
- the config hashes and the chunk-file hash
- the prompt version and its hash
- the retriever settings
- the Ollama model name, **digest** and version

`reports/environment_freeze.txt` records exact package versions of the project environment (`scripts/run_m3.ps1` / `run_m3.sh` regenerate it). Decoding is deterministic (temperature 0, seed 13). Even so, quantised models can differ slightly across CPU and GPU builds, so all outputs are saved and scoring works from the saved files.

## Dependencies

- `uv.lock` pins every package exactly. `pyproject.toml` declares them, with the dense-retrieval packages as the `dense` extra.
- `requirements.txt` and `requirements-dense.txt` serve the pip route; PyMuPDF and rank-bm25 are pinned because their output must not drift.
- External: Ollama (https://ollama.com) with `llama3.1:8b` (about 4.9 GB). The embedding model `BAAI/bge-small-en-v1.5` (about 130 MB) is downloaded from Hugging Face on first use of conditions B or H.
- Hardware: about 8 GB free RAM for the 8B model; no GPU needed (40–90 s per answer on CPU).

## Secrets

None are needed: everything runs locally, with no API keys or accounts. The only settings are optional environment variables: `OLLAMA_HOST` (default `http://127.0.0.1:11434`) and `POLICYRAG_MODEL`. If you add secrets later, put them in `.env`, which is git-ignored, never in code or configs. `python scripts/scan_secrets.py` checks the tree for keys and tokens; run it before every commit.
