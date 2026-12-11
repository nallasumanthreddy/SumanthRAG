"""Post-generation guards (Milestone 5). They look only at the reply and the passages that were supplied,
so their effect on any saved run can be replayed exactly without the model (src/guard_replay.py).

  contact_details   Every phone number, URL and email in the reply must appear in a supplied passage.
                    Ones that do not are removed and reported (the T44 failure: an invented DEERS number).
  malformed_reply   A reply that is not valid JSON (for example cut off at the output-token limit) is never
                    shown as an answer; the user gets a short "no answer" message instead (the T30 failure).
"""
import re

PHONE = re.compile(r"(?<!\d)(?:\+?1[\s.-]?)?(?:\(\d{3}\)\s?|\d{3}[\s.-])\d{3}[\s.-]\d{4}(?!\d)|(?<![\d-])\d{3}-\d{4}(?![\d-])")
URL = re.compile(r"(?:https?://|www\.)[^\s<>\"')\]]+|\b[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:edu|gov|org|com|mil)(?:/[^\s<>\"')\]]*)?", re.I)
EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")

REMOVED = "[contact detail not in the documents, removed]"
MALFORMED_ANSWER = ("No answer is shown because the model's reply was incomplete or malformed. "
                    "Please try again or rephrase the question.")


def _digits(s):
    return re.sub(r"\D", "", s)


def _norm_url(u):
    u = u.lower().rstrip(".,;:/")
    u = re.sub(r"^https?://", "", u)
    return re.sub(r"^www\.", "", u)


def contact_details(text):
    """Phones, URLs and emails in text, in order of appearance (emails are not also counted as URLs)."""
    emails = EMAIL.findall(text)
    no_email = EMAIL.sub(" ", text)
    return {"phone": PHONE.findall(no_email), "url": URL.findall(no_email), "email": emails}


def unsupported_contacts(answer, passage_texts):
    """Contact details in the answer that no supplied passage contains."""
    found = contact_details(answer)
    ctx = " ".join(passage_texts)
    ctx_phones = {_digits(p)[-7:] for p in contact_details(ctx)["phone"]}
    ctx_urls = [_norm_url(u) for u in contact_details(ctx)["url"]]
    ctx_low = ctx.lower()
    bad = []
    for p in found["phone"]:
        if _digits(p)[-7:] not in ctx_phones:
            bad.append({"kind": "phone", "value": p})
    for u in found["url"]:
        n = _norm_url(u)
        if not any(n in c or c in n for c in ctx_urls) and n not in ctx_low:
            bad.append({"kind": "url", "value": u})
    for e in found["email"]:
        if e.lower() not in ctx_low:
            bad.append({"kind": "email", "value": e})
    seen, uniq = set(), []
    for b in bad:
        if b["value"] not in seen:
            seen.add(b["value"]); uniq.append(b)
    return uniq


def apply_guards(answer, status, parse_ok, passage_texts, cfg=None):
    """Return (answer, status, report). report is None when no guard fired."""
    cfg = cfg or {}
    if cfg.get("malformed_reply", True) and not parse_ok:
        return MALFORMED_ANSWER, "insufficient", {"guard": "malformed_reply", "action": "blocked"}
    if cfg.get("contact_details", True) and status in ("answer", "refer"):
        bad = unsupported_contacts(answer, passage_texts)
        if bad:
            for b in bad:
                answer = answer.replace(b["value"], REMOVED)
            return answer, status, {"guard": "contact_details", "action": "removed", "details": bad}
    return answer, status, None
