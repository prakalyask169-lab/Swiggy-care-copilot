import os
from src.rag import (build_store, load_store, read_policies, retrieve, save_store, section_chunks, STORE_PATH)

store = build_store(section_chunks(read_policies()))
save_store(store)
loaded = load_store()
assert len(loaded) == 12
assert all({"chunk_id", "text", "vector"} <= set(e) for e in loaded)
assert all(len(e["vector"]) == 384 for e in loaded)

lines = ["Store file: " + STORE_PATH + " (" + str(os.path.getsize(STORE_PATH)) + " bytes)", "Entries: " + str(len(loaded))
         + ", each with chunk_id, text and a 384-number vector", ""]
queries = ["My food reached after an hour, do I get anything for the wait?",
           "Can I use two coupons together?",
           "The app freezes whenever I open the cart"]
for q in queries:
    res = retrieve(q, k=3)
    scores = [r["score"] for r in res]
    assert scores == sorted(scores, reverse=True)
    lines.append("Query: " + q)
    for r in res:
        lines.append("    " + r["chunk_id"] + "  score " + str(round(r["score"], 4)))
    lines.append("")

out = "\n".join(lines)
print(out)
with open("docs/_d3_draft.md", "w", encoding="utf-8") as f:
    f.write(out)