# Run 20261128-082738-dev-a925 (dev, n=10)

| metric | A | A:answer_v2 | H:answer_v2 |
|---|---|---|---|
| answers_citing_unsupplied_chunk | 0 | 0 | 0 |
| answers_with_citation | 1.0 | 0.833 | 0.833 |
| false_answer_count | "0/4" | "0/4" | "0/4" |
| false_answer_rate | 0.0 | 0.0 | 0.0 |
| false_refusal_count | "1/6" | "0/6" | "0/6" |
| false_refusal_rate | 0.167 | 0.0 | 0.0 |
| json_parse_failures | 0 | 0 | 0 |
| key_fact_match (auto proxy) | 0.333 | 0.667 | 0.667 |
| key_fact_match_count | "1/3" | "2/3" | "2/3" |
| latency | {"median_ms": 31949.0, "p95_ms": 62153, "n": 10} | {"median_ms": 53388.0, "p95_ms": 105324, "n": 10} | {"median_ms": 34281.0, "p95_ms": 111211, "n": 10} |
| mrr | 0.681 | 0.681 | 0.722 |
| multihop_all_gold@5 | 0.5 | 0.5 | 0.5 |
| n | 10 | 10 | 10 |
| n_retrieval_items | 6 | 6 | 6 |
| recall@1 | 0.417 | 0.417 | 0.417 |
| recall@3 | 0.75 | 0.75 | 0.917 |
| recall@5 | 0.917 | 0.917 | 0.917 |
| support_check_flagged_answers (diagnostic) | "3/5" | "2/6" | "3/6" |

| item | type | A outcome | A:answer_v2 outcome | H:answer_v2 outcome |
|---|---|---|---|---|
| D01 | single | answered | answered | answered |
| D02 | single | refused | answered | answered |
| D03 | single | answered | answered | answered |
| D04 | single | answered | answered | answered |
| D05 | multihop | answered | answered | answered |
| D06 | multihop | answered | answered | answered |
| D07 | unanswerable | referred | refused | refused |
| D08 | unanswerable | referred | refused | refused |
| D09 | nearmiss | refused | refused | refused |
| D10 | nearmiss | refused | refused | refused |