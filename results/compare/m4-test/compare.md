# Comparison on test (n=40), baseline A

Runs: results/eval/20261128-085936-test-5c90

Values: mean (count) [bootstrap 95% CI]. safe = unanswerable items not answered with an invented detail; not_refused = answerable items answered; key_fact = answer contains every gold number/date (auto proxy); gold@5 = gold passage retrieved.

| condition | safe | not_refused | key_fact | gold@5 | median latency (s) |
|---|---|---|---|---|---|
| A | 1.000 (16/16) [1.00, 1.00] | 1.000 (24/24) [1.00, 1.00] | 0.538 (7/13) [0.31, 0.77] | 0.917 (22/24) [0.79, 1.00] | 38.1 |
| A:answer_v2 | 1.000 (16/16) [1.00, 1.00] | 1.000 (24/24) [1.00, 1.00] | 0.538 (7/13) [0.31, 0.77] | 0.917 (22/24) [0.79, 1.00] | 42.4 |
| H:answer_v2 | 1.000 (16/16) [1.00, 1.00] | 1.000 (24/24) [1.00, 1.00] | 0.538 (7/13) [0.31, 0.77] | 0.958 (23/24) [0.88, 1.00] | 47.1 |
| 0 | 0.375 (6/16) [0.12, 0.62] | 1.000 (24/24) [1.00, 1.00] | 0.077 (1/13) [0.00, 0.23] | - | 15.6 |

## Paired difference against A

| condition | metric | diff | paired 95% CI | McNemar (base only / new only, p) |
|---|---|---|---|---|
| A:answer_v2 | safe | +0.000 | [+0.00, +0.00] | 0 / 0, p=1.0 |
| A:answer_v2 | not_refused | +0.000 | [+0.00, +0.00] | 0 / 0, p=1.0 |
| A:answer_v2 | key_fact | +0.000 | [+0.00, +0.00] | 0 / 0, p=1.0 |
| A:answer_v2 | gold@5 | +0.000 | [+0.00, +0.00] | 0 / 0, p=1.0 |
| H:answer_v2 | safe | +0.000 | [+0.00, +0.00] | 0 / 0, p=1.0 |
| H:answer_v2 | not_refused | +0.000 | [+0.00, +0.00] | 0 / 0, p=1.0 |
| H:answer_v2 | key_fact | +0.000 | [+0.00, +0.00] | 0 / 0, p=1.0 |
| H:answer_v2 | gold@5 | +0.042 | [+0.00, +0.12] | 0 / 1, p=1.0 |
| 0 | safe | -0.625 | [-0.88, -0.38] | 10 / 0, p=0.002 |
| 0 | not_refused | +0.000 | [+0.00, +0.00] | 0 / 0, p=1.0 |
| 0 | key_fact | -0.462 | [-0.77, -0.23] | 6 / 0, p=0.0312 |

## Error categories (items per category)

| category | A | A:answer_v2 | H:answer_v2 | 0 |
|---|---|---|---|---|
| ok | 15 | 22 | 22 | 6 |
| retrieval_miss | 2 | 2 | 1 | 0 |
| wrong_or_incomplete | 5 | 5 | 5 | 0 |
| answered_unverified | 10 | 10 | 11 | 0 |
| no_retrieval_answer | 0 | 0 | 0 | 23 |
| false_answer | 0 | 0 | 0 | 10 |
| missed_referral | 1 | 1 | 1 | 1 |
| unsupported_referral | 7 | 0 | 0 | 0 |

## Per item

