from src.llm import (NO_POLICY, answer_details, build_prompt, mock_llm, write_system_prompt)
from src.rag import load_store, retrieve

write_system_prompt()

query = "Can I use two coupons together?"
chunks = retrieve(query, 3, load_store())
prompt = build_prompt(query, chunks, [])

for label in ["Goal:", "Context:", "Constraint:", "Format:", "Example:"]:
    assert ("\n" + label + "\n") in ("\n" + prompt), label
assert "Example 1" in prompt and "Example 2" in prompt

first = mock_llm(prompt)
again = mock_llm(prompt)
assert first == again
assert first.endswith("[" + chunks[0]["policy_id"] + "]")
assert mock_llm(build_prompt(query, [], [], sufficient=False)) == NO_POLICY
memory = {"source": "MEMORY", "text": "Key facts: name is Aarav, city is Pune."}
assert mock_llm(build_prompt("What is my name?", [memory] + chunks, [])
                ).endswith("[MEMORY]")

lines = ["Static part saved to prompts/system_prompt.md.",
         "Prompt built for the question: " + query, ""]
lines += ["    " + x for x in prompt.splitlines()]
lines += ["", "mock_llm output: " + first,
          "Second call on the same prompt gives the same text: "
          + str(first == again),
          "Insufficient context gives exactly: " + NO_POLICY,
          "A [MEMORY] chunk placed first gives an answer ending in [MEMORY].",
          "", "Sample answers (MIN_SCORE is provisional until task 6):"]
for q in ["Do Gold members pay delivery fee on small orders?",
          "The app freezes whenever I open the cart"]:
    d = answer_details(q)
    lines.append("- " + q + " -> " + d["answer"] + " (top score "
                 + str(round(d["top_score"], 3)) + ")")

out = "\n".join(lines)
print(out)
with open("docs/_d5_draft.md", "w", encoding="utf-8") as f:
    f.write(out)