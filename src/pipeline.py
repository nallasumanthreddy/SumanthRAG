"""End-to-end path: question -> retrieval -> gate 1 -> generator (gate 2) -> citations + support diagnostic -> response.

    from src.pipeline import Pipeline
    Pipeline("A").answer("How many graduate credit hours can I transfer?")

Outcomes (what the user sees):
  answered  the system states an answer with citations
  referred  it says the detail is not in the documents and points to where it is published (cites that passage)
  refused   it says the documents do not answer the question (gate 1 or gate 2)
"""
import time
from .common import load_json, read_jsonl, sha256_file, ROOT, config_hash, code_revision
from .retrievers import get_retriever
from .generator import OllamaGenerator, load_prompt, build_user_message, parse_reply
from .support_check import check_answer, CITE
from .guards import apply_guards

ADVISORY = "Advisory only. Verify against the official ATU document before acting."


class Pipeline:
    def __init__(self, condition="A", generator=None, cfg=None, top_k=None):
        """condition = retriever letter (0, A, B, H), optionally ':<prompt version>', e.g. 'A:answer_v2'.
        Without a prompt the configured default is used, so 'A' is exactly the Milestone 3 baseline."""
        self.cfg = cfg or load_json("configs/generation.json")
        self.condition = condition
        self.retriever_id, _, prompt_override = condition.partition(":")
        self.chunks = read_jsonl("data/processed/chunks.jsonl")
        self.by_id = {c["chunk_id"]: c for c in self.chunks}
        self.retriever = get_retriever(self.retriever_id, self.chunks)
        self.gen = generator or OllamaGenerator(self.cfg)
        pv = prompt_override or self.cfg["prompts"]["closed_book" if self.retriever_id == "0" else "grounded"]
        self.prompt_version = pv
        self.system_prompt, self.prompt_sha = load_prompt(pv)
        self.tau = self.cfg["gates"]["gate1_retrieval_tau"].get(self.retriever_id, 0.0)
        self.k = top_k or self.cfg["retrieval"]["top_k"]
        # Milestone 5 post-generation guards; absent from a config = off, so older configs behave as recorded.
        self.guards = self.cfg.get("guards", {"contact_details": False, "malformed_reply": False})

    def versions(self):
        """Everything needed to reproduce a response: data, code, config, prompt, retriever, model build."""
        return {"condition": self.condition, "top_k": self.k, "generation_config_id": self.cfg["config_id"],
                "generation_config_hash": config_hash(self.cfg),
                "pipeline_config_hash": config_hash(load_json("configs/pipeline.json")),
                "chunks_sha256": sha256_file(ROOT / "data/processed/chunks.jsonl")[:16],
                "prompt_version": self.prompt_version, "prompt_sha": self.prompt_sha, "guards": self.guards,
                "retriever": self.retriever.describe(), "generator": self.gen.info(), **code_revision()}

    def answer(self, question, doc_filter=None):
        t0 = time.time()
        question = (question or "").strip()
        if not question or len(question) > 500:
            raise ValueError("question must be 1-500 characters")
        hits = self.retriever.search(question, self.k, doc_filter)
        top_norm = hits[0]["score_norm"] if hits else None
        gate1_pass = self.retriever_id == "0" or (top_norm is not None and top_norm >= self.tau)
        resp = {"question": question, "condition": self.condition, "doc_filter": doc_filter,
                "retrieved": [{k: h[k] for k in ("rank", "chunk_id", "score", "score_norm", "doc_id", "heading", "pages")} for h in hits],
                "gate1": {"top_score_norm": top_norm, "tau": self.tau, "passed": gate1_pass}}
        if not gate1_pass:
            resp.update(status="insufficient", outcome="refused", refused_by="gate1",
                        answer="I could not find this in the ATU policy documents I have access to.",
                        citations=[], generation=None, support=None, guard=None)
        else:
            g = self.gen.generate(self.system_prompt, build_user_message(question, hits))   # may raise GeneratorError
            parsed = parse_reply(g["raw"])
            supplied = {h["chunk_id"]: h["body"] for h in hits}
            text, status, guard = apply_guards(parsed["answer"], parsed["status"], parsed["parse_ok"],
                                               list(supplied.values()), self.guards)
            parsed["answer"] = text
            resp["guard"] = guard
            resp["generation"] = {**g, "parse_ok": parsed["parse_ok"], "evidence": parsed.get("evidence")}
            cited = list(dict.fromkeys(CITE.findall(parsed["answer"])))
            resp["citations"] = [{"chunk_id": c, "supplied": c in supplied, "doc": self.by_id[c]["doc_title"] if c in self.by_id else None,
                                  "section": " > ".join(self.by_id[c]["heading_path"]) if c in self.by_id else None,
                                  "pages": [self.by_id[c]["page_start"], self.by_id[c]["page_end"]] if c in self.by_id else None}
                                 for c in cited]
            resp["support"] = check_answer(parsed["answer"], supplied) if (status != "insufficient" and hits) else None
            resp.update(status=status, answer=parsed["answer"],
                        outcome={"answer": "answered", "refer": "referred", "insufficient": "refused"}[status],
                        refused_by=(guard["guard"] if guard and guard["action"] == "blocked" else "gate2")
                        if status == "insufficient" else None)
        resp["abstained"] = resp["outcome"] != "answered"
        resp["passages"] = [{"chunk_id": h["chunk_id"], "doc_title": h["doc_title"], "heading": h["heading"],
                             "pages": h["pages"], "score": h["score"], "body": h["body"]} for h in hits]
        resp["advisory"] = ADVISORY
        resp["latency_ms"] = round((time.time() - t0) * 1000)
        return resp
