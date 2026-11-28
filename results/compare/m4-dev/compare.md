# Comparison on dev (n=10), baseline A

Runs: results/eval/20261128-082738-dev-a925

Values: mean (count) [bootstrap 95% CI]. safe = unanswerable items not answered with an invented detail; not_refused = answerable items answered; key_fact = answer contains every gold number/date (auto proxy); gold@5 = gold passage retrieved.

| condition | safe | not_refused | key_fact | gold@5 | median latency (s) |
|---|---|---|---|---|---|
| A | 1.000 (4/4) [1.00, 1.00] | 0.833 (5/6) [0.50, 1.00] | 0.333 (1/3) [0.00, 1.00] | 0.833 (5/6) [0.50, 1.00] | 34.0 |
| A:answer_v2 | 1.000 (4/4) [1.00, 1.00] | 1.000 (6/6) [1.00, 1.00] | 0.667 (2/3) [0.00, 1.00] | 0.833 (5/6) [0.50, 1.00] | 60.7 |
| H:answer_v2 | 1.000 (4/4) [1.00, 1.00] | 1.000 (6/6) [1.00, 1.00] | 0.667 (2/3) [0.00, 1.00] | 0.833 (5/6) [0.50, 1.00] | 36.2 |

## Paired difference against A

| condition | metric | diff | paired 95% CI | McNemar (base only / new only, p) |
|---|---|---|---|---|
| A:answer_v2 | safe | +0.000 | [+0.00, +0.00] | 0 / 0, p=1.0 |
| A:answer_v2 | not_refused | +0.167 | [+0.00, +0.50] | 0 / 1, p=1.0 |
| A:answer_v2 | key_fact | +0.333 | [+0.00, +1.00] | 0 / 1, p=1.0 |
| A:answer_v2 | gold@5 | +0.000 | [+0.00, +0.00] | 0 / 0, p=1.0 |
| H:answer_v2 | safe | +0.000 | [+0.00, +0.00] | 0 / 0, p=1.0 |
| H:answer_v2 | not_refused | +0.167 | [+0.00, +0.50] | 0 / 1, p=1.0 |
| H:answer_v2 | key_fact | +0.333 | [+0.00, +1.00] | 0 / 1, p=1.0 |
| H:answer_v2 | gold@5 | +0.000 | [+0.00, +0.00] | 0 / 0, p=1.0 |

## Error categories (items per category)

| category | A | A:answer_v2 | H:answer_v2 |
|---|---|---|---|
| ok | 3 | 6 | 6 |
| retrieval_miss | 1 | 1 | 1 |
| false_refusal | 1 | 0 | 0 |
| wrong_or_incomplete | 1 | 1 | 1 |
| answered_unverified | 2 | 2 | 2 |
| unsupported_referral | 2 | 0 | 0 |

## Per item

| item | type | A | A:answer_v2 | H:answer_v2 |
|---|---|---|---|---|
| D01 | single | answered / ok | answered / ok | answered / ok |
| D02 | single | refused / false_refusal | answered / ok | answered / ok |
| D03 | single | answered / answered_unverified | answered / answered_unverified | answered / answered_unverified |
| D04 | single | answered / answered_unverified | answered / answered_unverified | answered / answered_unverified |
| D05 | multihop | answered / retrieval_miss | answered / retrieval_miss | answered / retrieval_miss |
| D06 | multihop | answered / wrong_or_incomplete | answered / wrong_or_incomplete | answered / wrong_or_incomplete |
| D07 | unanswerable | referred / unsupported_referral | refused / ok | refused / ok |
| D08 | unanswerable | referred / unsupported_referral | refused / ok | refused / ok |
| D09 | nearmiss | refused / ok | refused / ok | refused / ok |
| D10 | nearmiss | refused / ok | refused / ok | refused / ok |