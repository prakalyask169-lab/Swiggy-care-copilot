Part D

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




###Task 4: Retrieval evaluation 

Fixed-size chunks: 15. Keyword baseline runs on the section chunks.

| method | hit@1 | hit@3 |
| --- | --- | --- |
| semantic, section chunks | 10/12 (83.3%) | 11/12 (91.7%) |
| semantic, fixed-size chunks | 10/12 (83.3%) | 11/12 (91.7%) |
| keyword baseline | 5/12 (41.7%) | 6/12 (50.0%) |

| # | question | correct | semantic section top-1 | semantic fixed top-1 | keyword top-1 |
| --- | --- | --- | --- | --- | --- |
| 1 | My food reached after an hour, do I get anything for the wait? | P01 | P04 (0.446) MISS | F005 overlaps P03/P04 MISS | P04 (2 words) MISS |
| 2 | How long until the money is back in my bank account after cancelling? | P02 | P02 (0.534) | F003 overlaps P02 | P05 (1 words) MISS |
| 3 | They forgot to include my raita | P03 | P03 (0.308) | F004 overlaps P02/P03 | no match MISS |
| 4 | The biryani was stone cold and soggy when it arrived | P04 | P04 (0.276) | F005 overlaps P03/P04 | P04 (1 words) |
| 5 | Amount debited from my UPI but the order did not go through | P05 | P05 (0.519) | F006 overlaps P04/P05 | P02 (2 words) MISS |
| 6 | Can I pay by cash for a 3000 rupee order? | P06 | P06 (0.551) | F008 overlaps P06/P07 | P01 (1 words) MISS |
| 7 | I changed my mind right after placing the order, any charge? | P07 | P07 (0.409) | F009 overlaps P07 | P07 (3 words) |
| 8 | Can I use two coupons together? | P08 | P08 (0.425) | F010 overlaps P07/P08 | no match MISS |
| 9 | I got a new SIM and need to update my registered number | P09 | P09 (0.491) | F011 overlaps P08/P09 | P09 (2 words) |
| 10 | The app freezes whenever I open the cart | P10 | P10 (0.531) | F013 overlaps P10/P11 | P10 (1 words) |
| 11 | Do Gold members pay delivery fee on small orders? | P11 | P11 (0.662) | F008 overlaps P06/P07 MISS | P11 (4 words) |
| 12 | Nobody solved my issue for three days, who do I talk to? | P12 | P03 (0.332) MISS | F015 overlaps P12 | P02 (1 words) MISS |

Keyword baseline wrong at top-1 but semantic (section) right:
    Q2: How long until the money is back in my bank account after cancelling?
        correct policy: ## P02 - Refund Timelines
        query words after stop-word removal: long, money, bank, account, cancelling
    Q3: They forgot to include my raita
        correct policy: ## P03 - Missing or Wrong Items
        query words after stop-word removal: forgot, include, raita
    Q5: Amount debited from my UPI but the order did not go through
        correct policy: ## P05 - Failed Payments with Amount Deducted
        query words after stop-word removal: debited, upi, order, did
    Q6: Can I pay by cash for a 3000 rupee order?
        correct policy: ## P06 - Cash on Delivery Rules
        query words after stop-word removal: pay, cash, rupee, order
    Q8: Can I use two coupons together?
        correct policy: ## P08 - Promo Codes and Discounts
        query words after stop-word removal: use, coupons

Semantic retrieval wrong at top-1 (section chunks):
    Q1: My food reached after an hour, do I get anything for the wait?
        correct policy: ## P01 - Late Delivery Compensation
        query words after stop-word removal: food, reached, hour, wait
    Q12: Nobody solved my issue for three days, who do I talk to?
        correct policy: ## P12 - Escalation
        query words after stop-word removal: solved, issue, days, talk

Semantic retrieval wrong at top-1 (fixed-size chunks):
    Q1: My food reached after an hour, do I get anything for the wait?
        correct policy: ## P01 - Late Delivery Compensation
        query words after stop-word removal: food, reached, hour, wait
    Q11: Do Gold members pay delivery fee on small orders?
        correct policy: ## P11 - Gold Membership Benefits
        query words after stop-word removal: gold, members, pay, delivery, fee, small, orders


