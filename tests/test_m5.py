"""Milestone 5: post-generation guards and the final-system defaults."""
from src.guards import unsupported_contacts, apply_guards, REMOVED, MALFORMED_ANSWER
from src.pipeline import Pipeline
from src.generator import ScriptedGenerator
from src.common import load_json

PASSAGE = "Contact the Registrar at (479) 968-0272 or registrar@atu.edu, or see https://www.atu.edu/registrar/forms."


def test_contact_in_passage_is_kept():
    assert unsupported_contacts("Call 479-968-0272 or email registrar@atu.edu [GC2627-0001].", [PASSAGE]) == []
    assert unsupported_contacts("See atu.edu/registrar/forms.", [PASSAGE]) == []


def test_invented_phone_is_removed_t44():
    ans = "The detail is not in the documents; contact DEERS at (888) 332-7337."
    text, status, rep = apply_guards(ans, "refer", True, ["DEERS keeps records of dependents."])
    assert "(888) 332-7337" not in text and REMOVED in text and status == "refer"
    assert rep["guard"] == "contact_details" and rep["details"] == [{"kind": "phone", "value": "(888) 332-7337"}]


def test_invented_email_and_url_are_removed():
    bad = unsupported_contacts("Write to help@example.org or visit www.fake.edu/page.", [PASSAGE])
    assert {b["kind"] for b in bad} == {"email", "url"}


def test_malformed_reply_is_blocked_t30():
    text, status, rep = apply_guards('{"evidence": "very long text that was cut', "answer", False, [PASSAGE])
    assert text == MALFORMED_ANSWER and status == "insufficient" and rep["action"] == "blocked"


def test_refusals_are_untouched():
    assert apply_guards("The documents do not answer this.", "insufficient", True, [PASSAGE])[2] is None


def test_pipeline_applies_guards_and_records_them():
    reply = '{"status": "refer", "answer": "Not in the documents; call 1-800-555-0199."}'
    r = Pipeline("A", generator=ScriptedGenerator([reply])).answer("What is the DEERS phone number?")
    assert r["guard"]["guard"] == "contact_details" and "555-0199" not in r["answer"]
    r = Pipeline("A", generator=ScriptedGenerator(['{"status": "answer", "answer": "cut of'])).answer("How many hours?")
    assert r["outcome"] == "refused" and r["refused_by"] == "malformed_reply"


def test_guards_off_reproduces_milestone4_behaviour():
    cfg = load_json("configs/generation.json"); cfg.pop("guards")
    reply = '{"status": "refer", "answer": "Call 1-800-555-0199."}'
    r = Pipeline("A", generator=ScriptedGenerator([reply]), cfg=cfg).answer("What is the DEERS phone number?")
    assert r["guard"] is None and "1-800-555-0199" in r["answer"]


def test_final_system_is_the_default():
    import src.api as api, src.ask  # noqa: F401
    assert api.Query(question="x").condition == "H:answer_v2"
