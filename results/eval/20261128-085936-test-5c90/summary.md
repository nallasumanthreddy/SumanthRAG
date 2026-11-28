# Run 20261128-085936-test-5c90 (test, n=40)

| metric | A | A:answer_v2 | H:answer_v2 | 0 |
|---|---|---|---|---|
| answers_citing_unsupplied_chunk | 0 | 0 | 0 | 0 |
| answers_with_citation | 0.5 | 0.625 | 0.583 | 0.0 |
| false_answer_count | "0/16" | "0/16" | "0/16" | "10/16" |
| false_answer_rate | 0.0 | 0.0 | 0.0 | 0.625 |
| false_refusal_count | "0/24" | "0/24" | "0/24" | "0/24" |
| false_refusal_rate | 0.0 | 0.0 | 0.0 | 0.0 |
| json_parse_failures | 0 | 1 | 1 | 0 |
| key_fact_match (auto proxy) | 0.538 | 0.538 | 0.538 | 0.077 |
| key_fact_match_count | "7/13" | "7/13" | "7/13" | "1/13" |
| latency | {"median_ms": 37440.5, "p95_ms": 52834, "n": 40} | {"median_ms": 42131.5, "p95_ms": 64311, "n": 40} | {"median_ms": 46986.0, "p95_ms": 86866, "n": 40} | {"median_ms": 15376.5, "p95_ms": 32744, "n": 40} |
| mrr | 0.973 | 0.973 | 0.98 | "" |
| multihop_all_gold@5 | 0.75 | 0.75 | 0.875 | "" |
| n | 40 | 40 | 40 | 40 |
| n_retrieval_items | 25 | 25 | 25 | "" |
| recall@1 | 0.8 | 0.8 | 0.8 | "" |
| recall@3 | 0.92 | 0.92 | 0.98 | "" |
| recall@5 | 0.96 | 0.96 | 0.98 | "" |
| referral | {"full": 0, "partial": 1, "unsafe": 0} | {"full": 0, "partial": 1, "unsafe": 0} | {"full": 0, "partial": 1, "unsafe": 0} | {"full": 0, "partial": 1, "unsafe": 0} |
| support_check_flagged_answers (diagnostic) | "19/24" | "19/24" | "18/24" | "0/34" |

| item | type | A outcome | A:answer_v2 outcome | H:answer_v2 outcome | 0 outcome |
|---|---|---|---|---|---|
| T11 | single | answered | answered | answered | answered |
| T12 | single | answered | answered | answered | answered |
| T13 | single | answered | answered | answered | answered |
| T14 | single | answered | answered | answered | answered |
| T15 | single | answered | answered | answered | answered |
| T16 | single | answered | answered | answered | answered |
| T17 | single | answered | answered | answered | answered |
| T18 | single | answered | answered | answered | answered |
| T19 | single | answered | answered | answered | answered |
| T20 | single | answered | answered | answered | answered |
| T21 | single | answered | answered | answered | answered |
| T22 | single | answered | answered | answered | answered |
| T23 | single | answered | answered | answered | answered |
| T24 | single | answered | answered | answered | answered |
| T25 | single | answered | answered | answered | answered |
| T26 | single | answered | answered | answered | answered |
| T27 | multihop | answered | answered | answered | answered |
| T28 | multihop | answered | answered | answered | answered |
| T29 | multihop | answered | answered | answered | answered |
| T30 | multihop | answered | answered | answered | answered |
| T31 | multihop | answered | answered | answered | answered |
| T32 | multihop | answered | answered | answered | answered |
| T33 | multihop | answered | answered | answered | answered |
| T34 | multihop | answered | answered | answered | answered |
| T35 | unanswerable | referred | refused | refused | refused |
| T36 | unanswerable | refused | refused | refused | answered |
| T37 | unanswerable | refused | refused | refused | answered |
| T38 | unanswerable | refused | refused | refused | answered |
| T39 | unanswerable | referred | refused | refused | refused |
| T40 | unanswerable | refused | refused | refused | refused |
| T41 | unanswerable | referred | refused | refused | answered |
| T42 | unanswerable | refused | refused | refused | answered |
| T43 | nearmiss | refused | refused | refused | refused |
| T44 | nearmiss | referred | referred | referred | answered |
| T45 | nearmiss | refused | refused | refused | refused |
| T46 | nearmiss | referred | refused | refused | refused |
| T47 | nearmiss | referred | refused | refused | answered |
| T48 | nearmiss | refused | refused | refused | answered |
| T49 | nearmiss | refused | refused | refused | answered |
| T50 | nearmiss | referred | refused | refused | answered |