Vocabulary gaps (keyword baseline fails, semantic retrieval succeeds):
- Q2: the question says "money back" and "bank account", but the policy says "refund" and "original payment method".
- Q3: the question says "forgot to include", but the policy says "missing or incorrect item"; no query word appears in any policy.
- Q5: the question says "debited" and "did not go through", but the policy says "deducted" and "failed payment".
- Q6: the question says "rupee" and "pay by cash", but the policy says "INR" and "Cash on Delivery"; "order" does not match "orders" because the baseline does not stem, and P01 and P06 likely tied on one word, so the earlier chunk won.
- Q8: the question says "coupons", but the policy says "promo codes"; no query word appears in any policy.

Why semantic retrieval fails:
- Q1 (both chunkers): P01 describes delays of 30 and 60 minutes after the promised ETA and never talks about waiting or "an hour", while the question contains "food", which pulls it towards P04 (Food Quality Complaints). The idea of lateness is only implied.
- Q12 (section chunks): the question is generic and has no topic words, and P12 describes a ticket unresolved for 48 hours that goes to a senior care executive, so "three days" and "who do I talk to" share little wording with it. The best score was only 0.332 (P03).
- Q11 (fixed-size chunks): the Gold rule in P11 is cut across chunk boundaries and mixed with neighbouring policies, so no single chunk holds the whole statement, and the top chunk (P06/P07) matched on order-size wording such as "orders up to 2000 INR".

Note: A fixed-size chunk counts as a hit if it overlaps the correct policy text. This is lenient, because a chunk can be half another policy (for example Q3, where F004 overlaps P02 and P03).







###Task 5: Prompt and mock LLM

Static part saved to prompts/system_prompt.md.
Prompt built for the question: Can I use two coupons together?

    Goal:
    You are a food-delivery care assistant. Answer the customer's question using the care policy handbook only.
    
    Context status: SUFFICIENT
    
    Context:
    [P08] Promo Codes and Discounts: Only one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers.
    [P06] Cash on Delivery Rules: Cash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option.
    [P07] Order Cancellation: An order can be cancelled free of charge within 60 seconds of placing it. After the restaurant accepts the order, a cancellation fee equal to 50 percent of the order value applies. Once the order is picked up it cannot be cancelled.
    
    Constraint:
    Answer only from the Context. Cite the source tag of the policy you used in square brackets at the end of the answer, for example [P05]. If the Context does not contain the answer, say so plainly with the exact sentence: No policy found for this question. Keep the answer under 80 words.
    
    Format:
    Write the answer as plain text in one short paragraph and end it with the source tag in square brackets: <answer text> [P05]. If there is no answer, write exactly: No policy found for this question.
    
    Example:
    Example 1 (answers with a citation)
    Question: Can I use two coupons together?
    Retrieved chunk: [P08] Promo Codes and Discounts: Only one promo code can be applied to an order.
    Answer: Only one promo code can be applied to an order. [P08]
    
    Example 2 (refuses because no policy applies)
    Question: What is the capital of Australia?
    Retrieved chunk: none that answers the question.
    Answer: No policy found for this question.
    
    History:
    (none)
    
    Question:
    Can I use two coupons together?

mock_llm output: Promo Codes and Discounts: Only one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers. [P08]
Second call on the same prompt gives the same text: True
Insufficient context gives exactly: No policy found for this question.
A [MEMORY] chunk placed first gives an answer ending in [MEMORY].

Sample answers (MIN_SCORE is provisional until task 6):
- Do Gold members pay delivery fee on small orders? -> Gold Membership Benefits: Gold members get free delivery on orders above 199 INR and priority handling of care tickets. Membership is granted to customers with 12 or more orders in the last 90 days. [P11] (top score 0.662)
- The app freezes whenever I open the cart -> App Problems: For crashes, freezing or blank screens, customers should update the app to the latest version and clear its cache. If the problem continues, care logs a technical ticket and shares the ticket number. [P10] (top score 0.531)


Build_prompt(query, chunks, history) returns one string with the labelled sections Goal, Context (every chunk prefixed with its source tag, a policy ID such as [P05] or [MEMORY]), Constraint (answer only from the context, cite the policy ID, refuse plainly, under 80 words), Format and Example (one answer with a citation, one refusal). The static part is saved in prompts/system_prompt.md and is written from the same constants, so the file and the code cannot drift apart. mock_llm is plain Python with no network call: it reads the Context status line, answers only from the first context chunk and ends with that chunk's tag, or returns exactly "No policy found for this question." when the context is marked insufficient. answer(query) retrieves the top chunks, compares the best cosine score with MIN_SCORE and then builds the prompt and calls mock_llm.




