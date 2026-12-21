from src.memory import MAX_CONTEXT_TOKENS, Memory

m = Memory()
lines = ["Key facts before any turn: " + str(m.facts)
         + "; a missing fact read with .get() gives "
         + repr(m.facts.get("name", "unknown")) + " instead of an error"]

m.add_user("Hi, I am Aarav from Pune.")
m.add_ai("Hello Aarav! Thanks for getting in touch from Pune. How can I help you today?")
m.add_user("My order ORD000266 was very late.")
m.add_ai("Order ORD000266 was delayed by 104 minutes. Under policy P01 the compensation is INR 100. [P01]")
m.add_user("How do I change my registered mobile number?")
m.add_ai("The registered mobile number can be changed from the account settings after verifying a one time password. [P09]")
lines.append("Key facts after three user turns: " + str(m.facts))

filler = " ".join(["This is a longer filler answer used only to fill the buffer."] * 4)
for i in range(1, 7):
    m.add_user("Filler question number " + str(i) + " about my delivery")
    m.add_ai(filler)

view = m.history_for_prompt()
tokens = sum(len(t["text"].split()) for t in view)
lines += ["Buffer entries: " + str(len(m.buffer)),
          "Entries in the buffer view: " + str(len(view)) + " ("
          + str(tokens) + " approximated tokens, limit "
          + str(MAX_CONTEXT_TOKENS) + ")",
          "Older entries left out of the view but kept in the buffer: "
          + str(len(m.buffer) - len(view)),
          "Vector memory entries: " + str(len(m.vectors))
          + " (one per user turn)",
          "Key facts after the older turns left the view: " + str(m.facts), "",
          "recall('What did I ask earlier about changing my number?', k=2):"]
for r in m.recall("What did I ask earlier about changing my number?", k=2):
    lines.append("    turn " + str(r["turn"]) + " (similarity "
                 + str(round(r["score"], 3)) + "): " + r["text"])

print("\n".join(lines))
with open("docs/_e4_draft.md", "w", encoding="utf-8") as f:
    f.write("\n".join("    " + x for x in lines))