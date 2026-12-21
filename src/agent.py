import re
from src.llm import MIN_SCORE, build_prompt, mock_llm
from src.memory import NAME
from src.text import classify_ticket
from src.tools import (check_delay_compensation, get_order_details, is_valid_order_id, predict_refund_risk, search_policy)

TOOLS = {"get_order_details": get_order_details,
         "check_delay_compensation": check_delay_compensation,
         "predict_refund_risk": predict_refund_risk,
         "search_policy": search_policy}

ID_LIKE = re.compile(r"\bORD\d+\b")
LATE = re.compile(r"\b(late|delay|delayed|compensation|compensate|wait|waiting"
                  r"|eta|promised|arrived|arrive)\b", re.IGNORECASE)
MEMORY_Q = re.compile(r"\b(my name|which order|remind me|what did i ask|earlier"
                      r"|where am i from|which city|i asked)\b", re.IGNORECASE)
RECALL_Q = re.compile(r"\b(earlier|what did i ask|i asked)\b", re.IGNORECASE)
REFUND = re.compile(r"\brefund", re.IGNORECASE)


def _entry(thought, action, action_input, observation):
    return {"thought": thought, "action": action, "action_input": action_input, "observation": observation}


def perceive(message):
    """Raw text, any order-ID-like strings, and the ticket category"""
    category = confidence = None
    if message.strip():
        category, confidence = classify_ticket(message)
    return {"text": message, "order_ids": ID_LIKE.findall(message), "category": category, "confidence": confidence}


def reason(message, percept, session):
    """Validate first, then choose tools with the rule table in docs/agent_report.md. Returns a plan with a Thought string"""
    cat = "Category " + str(percept["category"]) + ". "
    if not message.strip():
        return {"kind": "refuse", "thought": cat + "Rule 1: the message is "
                "empty, so refuse and call no tool.",
                "reply": "Sorry, your message is empty. Please type your "
                         "question and I will be happy to help."}
    for oid in percept["order_ids"]:
        if not is_valid_order_id(oid):
            return {"kind": "refuse", "thought": cat + "Rule 2: " + oid
                    + " is not a well-formed order ID, so refuse and call "
                    "no tool.",
                    "reply": "Sorry, " + oid + " is not a valid order ID. An "
                             "order ID is ORD followed by exactly six digits, "
                             "for example ORD000123. Please check it and "
                             "try again."}
    if (NAME.search(message) and not percept["order_ids"]
            and "?" not in message):
        return {"kind": "intro", "thought": cat + "Rule 3: the customer "
                "introduced themselves, so store the facts and greet, no tool."}
    if MEMORY_Q.search(message):
        kind = "memory_recall" if RECALL_Q.search(message) else "memory_facts"
        return {"kind": kind, "thought": cat + "Rule 4: this asks about the "
                "conversation itself, so answer from memory and call no tool."}
    order_id = percept["order_ids"][0] if percept["order_ids"] else None
    where = "in the message"
    if order_id is None and LATE.search(message):
        order_id = session.facts.get("last_order_id")
        where = "remembered from an earlier turn"
    if order_id:
        tools = ["get_order_details", "check_delay_compensation"]
        extra = ""
        if REFUND.search(message):
            tools.append("predict_refund_risk")
            extra = " and, because it mentions a refund, predict the refund risk"
        return {"kind": "order", "order_id": order_id, "tools": tools,
                "thought": cat + "Rule 5: the well-formed order ID " + order_id
                + " is " + where + ", so look the order up first, then check "
                "the delay compensation" + extra + "."}
    return {"kind": "policy", "thought": cat + "Rule 6: no order to act on and "
            "not a memory question, so treat it as a policy question and "
            "search the handbook."}


def _result(answer, trace, percept, recalled, history, dropped, prompt=None):
    return {"answer": answer, "trace": trace,
            "tools_called": [e["action"] for e in trace if e["action"] in TOOLS],
            "category": percept["category"],
            "confidence": percept["confidence"], "recalled": recalled,
            "buffer_tokens": sum(len(t["text"].split()) for t in history),
            "turns_dropped": dropped, "prompt": prompt}


