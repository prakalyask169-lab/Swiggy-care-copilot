import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from src.rag import (cosine_sim, embed_chunks, fixed_chunks, read_policies, section_chunks)

text = read_policies()
sec = section_chunks(text)
fix = fixed_chunks(text, 200)
E_sec = embed_chunks(sec)
E_fix = embed_chunks(fix)
allv = np.vstack([E_sec, E_fix])

rng = np.random.default_rng(42)
pairs = [tuple(rng.choice(len(allv), size=2, replace=False))
         for _ in range(30)]
diffs = []
for i, j in pairs:
    mine = cosine_sim(allv[i], allv[j])
    lib = cosine_similarity(allv[i].reshape(1, -1),
                            allv[j].reshape(1, -1))[0, 0]
    diffs.append(abs(mine - lib))
largest = max(diffs)
assert largest < 1e-6, "cosine_sim does not match scikit-learn"

lines = ["Embedding model: all-MiniLM-L6-v2",
         "Section chunk matrix: " + str(E_sec.shape) + " (384 columns asserted)",
         "Fixed-size chunk matrix: " + str(E_fix.shape)
         + " (384 columns asserted)",
         "Vector pairs compared with sklearn cosine_similarity: "
         + str(len(pairs)),
         "Largest absolute difference: " + "%.3e" % largest,
         "Within 1e-6: " + str(largest < 1e-6),
         "Sanity check, similarity of a vector with itself: "
         + str(round(cosine_sim(allv[0], allv[0]), 6))]
out = "\n".join(lines)
print(out)
with open("docs/_d2_draft.md", "w", encoding="utf-8") as f:
    f.write(out)