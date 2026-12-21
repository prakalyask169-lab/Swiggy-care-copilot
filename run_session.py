from src.agent import run_agent
from src.memory import MAX_CONTEXT_TOKENS, Memory

TURNS = [
    "Hi, I am Aarav from Pune.",
    "My order ORD000266 was very late.",
    "Will I get any compensation for it?",
    "Also what is the refund timeline for UPI?",
    "Can I use two promo codes next time?",
    "How do I change my registered mobile number?",
    "Do Gold members get free delivery?",
    "The app freezes on the cart page.",
    "What is the cancellation fee after the restaurant accepts?",
    "Is Cash on Delivery allowed for a 2500 rupee order?",
    "Remind me which order I complained about and what is my name?",
    "What did I ask earlier about changing my number?",
]

session = Memory()
results = []
lines = ["Scripted session: 12 turns in one session (MAX_CONTEXT_TOKENS = "
         + str(MAX_CONTEXT_TOKENS) + ", tokens approximated as words)", ""]
for n, text in enumerate(TURNS, 1):
    r = run_agent(text, session)
    results.append(r)
    recalled = ", ".join("turn " + str(x["turn"]) + " (similarity "
                         + str(round(x["score"], 3)) + ")"
                         for x in r["recalled"]) or "none"
    dropped = ("yes, " + str(r["turns_dropped"])
               + " older entries left out of the view"
               if r["turns_dropped"] else "no")
    lines += ["Turn " + str(n),
              "  User: " + text,
              "  Answer: " + r["answer"],
              "  Tools called: " + (", ".join(r["tools_called"]) or "none"),
              "  Buffer view size: " + str(r["buffer_tokens"])
              + " approximated tokens",
              "  Older turns dropped from the buffer view: " + dropped,
              "  Recalled turns: " + recalled, ""]

t3, t11, t12 = results[2], results[10], results[11]
checks = [
    ("Turn 3 (no order ID) answers delay 104, INR 100 for ORD000266",
     all(s in t3["answer"] for s in ("104", "INR 100", "ORD000266"))),
    ("Turn 11 names ORD000266 and Aarav",
     "ORD000266" in t11["answer"] and "Aarav" in t11["answer"]),
    ("Turn 11: older turns were dropped from the buffer view",
     t11["turns_dropped"] > 0),
    ("Turn 12 recalled turn 6 first",
     bool(t12["recalled"]) and t12["recalled"][0]["turn"] == 6),
    ("Turn 12 answer mentions the registered mobile number question",
     "registered mobile number" in t12["answer"]),
    ("Buffer view never above " + str(MAX_CONTEXT_TOKENS) + " tokens",
     max(r["buffer_tokens"] for r in results) <= MAX_CONTEXT_TOKENS)]
lines.append("Checks:")
lines += ["  " + name + ": " + str(ok) for name, ok in checks]
lines += ["", "Memory component that supplied each answer:",
          "  Turn 3: key facts (the last order ID ORD000266 remembered from turn 2)",
          "  Turn 11: key facts (name and last order ID), after older turns "
          "were dropped from the buffer view",
          "  Turn 12: vector memory (recall of turn 6)"]

out = "\n".join(lines)
print(out)
with open("docs/_e5_draft.md", "w", encoding="utf-8") as f:
    f.write("\n".join("    " + x for x in lines))

