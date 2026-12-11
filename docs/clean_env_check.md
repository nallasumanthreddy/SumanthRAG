# Clean-environment setup check (Milestone 5, item 2)

**Date:** 2026-12-09, 04:07–04:18 UTC
**Machine:** the project laptop (Windows 11, CPU only)
**Method:** a fresh `git clone` of the repository into an empty temporary folder, outside the working copy. This means no `.venv`, no `data/raw` PDFs, no `data/processed` chunks and no `indexes/`. The uncommitted Milestone 5 changes were applied as a patch, so the check covers the code being submitted. Then the same steps `setup.ps1` runs:

| Step | Command | Result |
|---|---|---|
| Clone | `git clone <repo>` (HEAD `31b5299`) + M5 working-tree changes | OK |
| Dependencies | `uv sync --frozen --extra dense` (uv 0.12.5, exact versions from `uv.lock`) | OK; new `.venv` with Python 3.12 |
| Corpus | `uv run python scripts/fetch_corpus.py` | Handbook downloaded, **SHA-256 matches**. Catalog host returned a bot-protection page; the script detected it and printed the manual-save instruction. After the browser-saved file was placed in `data/raw/` (as the README describes), **SHA-256 matches**. |
| Rebuild | `uv run python -m src.ingest` then `uv run python -m src.chunk` | 294 chunks; `chunks.jsonl` sha256[:16] = **`f564b1752b17c795`**, identical to the value recorded in every M3/M4 run |
| Tests | `uv run python -m pytest -q tests` | **38 passed** |
| End to end, default final system (`H:answer_v2` + guards) | `uv run python -m src.ask "What GRE score do I need for the MBA program?"` | Downloaded the bge-small model, built the dense index, called Ollama. Result: **refused** (`status=insufficient`), which is correct: degree-program requirements are outside corpus v1.0. 212.6 s, including the first-time embedding of 294 chunks and model load. |

**What this does not cover.**

- uv, Ollama and the `llama3.1:8b` model were already installed on this machine, so the install-from-nothing branches of `setup.ps1` (installing uv and Ollama, pulling the model) were not exercised in this run.
- `setup.sh` (macOS/Linux) and the Docker route were not re-run for M5.
- The catalog download depends on the host's bot protection. It succeeded automatically on some earlier occasions and not on this one. This is why the manual-save fallback, guarded by the hash check, exists.

**Separately verified on the working copy (same day):**

- The default CLI question answered with `[GC2627-0051]`.
- The T44 question under condition A had its invented phone number removed by the guard.
- `src.guard_replay` reproduced the guard effects on the saved M4 runs.
