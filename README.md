# PolicyRAG — grounded, abstention-aware assistant for ATU graduate policy

INFT 5113 semester project (Fall 2026). This repository is at **Milestone 2: data and system design**.

## What works now
| Step | Command | Output |
|---|---|---|
| Verify frozen corpus (SHA-256) + parse PDFs | `python -m src.ingest` | `data/processed/blocks.jsonl`, `reports/ingest_stats.json` |
| Heading-aware chunking | `python -m src.chunk` | `data/processed/chunks.jsonl`, `reports/chunk_stats.json` |
| Data-quality / PII profile | `python -m src.data_quality` | `reports/data_quality.json` |
| Ligature-normalization check | `python -m src.checks.normalization_effect` | console + run log |
| Condition A baseline (BM25) | `python -m src.bm25_retriever "your question"` | ranked chunks + run log |
| Seeded eval authoring plan | `python -m src.eval_sampler` | `eval/authoring_plan.csv` |
| Eval file validation / leakage checks | `python -m src.eval_validate [--lock] [--check-absent "..."]` | console |
| Metric unit tests | `python -m pytest -q tests` | 4 passing |
| Everything above | `bash scripts/run_m2.sh` | |

Every run appends a record (run_id, git commit, config hash, corpus/chunk hashes) to `results/runs.jsonl`.

## Setup
```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```
Download the two source PDFs into `data/raw/` using the URLs in `configs/corpus_manifest.json`
(raw PDFs are not committed). `src.ingest` refuses to run if either file's SHA-256 differs from the manifest.

## Secrets
None are required: every model runs locally (Ollama, Hugging Face weights). `.env` is git-ignored;
`.env.example` holds only the local Ollama address. Run `python scripts/scan_secrets.py` before every commit/submission.

## Layout
```
configs/   corpus_manifest.json (sources, hashes, inclusion rule) · pipeline.json (all parameters + seed)
src/       ingest · chunk · bm25_retriever · data_quality · eval_sampler · eval_validate · metrics · common
eval/      authoring_plan.csv · questions_dev.jsonl · questions_test.jsonl · LOCK.json (after freeze)
reports/   generated statistics       results/  runs.jsonl experiment log
scripts/   run_m2.sh · scan_secrets.py · hw_probe.py
```
