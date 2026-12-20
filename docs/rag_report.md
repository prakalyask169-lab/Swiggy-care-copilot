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