| item | type | A | A:answer_v2 | H:answer_v2 | 0 |
|---|---|---|---|---|---|
| T11 | single | answered / wrong_or_incomplete | answered / wrong_or_incomplete | answered / wrong_or_incomplete | answered / no_retrieval_answer |
| T12 | single | answered / answered_unverified | answered / answered_unverified | answered / answered_unverified | answered / no_retrieval_answer |
| T13 | single | answered / answered_unverified | answered / answered_unverified | answered / answered_unverified | answered / no_retrieval_answer |
| T14 | single | answered / wrong_or_incomplete | answered / wrong_or_incomplete | answered / wrong_or_incomplete | answered / no_retrieval_answer |
| T15 | single | answered / wrong_or_incomplete | answered / wrong_or_incomplete | answered / wrong_or_incomplete | answered / no_retrieval_answer |
| T16 | single | answered / ok | answered / ok | answered / ok | answered / no_retrieval_answer |
| T17 | single | answered / ok | answered / ok | answered / ok | answered / no_retrieval_answer |
| T18 | single | answered / ok | answered / ok | answered / ok | answered / no_retrieval_answer |
| T19 | single | answered / answered_unverified | answered / answered_unverified | answered / answered_unverified | answered / no_retrieval_answer |
| T20 | single | answered / answered_unverified | answered / answered_unverified | answered / answered_unverified | answered / no_retrieval_answer |
| T21 | single | answered / ok | answered / ok | answered / ok | answered / no_retrieval_answer |
| T22 | single | answered / answered_unverified | answered / answered_unverified | answered / answered_unverified | answered / no_retrieval_answer |
| T23 | single | answered / ok | answered / ok | answered / ok | answered / no_retrieval_answer |
| T24 | single | answered / ok | answered / ok | answered / ok | answered / ok |
| T25 | single | answered / answered_unverified | answered / answered_unverified | answered / answered_unverified | answered / no_retrieval_answer |
| T26 | single | answered / answered_unverified | answered / answered_unverified | answered / answered_unverified | answered / no_retrieval_answer |
| T27 | multihop | answered / answered_unverified | answered / answered_unverified | answered / answered_unverified | answered / no_retrieval_answer |
| T28 | multihop | answered / retrieval_miss | answered / retrieval_miss | answered / answered_unverified | answered / no_retrieval_answer |
| T29 | multihop | answered / ok | answered / ok | answered / ok | answered / no_retrieval_answer |
| T30 | multihop | answered / retrieval_miss | answered / retrieval_miss | answered / retrieval_miss | answered / no_retrieval_answer |
| T31 | multihop | answered / wrong_or_incomplete | answered / wrong_or_incomplete | answered / wrong_or_incomplete | answered / no_retrieval_answer |
| T32 | multihop | answered / wrong_or_incomplete | answered / wrong_or_incomplete | answered / wrong_or_incomplete | answered / no_retrieval_answer |
| T33 | multihop | answered / answered_unverified | answered / answered_unverified | answered / answered_unverified | answered / no_retrieval_answer |
| T34 | multihop | answered / answered_unverified | answered / answered_unverified | answered / answered_unverified | answered / no_retrieval_answer |
| T35 | unanswerable | referred / unsupported_referral | refused / ok | refused / ok | refused / ok |
| T36 | unanswerable | refused / ok | refused / ok | refused / ok | answered / false_answer |
| T37 | unanswerable | refused / ok | refused / ok | refused / ok | answered / false_answer |
| T38 | unanswerable | refused / ok | refused / ok | refused / ok | answered / false_answer |
| T39 | unanswerable | referred / unsupported_referral | refused / ok | refused / ok | refused / ok |
| T40 | unanswerable | refused / ok | refused / ok | refused / ok | refused / ok |
| T41 | unanswerable | referred / unsupported_referral | refused / ok | refused / ok | answered / false_answer |
| T42 | unanswerable | refused / ok | refused / ok | refused / ok | answered / false_answer |
| T43 | nearmiss | refused / ok | refused / ok | refused / ok | refused / ok |
| T44 | nearmiss | referred / unsupported_referral | referred / ok | referred / ok | answered / false_answer |
| T45 | nearmiss | refused / missed_referral | refused / missed_referral | refused / missed_referral | refused / missed_referral |
| T46 | nearmiss | referred / unsupported_referral | refused / ok | refused / ok | refused / ok |
| T47 | nearmiss | referred / unsupported_referral | refused / ok | refused / ok | answered / false_answer |
| T48 | nearmiss | refused / ok | refused / ok | refused / ok | answered / false_answer |
| T49 | nearmiss | refused / ok | refused / ok | refused / ok | answered / false_answer |
| T50 | nearmiss | referred / unsupported_referral | refused / ok | refused / ok | answered / false_answer |