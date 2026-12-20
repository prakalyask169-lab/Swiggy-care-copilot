from src.rag import (build_store, fixed_chunks, keyword_retrieve, load_store, overlapping_policies, query_words, read_policies,
                     retrieve, section_chunks)

QUESTIONS = [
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

text = read_policies()
sec = section_chunks(text)
fix = fixed_chunks(text, 200)
sec_store = load_store()
fix_store = build_store(fix)

results = []
for n, (q, pid) in enumerate(QUESTIONS, 1):
    s = retrieve(q, 3, sec_store)
    f = retrieve(q, 3, fix_store)
    kw = keyword_retrieve(q, sec, 3)
    results.append({
        "n": n, "q": q, "pid": pid, "s_top": s[0], "f_top": f[0],
        "k_top": kw[0] if kw else None,
        "s1": s[0]["chunk_id"] == pid,
        "s3": any(r["chunk_id"] == pid for r in s),
        "f1": pid in overlapping_policies(f[0], sec),
        "f3": any(pid in overlapping_policies(r, sec) for r in f),
        "k1": bool(kw) and kw[0]["chunk_id"] == pid,
        "k3": any(r["chunk_id"] == pid for r in kw)})

BAR = chr(124)

def row(cells):
    return BAR + BAR.join(" " + str(c) + " " for c in cells) + BAR

def count(key):
    return sum(1 for r in results if r[key])

def pct(n):
    return str(n) + "/12 (" + str(round(100 * n / 12, 1)) + "%)"


lines = ["Fixed-size chunks: " + str(len(fix)) + ". Keyword baseline runs on "
         "the section chunks.", "",
         row(["method", "hit@1", "hit@3"]), row(["---"] * 3),
         row(["semantic, section chunks", pct(count("s1")), pct(count("s3"))]),
         row(["semantic, fixed-size chunks", pct(count("f1")), pct(count("f3"))]),
         row(["keyword baseline", pct(count("k1")), pct(count("k3"))]), "",
         row(["#", "question", "correct", "semantic section top-1",
              "semantic fixed top-1", "keyword top-1"]), row(["---"] * 6)]
for r in results:
    a = r["s_top"]["chunk_id"] + " (" + str(round(r["s_top"]["score"], 3)) + ")"
    a += "" if r["s1"] else " MISS"
    b = "/".join(overlapping_policies(r["f_top"], sec))
    b = r["f_top"]["chunk_id"] + " overlaps " + b + ("" if r["f1"] else " MISS")
    k = (r["k_top"]["chunk_id"] + " (" + str(r["k_top"]["score"]) + " words)"
         if r["k_top"] else "no match")
    k += "" if r["k1"] else " MISS"
    lines.append(row([r["n"], r["q"], r["pid"], a, b, k]))

def heading(pid):
    return next(c for c in sec if c["chunk_id"] == pid)["text"].splitlines()[0]

def detail(title, rows):
    lines.append("")
    lines.append(title)
    if not rows:
        lines.append("    none")
    for r in rows:
        lines.append("    Q" + str(r["n"]) + ": " + r["q"])
        lines.append("        correct policy: " + heading(r["pid"]))
        lines.append("        query words after stop-word removal: "
                     + ", ".join(query_words(r["q"])))


detail("Keyword baseline wrong at top-1 but semantic (section) right:",
       [r for r in results if not r["k1"] and r["s1"]])
detail("Semantic retrieval wrong at top-1 (section chunks):",
       [r for r in results if not r["s1"]])
detail("Semantic retrieval wrong at top-1 (fixed-size chunks):",
       [r for r in results if not r["f1"]])

out = "\n".join(lines)
print(out)
with open("docs/_d4_draft.md", "w", encoding="utf-8") as f:
    f.write(out)

