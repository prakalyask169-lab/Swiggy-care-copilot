from src.agent import run_agent
from src.memory import Memory

BAR = chr(124)

def row(cells):
    return BAR + BAR.join(" " + str(c) + " " for c in cells) + BAR

def compensation(result):
    for e in result["trace"]:
        if e["action"] == "check_delay_compensation":
            return e["observation"]
    return None


VALIDATION = [("Malformed order ID", "Where is ORD00026?"),
              ("Empty message", ""),
              ("Whitespace-only message", "    "),
              ("Well-formed ID that is not found", "ORD999999 never reached me")]
SCENARIOS = [
    ("ORD000266 was delivered so late, what do I get?", (104, 100)),
    ("Order ORD000047 arrived late", (58, 50)),
    ("ORD000009 reached after a long wait", (30, 50)),
    ("ORD000001 was a bit late", (29, 0)),
    ("ORD000002 was fine, just checking the status", (8, 0)),
    ("ORD999999 never reached me", "notfound"),
    ("Where is ORD00026?", "malformed"),
    ("How long does a card refund take?", "policy")]

lines = ["Validation behaviour (fresh session each):", ""]
for title, msg in VALIDATION:
    r = run_agent(msg, Memory())
    lines += [title + ": message " + repr(msg),
              "    tools called: " + str(r["tools_called"]),
              "    answer: " + r["answer"]]

lines += ["", row(["#", "message", "tools called", "delay", "INR",
                    "expected", "matches"]), row(["---"] * 7)]
answers = []
for n, (msg, exp) in enumerate(SCENARIOS, 1):
    r = run_agent(msg, Memory())
    tools, c = r["tools_called"], compensation(r)
    if isinstance(exp, tuple):
        shown = "delay " + str(exp[0]) + ", INR " + str(exp[1])
        ok = bool(c) and (c["delay_min"], c["compensation_inr"]) == exp
    elif exp == "notfound":
        shown = "only get_order_details, then refusal"
        ok = tools == ["get_order_details"] and "could not find" in r["answer"]
    elif exp == "malformed":
        shown = "rejected, no tool called"
        ok = tools == [] and "not a valid order ID" in r["answer"]
    else:
        shown = "search_policy used, P02 cited"
        ok = tools == ["search_policy"] and r["answer"].endswith("[P02]")
    lines.append(row([n, msg, ", ".join(tools) or "none",
                      c["delay_min"] if c else "-",
                      c["compensation_inr"] if c else "-", shown, ok]))
    answers.append("Scenario " + str(n) + " answer: " + r["answer"])
    if n == 1:
        first_trace = r["trace"]

lines += [""] + answers + ["", "Trace of scenario 1 (Thought, Action, Action input, Observation):"]
for e in first_trace:
    lines += ["    Thought: " + e["thought"], "    Action: " + e["action"],
              "    Action input: " + str(e["action_input"]),
              "    Observation: " + str(e["observation"]), ""]

out = "\n".join(lines)
print(out)
with open("docs/_e2_draft.md", "w", encoding="utf-8") as f:
    f.write(out)

