from src.tools import (check_delay_compensation, get_order_details, predict_refund_risk, search_policy)

BAR = chr(124)

def row(cells):
    return BAR + BAR.join(" " + str(c) + " " for c in cells) + BAR


EXPECTED = {"ORD000266": (104, 100), "ORD000047": (58, 50),
            "ORD000009": (30, 50), "ORD000001": (29, 0),
            "ORD000002": (8, 0)}

lines = [row(["order", "promised", "actual", "delay", "INR", "policy", "expected", "matches"]), row(["---"] * 8)]
for oid, (d, inr) in EXPECTED.items():
    det = get_order_details(oid)
    comp = check_delay_compensation(oid)
    ok = (comp["delay_min"], comp["compensation_inr"]) == (d, inr)
    lines.append(row([oid, det["promised_eta_min"], det["actual_delivery_min"],
                      comp["delay_min"], comp["compensation_inr"],
                      comp["policy_id"], str(d) + " and INR " + str(inr), ok]))

lines += ["", "Bad IDs return an error key and never raise:"]
for fn in (get_order_details, check_delay_compensation, predict_refund_risk):
    for bad in ("ORD00026", "ORD999999"):
        lines.append("- " + fn.__name__ + "(" + repr(bad) + "): " + str(fn(bad)))

lines += ["", "predict_refund_risk('ORD000266'): "
          + str(predict_refund_risk("ORD000266")), "",
          "search_policy('How long does a card refund take?') top 3:"]
for r in search_policy("How long does a card refund take?")["results"]:
    lines.append("- " + r["chunk_id"] + " (score " + str(round(r["score"], 3)) + ")")
lines.append("")
tools = (get_order_details, check_delay_compensation, predict_refund_risk,
         search_policy)
lines.append("All four tools have docstrings: " + str(all(f.__doc__ for f in tools)))

out = "\n".join(lines)
print(out)
with open("docs/_e1_draft.md", "w", encoding="utf-8") as f:
    f.write(out)

