## Part D

RAG Report

---

### Task 1: Chunking


Section chunker: 12 chunks (P01, P02, P03, P04, P05, P06, P07, P08, P09, P10, P11, P12)
Fixed-size chunker (200 characters): 15 chunks
Handbook length: 2976 characters

Three fixed-size chunks that begin or end in the middle of a word:

F002 (characters 200 to 400):
' more after the promised ETA, the credit is 100 INR. Credits are added automatically within 24 hours and do not need a request.\\n\\n## P02 - Refund Timelines\\nApproved refunds go back to the original paym'

F003 (characters 400 to 600):
'ent method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was pl'

F004 (characters 600 to 800):
'aced.\\n\\n## P03 - Missing or Wrong Items\\nA missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery'


A fixed-size chunk ignores the structure of the handbook. A cut in the middle of a word or sentence leaves half a rule in one chunk and half in the next, so a retrieved chunk may miss the condition or the amount that makes the rule correct (for example the INR figure or the time limit). It can also mix the end of one policy with the start of the next, which makes the chunk match questions about both. The section chunker keeps each policy whole and carries its policy ID, so an answer can cite the right policy.



###Task 2: Embeddings and similarity

Embedding model: all-MiniLM-L6-v2
Section chunk matrix: (12, 384) (384 columns asserted)
Fixed-size chunk matrix: (15, 384) (384 columns asserted)
Vector pairs compared with sklearn cosine_similarity: 30
Largest absolute difference: 5.551e-16
Within 1e-6: True
Sanity check, similarity of a vector with itself: 1.0

cosine_sim(a, b) is written from scratch as the dot product of the two vectors divided by the product of their magnitudes (square roots of each vector's dot product with itself). It measures the angle between two embeddings: 1 means the same direction (the same meaning) and values near 0 mean unrelated text. It matches scikit-learn's cosine_similarity on all 30 tested pairs, with the largest absolute difference shown above.




###Task 3: Store and retrieve

Store file: data/processed/policy_chunks.json (124117 bytes)
Entries: 12, each with chunk_id, text and a 384-number vector

Query: My food reached after an hour, do I get anything for the wait?
    P04  score 0.446
    P01  score 0.3702
    P03  score 0.3179

Query: Can I use two coupons together?
    P08  score 0.4246
    P06  score 0.229
    P07  score 0.1725

Query: The app freezes whenever I open the cart
    P10  score 0.5306
    P04  score 0.1678
    P06  score 0.103

Store format: the section-chunk store is saved as the plain JSON text file data/processed/policy_chunks.json. Each entry holds the chunk ID, the original text and its 384-number vector, so it can be read without any special library.

retrieve(query, k=3, store=...) embeds the query with the same all-MiniLM-L6-v2 model, scores every chunk with the hand-written cosine_sim, sorts the scores from highest to lowest and returns the top k chunk IDs, texts and scores. With 12 chunks, scoring all of them directly is fast, so no vector database is needed.


