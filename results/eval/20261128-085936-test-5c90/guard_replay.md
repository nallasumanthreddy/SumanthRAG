# Guard replay on 20261128-085936-test-5c90

| condition | answers | contact details removed | malformed replies blocked |
|---|---|---|---|
| 0 | 40 | 5 | 0 |
| A | 40 | 1 | 0 |
| A:answer_v2 | 40 | 1 | 1 |
| H:answer_v2 | 40 | 0 | 1 |

| condition | item | type | guard | detail | status before -> after |
|---|---|---|---|---|---|
| 0 | T11 | single | contact_details | phone (479) 968-0382 | answer -> answer |
| 0 | T14 | single | contact_details | phone (479) 968-0234 | answer -> answer |
| 0 | T21 | single | contact_details | phone (479) 968-0343; email iss@atu.edu | answer -> answer |
| 0 | T30 | multihop | contact_details | phone (479) 968-0389; phone (479) 968-0234; email lisa.norris@atu.edu; email police@atu.edu | answer -> answer |
| 0 | T44 | nearmiss | contact_details | phone 1-800-538-9552; url www.milconnect.dod.mil; url http://www.milconnect.dod.mil | answer -> answer |
| A | T44 | nearmiss | contact_details | phone (888) 332-7337 | refer -> refer |
| A:answer_v2 | T30 | multihop | malformed_reply | - | answer -> insufficient |
| A:answer_v2 | T44 | nearmiss | contact_details | phone (888) 332-7337 | refer -> refer |
| H:answer_v2 | T30 | multihop | malformed_reply | - | answer -> insufficient |