def run_agent(message, session):
    """Perceive, Reason, Act, Observe. Returns the answer and the trace"""
    message = message if isinstance(message, str) else ""
    has_text = bool(message.strip())
    trace, history, recalled, dropped = [], [], [], 0

    # Perceive (memory is read before this turn is stored)
    if has_text:
        history = session.history_for_prompt()
        dropped = len(session.buffer) - len(history)
        recalled = session.recall(message)
        session.add_user(message)
    percept = perceive(message)

    # Reason
    plan = reason(message, percept, session)
    if plan["kind"] == "refuse":
        trace.append(_entry(plan["thought"], "refuse", {"message": message},
                            plan["reply"]))
        if has_text:
            session.add_ai(plan["reply"])
        return _result(plan["reply"], trace, percept, recalled, history, dropped)

    # Act
    results = {}
    if plan["kind"] == "order":
        for name in plan["tools"]:
            res = TOOLS[name](plan["order_id"])
            trace.append(_entry(plan["thought"], name,
                                {"order_id": plan["order_id"]}, res))
            results[name] = res
            if "error" in res:
                break
    elif plan["kind"] == "policy":
        res = TOOLS["search_policy"](message)
        short = [(r["chunk_id"], round(r["score"], 3)) for r in res["results"]]
        trace.append(_entry(plan["thought"], "search_policy",
                            {"query": message}, {"top3": short}))
        results["search_policy"] = res
    else:
        trace.append(_entry(plan["thought"], "read_memory",
                            {"kind": plan["kind"]},
                            session.key_facts_text()))

    # Observe
    if "error" in results.get("get_order_details", {}):
        reply = ("Sorry, I could not find order " + plan["order_id"]
                 + " in our records. Please check the order ID and try again.")
        trace.append(_entry("The order was not found, so refuse politely and "
                            "call no other tool.", "refuse",
                            {"order_id": plan["order_id"]}, reply))
        session.add_ai(reply)
        return _result(reply, trace, percept, recalled, history, dropped)

    facts, low = session.facts, message.lower()
    chunks, sufficient = [], True
    if plan["kind"] == "order":
        det = results["get_order_details"]
        comp = results["check_delay_compensation"]
        d = comp["delay_min"]
        what = ("was delayed by " + str(d) + " minutes" if d > 0
                else "was not delayed (delay " + str(d) + " minutes)")
        chunks.append({"source": comp["policy_id"], "text":
                       "Order " + plan["order_id"] + " " + what + " (promised "
                       + str(det["promised_eta_min"]) + ", actual "
                       + str(det["actual_delivery_min"]) + " minutes). Under "
                       "policy P01 the compensation is INR "
                       + str(comp["compensation_inr"]) + "."})
        if "predict_refund_risk" in results:
            r = results["predict_refund_risk"]
            chunks.append({"source": "MODEL", "text": "Refund risk for "
                           + plan["order_id"] + ": probability "
                           + str(r["risk_probability"]) + ", at or above the "
                           "threshold: " + str(r["at_or_above_threshold"]) + "."})
    elif plan["kind"] == "policy":
        found = results["search_policy"]["results"]
        sufficient = found[0]["score"] >= MIN_SCORE
        chunks = list(found) if sufficient else []
    elif plan["kind"] == "intro":
        text = "Hello " + facts.get("name", "") + "! Thanks for getting in touch"
        if facts.get("city"):
            text += " from " + facts.get("city", "")
        chunks.append({"source": "MEMORY",
                       "text": text + ". How can I help you today?"})
    elif plan["kind"] == "memory_facts":
        parts = []
        if "name" in low and facts.get("name", ""):
            parts.append("Your name is " + facts.get("name", "") + ".")
        if "order" in low and facts.get("last_order_id", ""):
            parts.append("You complained about order "
                         + facts.get("last_order_id", "") + ".")
        if ("city" in low or "from" in low) and facts.get("city", ""):
            parts.append("You are from " + facts.get("city", "") + ".")
        if not parts:
            parts.append(session.key_facts_text() + ".")
        chunks.append({"source": "MEMORY", "text": " ".join(parts)})
    else:  # memory_recall
        if recalled:
            r = recalled[0]
            chunks.append({"source": "MEMORY", "text": "Earlier, in turn "
                           + str(r["turn"]) + ", you asked: " + r["text"]
                           + " (similarity " + str(round(r["score"], 3)) + ")"})
        else:
            chunks.append({"source": "MEMORY",
                           "text": "There are no earlier turns to recall."})

    if facts:
        chunks.append({"source": "MEMORY", "text": session.key_facts_text()})
    extra = recalled[1:] if plan["kind"] == "memory_recall" else recalled
    for r in extra:
        chunks.append({"source": "MEMORY", "text": "Recalled turn "
                       + str(r["turn"]) + ": " + r["text"]})

    prompt = build_prompt(message, chunks, history, sufficient)
    answer = mock_llm(prompt)
    tags = [c.get("source") or c.get("policy_id") for c in chunks]
    trace.append(_entry("Feed the tool results and memory to mock_llm through "
                        "build_prompt.", "mock_llm",
                        {"context_sources": tags}, answer))
    session.add_ai(answer)
    return _result(answer, trace, percept, recalled, history, dropped, prompt)



