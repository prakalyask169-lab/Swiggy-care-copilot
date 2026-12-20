import os
import re
from src.rag import load_store, retrieve

MIN_SCORE = 0.25  # provisional; the final value is chosen from evidence in task 6
NO_POLICY = "No policy found for this question."

GOAL = ("You are a food-delivery care assistant. Answer the customer's "
        "question using the care policy handbook only.")
CONSTRAINT = ("Answer only from the Context. Cite the source tag of the policy "
              "you used in square brackets at the end of the answer, for "
              "example [P05]. If the Context does not contain the answer, say "
              "so plainly with the exact sentence: " + NO_POLICY
              + " Keep the answer under 80 words.")
FORMAT = ("Write the answer as plain text in one short paragraph and end it "
          "with the source tag in square brackets: <answer text> [P05]. "
          "If there is no answer, write exactly: " + NO_POLICY)
EXAMPLE = (
    "Example 1 (answers with a citation)\n"
    "Question: Can I use two coupons together?\n"
    "Retrieved chunk: [P08] Promo Codes and Discounts: Only one promo code "
    "can be applied to an order.\n"
    "Answer: Only one promo code can be applied to an order. [P08]\n\n"
    "Example 2 (refuses because no policy applies)\n"
    "Question: What is the capital of Australia?\n"
    "Retrieved chunk: none that answers the question.\n"
    "Answer: " + NO_POLICY)

_cache = {}

def _store():
    if "store" not in _cache:
        _cache["store"] = load_store()
    return _cache["store"]


def _tag(chunk):
    return chunk.get("source") or chunk.get("policy_id") or chunk.get("chunk_id")


def _render(chunk):
    """One line per chunk: [TAG] title: body"""
    lines = [x.strip() for x in chunk["text"].splitlines() if x.strip()]
    if lines and lines[0].startswith("#"):
        title = re.sub(r"^#+\s*P\d+\s*-\s*", "", lines[0])
        text = title + ": " + " ".join(lines[1:])
    else:
        text = " ".join(lines)
    return "[" + _tag(chunk) + "] " + text


def build_prompt(query, chunks, history=None, sufficient=True):
    """Return the whole prompt with the labelled sections Goal, Context,
    Constraint, Format and Example, then the history and the question"""
    status = "SUFFICIENT" if chunks and sufficient else "INSUFFICIENT"
    context = ("\n".join(_render(c) for c in chunks) if chunks
               else "(no relevant context found)")
    hist = "\n".join(t["role"] + ": " + t["text"] for t in (history or []))
    return "\n\n".join([
        "Goal:\n" + GOAL,
        "Context status: " + status,
        "Context:\n" + context,
        "Constraint:\n" + CONSTRAINT,
        "Format:\n" + FORMAT,
        "Example:\n" + EXAMPLE,
        "History:\n" + (hist or "(none)"),
        "Question:\n" + query])


def write_system_prompt(path="prompts/system_prompt.md"):
    """Save the static part of the prompt (everything except the chunks)"""
    os.makedirs("prompts", exist_ok=True)
    text = "\n\n".join([
        "# System prompt (static part)",
        "Goal:\n" + GOAL,
        "Context:\n(the retrieved chunks are inserted here at run time, each "
        "prefixed with its source tag such as [P05] or [MEMORY])",
        "Constraint:\n" + CONSTRAINT,
        "Format:\n" + FORMAT,
        "Example:\n" + EXAMPLE])
    with open(path, "w", encoding="utf-8") as f:
        f.write(text + "\n")


def mock_llm(prompt):
    """Deterministic stand-in for an LLM. It never uses the network. It builds
    its answer only from the first context chunk and ends it with that
    chunk's source tag"""
    status = re.search(r"^Context status: (\w+)$", prompt, re.MULTILINE)
    if not status or status.group(1) != "SUFFICIENT":
        return NO_POLICY
    if "\nContext:\n" not in prompt:
        return NO_POLICY
    block = prompt.split("\nContext:\n", 1)[1].split("\nConstraint:", 1)[0]
    for line in block.splitlines():
        m = re.match(r"^\[([A-Z0-9_]+)\]\s+(.*)$", line.strip())
        if m:
            tag, text = m.groups()
            words = text.split()
            if len(words) > 70:
                text = " ".join(words[:70])
            return text + " [" + tag + "]"
    return NO_POLICY


def answer_details(query, history=None, k=3):
    """Retrieve, decide whether the context is sufficient, build the prompt
    and call mock_llm. Returns a dictionary with the details"""
    chunks = retrieve(query, k, _store())
    top = chunks[0]["score"]
    sufficient = top >= MIN_SCORE
    prompt = build_prompt(query, chunks if sufficient else [], history or [],
                          sufficient)
    return {"answer": mock_llm(prompt), "top_score": top,
            "top_chunk": chunks[0]["chunk_id"], "sufficient": sufficient,
            "prompt": prompt}


def answer(query, history=None):
    """Answer a policy question using retrieval, the prompt and mock_llm"""
    return answer_details(query, history)["answer"]



