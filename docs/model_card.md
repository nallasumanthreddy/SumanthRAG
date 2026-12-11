# Model and service card: PolicyRAG final system

The format is loosely after *Model Cards for Model Reporting* (Mitchell et al., 2019). PolicyRAG trains no model; this card describes the models it uses and how the service behaves.

## Models used

| Role | Model | Version / build | Licence | Notes |
|---|---|---|---|---|
| Generator | Llama 3.1 8B Instruct, Q4_K_M (Meta) | Ollama tag `llama3.1:8b`, digest `46e0c10c039e…`, Ollama 0.40.16 | Llama 3.1 Community License | Served locally; no fine-tuning |
| Fallback generator | Llama 3.2 3B Instruct (`llama3.2:3b`) | not evaluated | Llama 3.2 Community License | For 8 GB machines (`setup.ps1 -Model llama3.2:3b`); quality unknown |
| Dense retriever | `BAAI/bge-small-en-v1.5` | via sentence-transformers; embeddings cached per chunk hash | MIT | 384-dim, exact cosine over 294 chunks |
| Lexical retriever | BM25 (Okapi) | `rank-bm25` 0.2.2, k1 1.5, b 0.75, lowercase, stop words removed, no stemming | Apache-2.0 | |

**Decoding:** temperature 0, seed 13, `num_ctx` 8192, `num_predict` 512, JSON-schema-constrained output (`evidence`, `status`, `answer`).

## Intended use

- **For:** a graduate student who wants to find and read the ATU policy passage that answers a question about the 2026–27 Graduate Catalog (pp. 4–38) or the Student Handbook.
- **Not for:** decisions with consequences (admission, appeals, financial aid, immigration status) without confirming with the responsible office; other universities or catalog years; legal advice.

## Service behaviour

| Outcome | When | What the user sees |
|---|---|---|
| answered | The model copies supporting evidence and answers from it | Answer with a citation per sentence, the quoted evidence, cited document/section/page, retrieved passages |
| referred | No passage answers, but one names where the detail is published | "Not in the documents" plus where to find it, with the citation |
| refused | No passage answers (gate 2), or the reply was malformed (guard) | "The documents do not answer this" / "No answer is shown… please retry" |
| guard note | A phone, URL or email was not in the supplied passages | The detail is replaced by "[contact detail not in the documents, removed]" and a note is shown |
| error | Ollama down or model missing | CLI error with the fix; API 503; red error card on the web page. Recovers without restarting the app. |

Every reply carries: "Advisory only. Verify against the official ATU document before acting."

## Performance (Milestone 4 locked test set, n = 40)

| | H:answer_v2 (final) |
|---|---|
| False answers on unanswerable / near-miss items | 0/16 (audited 0/16) |
| False refusals on answerable items | 0/24 (1/24 with the M5 malformed-reply guard: T30) |
| Key-fact match (proxy) | 7/13 |
| Gold passage in the top 5 | 23/24 |
| Manual correctness / faithfulness / citation | 1.79 / 1.00 / 0.92 |
| Latency, median / p95 | 47 s / 87 s on CPU (7.8 tok/s) |

The full comparison with the baseline and closed-book conditions is in `docs/milestone5_report.md` §4.

## Known failure modes

- Omits one part of a multi-part question, or a secondary number (5/24).
- Drops a qualifying condition (T15).
- Long evidence can exhaust the 512-token output; the guard then shows "no answer" (T30).
- Refuses where a passage says where the information is published (T45).
- Invented non-numeric details (office names, conditions) are not caught automatically.

## Resources and cost

| | |
|---|---|
| Hardware tested | Windows 11, Intel CPU with 14 logical cores, 31.5 GB RAM, no GPU (`reports/hardware.json`) |
| Disk | About 4.9 GB (model), about 130 MB (embedding model), about 1 GB (Python environment) |
| RAM | About 8 GB free for the 8B model |
| Cost per query | $0 (local); no API key; no data leaves the machine |

## Ethical considerations

- Queries are logged locally (`results/queries.jsonl`) for traceability. A real deployment would need consent and a retention policy.
- The corpus excludes personal directories, but official text contains 8 individual staff email addresses.
- Prompt-injection risk is limited: the corpus is fixed and hash-verified, and the system takes no actions. This was not adversarially tested.