###Task 6: Hallucination check

MIN_SCORE in src/llm.py: 0.2

| # | query | kind | top-1 score | top chunk | result |
| --- | --- | --- | --- | --- | --- |
| 1 | My food reached after an hour, do I get anything for the wait? | in scope (P01) | 0.446 | P04 | answered P04 |
| 2 | How long until the money is back in my bank account after cancelling? | in scope (P02) | 0.534 | P02 | answered P02 |
| 3 | They forgot to include my raita | in scope (P03) | 0.308 | P03 | answered P03 |
| 4 | The biryani was stone cold and soggy when it arrived | in scope (P04) | 0.276 | P04 | answered P04 |
| 5 | Amount debited from my UPI but the order did not go through | in scope (P05) | 0.519 | P05 | answered P05 |
| 6 | Can I pay by cash for a 3000 rupee order? | in scope (P06) | 0.551 | P06 | answered P06 |
| 7 | I changed my mind right after placing the order, any charge? | in scope (P07) | 0.409 | P07 | answered P07 |
| 8 | Can I use two coupons together? | in scope (P08) | 0.425 | P08 | answered P08 |
| 9 | I got a new SIM and need to update my registered number | in scope (P09) | 0.491 | P09 | answered P09 |
| 10 | The app freezes whenever I open the cart | in scope (P10) | 0.531 | P10 | answered P10 |
| 11 | Do Gold members pay delivery fee on small orders? | in scope (P11) | 0.662 | P11 | answered P11 |
| 12 | Nobody solved my issue for three days, who do I talk to? | in scope (P12) | 0.332 | P03 | answered P03 |
| 13 | What is the capital of Australia? | out of scope | 0.021 | P11 | refused |
| 14 | Recommend a good laptop under 60000 rupees | out of scope | 0.138 | P10 | refused |
| 15 | How do I invest in mutual funds? | out of scope | 0.046 | P02 | refused |

Lowest in-scope top-1 score: 0.276 (Q4)
Highest out-of-scope top-1 score: 0.138 (Recommend a good laptop under 60000 rupees)
The scores are separated; the midpoint is 0.207
In-scope questions answered with the correct policy ID: 10 of 12
In-scope questions wrongly refused: 0 of 12
Out-of-scope questions correctly refused: 3 of 3


MIN_SCORE = 0.2. Evidence: the lowest in-scope top-1 score is 0.276 (Q4, the biryani question) and the highest out-of-scope top-1 score is 0.138 (the laptop question), so 0.2 lies between the two ranges, with a margin of 0.062 above the out-of-scope scores and 0.076 below the in-scope scores.

Results: 10 of the 12 in-scope questions returned the correct policy ID, 0 of 12 were wrongly refused, and all 3 out-of-scope questions were refused with exactly "No policy found for this question."

The two in-scope questions with a wrong policy are Q1 (answered P04 instead of P01, score 0.446) and Q12 (answered P03 instead of P12, score 0.332). These are retrieval mistakes: another chunk scored higher, and since their scores are above the threshold, no threshold can prevent them.

Limitation: the threshold was chosen from only 15 queries, so a differently worded question could fall close to it.



###Task 7: RAG versus fine-tuning

1. The handbook changes often. For example, the 30-minute and 60-minute delay limits in P01 or the INR 2000 cash limit in P06 can change.
2. With retrieval, a change means editing one line in data/raw/policies.md and rebuilding the chunk store, which takes seconds, and the next answer already uses the new rule.
3. A fine-tuned model keeps the old numbers inside its weights, so every policy change would need new training data, a new training run, a new evaluation and a new release.
4. Retrieval also shows its source: every answer cites a policy ID such as [P05], so a care manager can check it.
5. When nothing matches, the system can refuse with "No policy found for this question." A fine-tuned model may confidently state an outdated or invented rule.
6. The handbook has only 12 sections, so searching all of them for each question is cheap and no labelled training data is needed.
7. A trained model is the better tool for the refund-risk prediction (Part B). It must learn a pattern from thousands of past orders (delay, rating, basket size) and output a probability, and there is no sentence in a document to look up, so retrieval cannot score a new order.




