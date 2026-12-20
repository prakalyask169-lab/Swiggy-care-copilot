import re
from src.llm import MIN_SCORE, NO_POLICY, answer_details

IN_SCOPE = [
    ("My food reached after an hour, do I get anything for the wait?", "P01"),
    ("How long until the money is back in my bank account after cancelling?", "P02"),
    ("They forgot to include my raita", "P03"),
    ("The biryani was stone cold and soggy when it arrived", "P04"),
    ("Amount debited from my UPI but the order did not go through", "P05"),
    ("Can I pay by cash for a 3000 rupee order?", "P06"),
    ("I changed my mind right after placing the order, any charge?", "P07"),
    ("Can I use two coupons together?", "P08"),
    ("I got a new SIM and need to update my registered number", "P09"),
    ("The app freezes whenever I open the cart", "P10"),
    ("Do Gold members pay delivery fee on small orders?", "P11"),
    ("Nobody solved my issue for three days, who do I talk to?", "P12"),
]
OUT_SCOPE = ["What is the capital of Australia?",
             "Recommend a good laptop under 60000 rupees",
             "How do I invest in mutual funds?"]

BAR = chr(124)

def row(cells):
    return BAR + BAR.join(" " + str(c) + " " for c in cells) + BAR

def result(d):
    if d["answer"] == NO_POLICY:
        return "refused"
    m = re.search(r"\[(\w+)\]$", d["answer"])
    return "answered " + (m.group(1) if m else "?")


ins = [(n, q, p, answer_details(q)) for n, (q, p) in enumerate(IN_SCOPE, 1)]
outs = [(q, answer_details(q)) for q in OUT_SCOPE]

lowest = min(ins, key=lambda r: r[3]["top_score"])
highest = max(outs, key=lambda r: r[1]["top_score"])
correct = sum(1 for n, q, p, d in ins if result(d) == "answered " + p)
wrong_refusals = sum(1 for n, q, p, d in ins if d["answer"] == NO_POLICY)
refused = sum(1 for q, d in outs if d["answer"] == NO_POLICY)

lines = ["MIN_SCORE in src/llm.py: " + str(MIN_SCORE), "",
         row(["#", "query", "kind", "top-1 score", "top chunk", "result"]),
         row(["---"] * 6)]
for n, q, p, d in ins:
    lines.append(row([n, q, "in scope (" + p + ")",
                      round(d["top_score"], 3), d["top_chunk"], result(d)]))
for i, (q, d) in enumerate(outs, 13):
    lines.append(row([i, q, "out of scope", round(d["top_score"], 3),
                      d["top_chunk"], result(d)]))
lines += ["",
          "Lowest in-scope top-1 score: " + str(round(lowest[3]["top_score"], 3))
          + " (Q" + str(lowest[0]) + ")",
          "Highest out-of-scope top-1 score: "
          + str(round(highest[1]["top_score"], 3)) + " (" + highest[0] + ")"]
gap = lowest[3]["top_score"] - highest[1]["top_score"]
if gap > 0:
    mid = (lowest[3]["top_score"] + highest[1]["top_score"]) / 2
    lines.append("The scores are separated; the midpoint is "
                 + str(round(mid, 3)))
else:
    lines.append("The score ranges overlap; no threshold separates them fully")
lines += ["In-scope questions answered with the correct policy ID: "
          + str(correct) + " of 12",
          "In-scope questions wrongly refused: " + str(wrong_refusals) + " of 12",
          "Out-of-scope questions correctly refused: " + str(refused) + " of 3"]

out = "\n".join(lines)
print(out)
with open("docs/_d6_draft.md", "w", encoding="utf-8") as f:
    f.write(out)

