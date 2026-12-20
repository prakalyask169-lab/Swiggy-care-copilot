from src.rag import fixed_chunks, read_policies, section_chunks

text = read_policies()
sec = section_chunks(text)
fix = fixed_chunks(text, 200)


def breaks_mid_word(c):
    s, e = c["start"], c["end"]
    starts = s > 0 and text[s - 1].isalnum() and text[s].isalnum()
    ends = e < len(text) and text[e - 1].isalnum() and text[e].isalnum()
    return starts or ends


examples = [c for c in fix if breaks_mid_word(c)][:3]
lines = ["Section chunker: " + str(len(sec)) + " chunks ("
         + ", ".join(c["chunk_id"] for c in sec) + ")",
         "Fixed-size chunker (200 characters): " + str(len(fix)) + " chunks",
         "Handbook length: " + str(len(text)) + " characters", "",
         "Three fixed-size chunks that begin or end in the middle of a word:"]
for c in examples:
    lines.append("")
    lines.append(c["chunk_id"] + " (characters " + str(c["start"]) + " to " + str(c["end"]) + "):")
    lines.append("    " + repr(c["text"]))

out = "\n".join(lines)
print(out)
with open("docs/_d1_draft.md", "w", encoding="utf-8") as f:
    f.write(out)