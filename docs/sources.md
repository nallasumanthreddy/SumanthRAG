# Research and technical source record

What each source was used for in PolicyRAG. Full citations are in `docs/milestone5_report.md` (References).

## Scholarly works

| Source | Used for | Where it shows up |
|---|---|---|
| Lewis et al. (2020), *Retrieval-augmented generation* | The core design: condition the generator on retrieved passages instead of parametric memory | D1; condition 0 vs. A |
| Ji et al. (2023), *Survey of hallucination in NLG* | Framing of fabrication risk; why closed-book answers are unsafe for specific facts | D1, §5 |
| Robertson & Zaragoza (2009), *BM25 and beyond* | BM25 baseline and its k1/b parameters | Condition A, `configs/pipeline.json` |
| Thakur et al. (2021), *BEIR* | Evidence that BM25 is a strong zero-shot baseline, consistent with our A vs. B result | D2 |
| Karpukhin et al. (2020), *Dense passage retrieval* | Motivation for dense retrieval (paraphrase matching) | Condition B |
| Reimers & Gurevych (2019), *Sentence-BERT* | Bi-encoder sentence embeddings; the sentence-transformers library | `src/retrievers.py` |
| Xiao et al. (2023), *C-Pack* (BGE models) | The bge-small-en-v1.5 embedding model and its query instruction | `configs/generation.json` |
| Cormack, Clarke & Büttcher (2009), *Reciprocal rank fusion* | Hybrid H: fuse rankings without calibrating scores; k = 60 from the paper | `HybridCondition` |
| Rajpurkar, Jia & Liang (2018), *SQuAD 2.0* | Unanswerable questions as a necessary part of QA evaluation | Unanswerable and near-miss item types |
| Kamath, Jia & Liang (2020), *Selective QA* | Abstention as a design goal; trade-off between coverage and risk | Gates 1 and 2, threshold sweep |
| Gao et al. (2023), *ALCE: generating text with citations* | Citation-per-sentence requirement and citation-quality scoring | Prompts, manual rubric |
| Liu et al. (2024), *Lost in the middle* | Why top-k is kept small (5) and the best passage comes first | Top-k sensitivity |
| Dubey et al. (2024), *The Llama 3 herd of models* | Generator model description | Model card |
| Efron & Tibshirani (1993), *Introduction to the bootstrap* | Paired bootstrap CIs | `src/stats.py` |
| McNemar (1947); Dietterich (1998) | Exact paired test for comparing two systems on the same items | `src/stats.py`, `src/compare.py` |
| Mitchell et al. (2019), *Model cards* | Structure of `docs/model_card.md` | |
| Gebru et al. (2021), *Datasheets for datasets* | Structure of `docs/data_card.md` | |
| Greshake et al. (2023), *Indirect prompt injection* | Threat model for passages as untrusted input | Prompt rule 8, §5 |

## Standards and guidance

| Source | Used for |
|---|---|
| NIST AI RMF 1.0 (NIST AI 100-1, 2023) | Framing of the responsible-use section (map, measure, manage) |
| OWASP Top 10 for LLM Applications (2025) | Prompt-injection (LLM01) and excessive-agency considerations; future adversarial tests |

## Technical documentation

| Source | Used for |
|---|---|
| Ollama documentation: REST API (`/api/chat`, `/api/tags`, `/api/version`), structured outputs (`format` with a JSON schema), model options | `src/generator.py` |
| Meta Llama 3.1 model card and licence | Model card, licence note |
| Hugging Face model card, `BAAI/bge-small-en-v1.5` | Query instruction, 512-token limit (→ 300-word chunks) |
| sentence-transformers documentation | Encoding with normalised embeddings |
| `rank-bm25` (PyPI / GitHub) | `BM25Okapi` |
| PyMuPDF documentation | Text spans with font size and flags for heading detection |
| FastAPI and Uvicorn documentation | `src/api.py` |
| uv documentation (`uv sync --frozen`, extras) | `setup.ps1`, `setup.sh`, `uv.lock` |

## Data sources

| Source | Used for |
|---|---|
| ATU 2026–2027 Graduate Catalog (PDF), catalog.atu.edu | Corpus, GC2627 |
| ATU Student Handbook (PDF, 2026-08-26), atu.edu | Corpus, SH2026 |

## Course material

- INFT 5113 milestone briefs 1–5 and the instructor's feedback on Milestones 2–4. The feedback responses are in each milestone report, §2.

## AI tools

See the AI-use disclosure in `docs/milestone5_report.md` §11.
