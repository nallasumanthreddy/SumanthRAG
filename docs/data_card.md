# Data card: PolicyRAG corpus v1.0 and evaluation sets

The structure follows *Datasheets for Datasets* (Gebru et al., 2021), shortened to what matters for this project.

## 1. Corpus

| | GC2627 | SH2026 |
|---|---|---|
| Title | 2026–2027 Graduate Catalog | ATU Student Handbook (online edition, PDF dated 2026-08-26) |
| Publisher | Arkansas Tech University (CourseLeaf export) | ATU Office of Student Affairs |
| Source URL | https://catalog.atu.edu/pdf/2026-2027%20Graduate%20Catalog.pdf | https://www.atu.edu/studenthandbook/ATU_Student_Handbook.pdf |
| SHA-256 | `a924b4624c151e1050e9cf947d40ed0f9da2d49f3bc2dea2e89d8167f750d5bf` | `cb3742f4b746dcaaf07ab151afe120091490f0f67bad012e20fbd6fcaa79de33` |
| Size / pages | 1,269,140 bytes / 104 pages | 1,092,589 bytes / 50 pages |
| Pages used | 4–38 | 10–50 |
| Excluded | pp. 1–3 (title, contents); *Administration & Faculty* (lists of named people); *Degree Programs* pp. 39–104 (curricula, out of scope for v1.0) | pp. 1–4 (cover, contents); pp. 5–9 (mission, songs, welcome letters, a leadership directory with personal names, phones and emails) |
| Chunks | 165 | 129 |

- **Frozen:** 2026-10-04 (corpus version v1.0), recorded in `configs/corpus_manifest.json` with server Last-Modified dates and the exclusion reasons.
- **Why these documents:** they are the official, institution-wide sources a graduate student is told to consult. Both are public.
- **Licence and redistribution:** public institutional documents, used for non-commercial coursework. **The PDFs are not redistributed.** `data/raw/*.pdf` is git-ignored and excluded from the submission zip.

## 2. Safe acquisition

```
python scripts/fetch_corpus.py        # or uv run python scripts/fetch_corpus.py; setup.ps1 / setup.sh call it
```

1. It downloads each PDF from its official URL. It identifies itself as coursework and makes one request per file, with no crawling.
2. It **verifies the SHA-256** against the manifest and refuses any other file. If ATU replaces a document, the check fails and says so: the project's results refer only to the frozen snapshot.
3. `catalog.atu.edu` serves an incomplete TLS certificate chain. The script then retries with the system `curl`, and as a last resort without TLS verification. Integrity does not rely on TLS, because the hash check rejects anything that is not the frozen file.
4. If the catalog host's bot protection returns an HTML page instead of the PDF, the script names the file to save manually from a browser into `data/raw/`; the hash check then confirms it.

Checked in a fresh clone on 2026-12-09 (`docs/clean_env_check.md`). The handbook downloaded and matched. The catalog host answered with a bot-protection page; the script detected it and printed the manual-save instruction. A browser-saved copy then passed the hash check.

## 3. Processing

| Step | Tool / setting | Output |
|---|---|---|
| Parse | PyMuPDF 1.28.2 (pinned); headings from font size + bold/italic, per-document levels in the manifest | `data/processed/sections.jsonl` |
| Normalise | NFKC, de-hyphenate line breaks, collapse whitespace | |
| Chunk | Heading-aware, ≤ 300 words (bge-small truncates at 512 tokens), min 40 words, 1-sentence overlap, heading path prepended; academic-calendar tables kept as rows | `data/processed/chunks.jsonl` (294 chunks, sha256[:16] `f564b1752b17c795`) |
| Quality report | Length distribution, duplicates, PII mentions, extraction artefacts | `reports/data_quality.json`, `reports/chunk_stats.json` |

- **Profile:** 35,772 words; chunk length median 91 words, max 300; 25 chunks under 40 words (short policy statements kept whole).
- **Duplicates:** 1 exact duplicate pair and 3 near-duplicate pairs (Jaccard ≥ 0.5), none across documents.
- **Personal data:** no student records. 43 email mentions (22 distinct role addresses, such as `registrar@atu.edu`, and 8 individual staff addresses that appear in the official text). Lists of named faculty and the leadership directory were excluded.
- **Known artefacts:** 3 URLs split by a line break and 1 email glued to the next word.
- **Rebuild:** `python -m src.ingest` then `python -m src.chunk`. The fresh-clone rebuild reproduced the identical chunk hash.

## 4. Evaluation sets

| File | Items | Composition | Use |
|---|---|---|---|
| `eval/questions_dev.jsonl` | 10 | 4 single, 2 multi-hop, 2 unanswerable, 2 near-miss | Development and the M4 dev decision |
| `eval/questions_test.jsonl` | 40 | 16 single, 8 multi-hop, 8 unanswerable, 8 near-miss (24 answer, 15 abstain, 1 refer) | Locked; run once with `--final` for M4 |
| `eval/demo_queries.jsonl` | 6 | Demonstration queries from M2 | Demo only; not part of the evaluation |

**How the items were made.**

1. `src/eval_sampler.py` drew one passage per item at random (seed 13, proportional to section size) to avoid hand-picking easy passages (`eval/authoring_plan.csv`).
2. Questions and gold answers were written by the student from those passages (`eval/_items_draft.py`used to assemble the workbook).
3. The author reviewed and edited them and entered them in `eval/authoring_workbook.xlsx`; `src/eval_import.py` imported them.
4. `src/eval_validate.py` rejects empty or wrongly sized sets, wrong type counts, unknown chunk ids, demo look-alikes and dev/test near-duplicates.
5. `--lock` wrote `eval/LOCK.json`: dev `55b8bf71…`, test `92d71c7e…`.

Each item has a question, a type, `answerable`, `expected_behavior`, a gold answer, and gold chunk ids (groups for multi-hop).

**Known limitations.** The items are written in catalog vocabulary and may be easier than real student questions; test recall@1 is 0.80, against 0.42 on dev. There is a single author and reviewer. There are no real-user questions.
