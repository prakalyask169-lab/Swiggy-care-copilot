Part E:
Agent Report
---

###Task 1: Tools

|order|promised|actual|delay|INR|policy|expected|matches|
|-|-|-|-|-|-|-|-|
|ORD000266|30|134|104|100|P01|104 and INR 100|True|
|ORD000047|41|99|58|50|P01|58 and INR 50|True|
|ORD000009|37|67|30|50|P01|30 and INR 50|True|
|ORD000001|31|60|29|0|P01|29 and INR 0|True|
|ORD000002|29|37|8|0|P01|8 and INR 0|True|

Bad IDs return an error key and never raise:

* get\_order\_details('ORD00026'): {'error': 'Malformed order ID: ORD00026. An order ID is ORD followed by exactly six digits.'}
* get\_order\_details('ORD999999'): {'error': 'Order ORD999999 was not found.'}
* check\_delay\_compensation('ORD00026'): {'error': 'Malformed order ID: ORD00026. An order ID is ORD followed by exactly six digits.'}
* check\_delay\_compensation('ORD999999'): {'error': 'Order ORD999999 was not found.'}
* predict\_refund\_risk('ORD00026'): {'error': 'Malformed order ID: ORD00026. An order ID is ORD followed by exactly six digits.'}
* predict\_refund\_risk('ORD999999'): {'error': 'Order ORD999999 was not found.'}

predict\_refund\_risk('ORD000266'): {'order\_id': 'ORD000266', 'risk\_probability': 0.7674, 'threshold': 0.2, 'at\_or\_above\_threshold': True}

search\_policy('How long does a card refund take?') top 3:

* P02 (score 0.722)
* P01 (score 0.379)
* P05 (score 0.372)

All four tools have docstrings: True



All four tools are plain Python functions with docstrings that return dictionaries. A malformed ID (not ORD followed by exactly six digits) or an unknown ID returns {"error": ...} instead of raising. check\_delay\_compensation applies policy P01 exactly: a delay of 60 minutes or more gives INR 100, 30 minutes or more gives INR 50, and anything less gives INR 0, so a delay of 30 gives INR 50 and a delay of 29 gives INR 0. predict\_refund\_risk reuses the Part B predict\_one function, which builds the features with the Part A functions and loads model\_v2.pkl. search\_policy calls the Part D retrieval and returns the top 3 chunks.






###Task 2,3 and 6: Agent loop, validation and scenarios

Rule table used in the Reason stage (checked in this order, the first rule that applies wins). The ticket category from classify_ticket is recorded in every Thought; it never overrides an order ID.

| rule | condition | tools called | result |
|---|---|---|---|
| 1 | message empty or only spaces | none | polite refusal |
| 2 | message contains ORD followed by digits that are not exactly six | none | polite refusal |
| 3 | customer introduces themselves ("I am X", "My name is X") with no order ID and no question mark | none | greeting from key facts, tag [MEMORY] |
| 4 | message asks about the conversation (my name, which order, remind me, earlier, what did I ask) | none (memory) | key facts as first context chunk, or the best recalled turn if the message says "earlier" or "what did I ask", tag [MEMORY] |
| 5 | a well-formed order ID is in the message, or the message mentions lateness or compensation and an order is remembered | get_order_details, then check_delay_compensation, plus predict_refund_risk if the message mentions a refund | if get_order_details returns not found, stop after that one call and refuse politely |
| 6 | anything else | search_policy | answer only if the top score is at least MIN_SCORE, else "No policy found for this question." |


Validation behaviour (fresh session each):

Malformed order ID: message 'Where is ORD00026?'
    tools called: []
    answer: Sorry, ORD00026 is not a valid order ID. An order ID is ORD followed by exactly six digits, for example ORD000123. Please check it and try again.
Empty message: message ''
    tools called: []
    answer: Sorry, your message is empty. Please type your question and I will be happy to help.
Whitespace-only message: message '    '
    tools called: []
    answer: Sorry, your message is empty. Please type your question and I will be happy to help.
Well-formed ID that is not found: message 'ORD999999 never reached me'
    tools called: ['get_order_details']
    answer: Sorry, I could not find order ORD999999 in our records. Please check the order ID and try again.

| # | message | tools called | delay | INR | expected | matches |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | ORD000266 was delivered so late, what do I get? | get_order_details, check_delay_compensation | 104 | 100 | delay 104, INR 100 | True |
| 2 | Order ORD000047 arrived late | get_order_details, check_delay_compensation | 58 | 50 | delay 58, INR 50 | True |
| 3 | ORD000009 reached after a long wait | get_order_details, check_delay_compensation | 30 | 50 | delay 30, INR 50 | True |
| 4 | ORD000001 was a bit late | get_order_details, check_delay_compensation | 29 | 0 | delay 29, INR 0 | True |
| 5 | ORD000002 was fine, just checking the status | get_order_details, check_delay_compensation | 8 | 0 | delay 8, INR 0 | True |
| 6 | ORD999999 never reached me | get_order_details | - | - | only get_order_details, then refusal | True |
| 7 | Where is ORD00026? | none | - | - | rejected, no tool called | True |
| 8 | How long does a card refund take? | search_policy | - | - | search_policy used, P02 cited | True |

Scenario 1 answer: Order ORD000266 was delayed by 104 minutes (promised 30, actual 134 minutes). Under policy P01 the compensation is INR 100. [P01]
Scenario 2 answer: Order ORD000047 was delayed by 58 minutes (promised 41, actual 99 minutes). Under policy P01 the compensation is INR 50. [P01]
Scenario 3 answer: Order ORD000009 was delayed by 30 minutes (promised 37, actual 67 minutes). Under policy P01 the compensation is INR 50. [P01]
Scenario 4 answer: Order ORD000001 was delayed by 29 minutes (promised 31, actual 60 minutes). Under policy P01 the compensation is INR 0. [P01]
Scenario 5 answer: Order ORD000002 was delayed by 8 minutes (promised 29, actual 37 minutes). Under policy P01 the compensation is INR 0. [P01]
Scenario 6 answer: Sorry, I could not find order ORD999999 in our records. Please check the order ID and try again.
Scenario 7 answer: Sorry, ORD00026 is not a valid order ID. An order ID is ORD followed by exactly six digits, for example ORD000123. Please check it and try again.
Scenario 8 answer: Refund Timelines: Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02]

Trace of scenario 1 (Thought, Action, Action input, Observation):
    Thought: Category wrong_or_missing_item. Rule 5: the well-formed order ID ORD000266 is in the message, so look the order up first, then check the delay compensation.
    Action: get_order_details
    Action input: {'order_id': 'ORD000266'}
    Observation: {'order_id': 'ORD000266', 'city': 'Bengaluru', 'payment_mode': 'UPI', 'promised_eta_min': 30, 'actual_delivery_min': 134, 'delay_min': 104, 'order_value_inr': 406.0, 'membership_level': 'Gold'}

    Thought: Category wrong_or_missing_item. Rule 5: the well-formed order ID ORD000266 is in the message, so look the order up first, then check the delay compensation.
    Action: check_delay_compensation
    Action input: {'order_id': 'ORD000266'}
    Observation: {'order_id': 'ORD000266', 'delay_min': 104, 'compensation_inr': 100, 'policy_id': 'P01'}

    Thought: Feed the tool results and memory to mock_llm through build_prompt.
    Action: mock_llm
    Action input: {'context_sources': ['P01', 'MEMORY']}
    Observation: Order ORD000266 was delayed by 104 minutes (promised 30, actual 134 minutes). Under policy P01 the compensation is INR 100. [P01]

Note on the trace: in scenario 1 the ticket classifier labelled the message "wrong_or_missing_item" although it is about a late delivery. This does not change the tools or the answer, because the class label only picks the policy-question path, and a well-formed order ID in the message triggers get_order_details and check_delay_compensation whatever the class.




###Task 4: Memory

    Key facts before any turn: {}; a missing fact read with .get() gives 'unknown' instead of an error
    Key facts after three user turns: {'name': 'Aarav', 'city': 'Pune', 'last_order_id': 'ORD000266'}
    Buffer entries: 18
    Entries in the buffer view: 4 (110 approximated tokens, limit 150)
    Older entries left out of the view but kept in the buffer: 14
    Vector memory entries: 9 (one per user turn)
    Key facts after the older turns left the view: {'name': 'Aarav', 'city': 'Pune', 'last_order_id': 'ORD000266'}
    
    recall('What did I ask earlier about changing my number?', k=2):
        turn 3 (similarity 0.555): How do I change my registered mobile number?
        turn 7 (similarity 0.272): Filler question number 4 about my delivery

The Memory class (src/memory.py) has three parts. The conversation buffer is a list of dictionaries with the keys role (user or AI) and text that holds every turn. The key facts dictionary is updated each turn with the customer's name (after "I am" or "My name is"), the city (after "from") and the last order ID mentioned, and every read uses .get() with a default, so a missing fact never raises an error. The vector memory embeds each user turn with the same all-MiniLM-L6-v2 model and stores it with its turn number, and recall(query, k=2) returns the k most similar past turns by cosine similarity. The context-window guard sets MAX_CONTEXT_TOKENS = 150, approximating tokens as whitespace-separated words, and history_for_prompt() returns the most recent buffer entries that fit. Older entries are left out of this view but are never deleted from the buffer, the vector memory or the key facts. run_agent puts the key facts, the buffer view and the recalled turns into the prompt.





###Task 5: Scripted 12-turn session

    Scripted session: 12 turns in one session (MAX_CONTEXT_TOKENS = 150, tokens approximated as words)
    
    Turn 1
      User: Hi, I am Aarav from Pune.
      Answer: Hello Aarav! Thanks for getting in touch from Pune. How can I help you today? [MEMORY]
      Tools called: none
      Buffer view size: 0 approximated tokens
      Older turns dropped from the buffer view: no
      Recalled turns: none
    
    Turn 2
      User: My order ORD000266 was very late.
      Answer: Order ORD000266 was delayed by 104 minutes (promised 30, actual 134 minutes). Under policy P01 the compensation is INR 100. [P01]
      Tools called: get_order_details, check_delay_compensation
      Buffer view size: 22 approximated tokens
      Older turns dropped from the buffer view: no
      Recalled turns: turn 1 (similarity 0.152)
    
    Turn 3
      User: Will I get any compensation for it?
      Answer: Order ORD000266 was delayed by 104 minutes (promised 30, actual 134 minutes). Under policy P01 the compensation is INR 100. [P01]
      Tools called: get_order_details, check_delay_compensation
      Buffer view size: 49 approximated tokens
      Older turns dropped from the buffer view: no
      Recalled turns: turn 2 (similarity 0.113), turn 1 (similarity 0.045)
    
    Turn 4
      User: Also what is the refund timeline for UPI?
      Answer: Refund Timelines: Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02]
      Tools called: search_policy
      Buffer view size: 77 approximated tokens
      Older turns dropped from the buffer view: no
      Recalled turns: turn 2 (similarity 0.271), turn 3 (similarity 0.218)
    
    Turn 5
      User: Can I use two promo codes next time?
      Answer: Promo Codes and Discounts: Only one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers. [P08]
      Tools called: search_policy
      Buffer view size: 132 approximated tokens
      Older turns dropped from the buffer view: no
      Recalled turns: turn 2 (similarity 0.24), turn 3 (similarity 0.153)
    
    Turn 6
      User: How do I change my registered mobile number?
      Answer: Account and Mobile Number Changes: The registered mobile number can be changed from the account settings after verifying a one-time password sent to the existing number. Accounts locked after repeated failed sign-in attempts are unlocked after identity verification. [P09]
      Tools called: search_policy
      Buffer view size: 149 approximated tokens
      Older turns dropped from the buffer view: yes, 2 older entries left out of the view
      Recalled turns: turn 5 (similarity 0.22), turn 2 (similarity 0.135)
    
    Turn 7
      User: Do Gold members get free delivery?
      Answer: Gold Membership Benefits: Gold members get free delivery on orders above 199 INR and priority handling of care tickets. Membership is granted to customers with 12 or more orders in the last 90 days. [P11]
      Tools called: search_policy
      Buffer view size: 141 approximated tokens
      Older turns dropped from the buffer view: yes, 6 older entries left out of the view
      Recalled turns: turn 2 (similarity 0.192), turn 3 (similarity 0.188)
    
    Turn 8
      User: The app freezes on the cart page.
      Answer: App Problems: For crashes, freezing or blank screens, customers should update the app to the latest version and clear its cache. If the problem continues, care logs a technical ticket and shares the ticket number. [P10]
      Tools called: search_policy
      Buffer view size: 127 approximated tokens
      Older turns dropped from the buffer view: yes, 8 older entries left out of the view
      Recalled turns: turn 2 (similarity 0.188), turn 7 (similarity 0.13)
    
    Turn 9
      User: What is the cancellation fee after the restaurant accepts?
      Answer: Order Cancellation: An order can be cancelled free of charge within 60 seconds of placing it. After the restaurant accepts the order, a cancellation fee equal to 50 percent of the order value applies. Once the order is picked up it cannot be cancelled. [P07]
      Tools called: search_policy
      Buffer view size: 131 approximated tokens
      Older turns dropped from the buffer view: yes, 10 older entries left out of the view
      Recalled turns: turn 4 (similarity 0.324), turn 7 (similarity 0.307)
    
    Turn 10
      User: Is Cash on Delivery allowed for a 2500 rupee order?
      Answer: Cash on Delivery Rules: Cash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option. [P06]
      Tools called: search_policy
      Buffer view size: 138 approximated tokens
      Older turns dropped from the buffer view: yes, 12 older entries left out of the view
      Recalled turns: turn 7 (similarity 0.42), turn 9 (similarity 0.23)
    
    Turn 11
      User: Remind me which order I complained about and what is my name?
      Answer: Your name is Aarav. You complained about order ORD000266. [MEMORY]
      Tools called: none
      Buffer view size: 142 approximated tokens
      Older turns dropped from the buffer view: yes, 14 older entries left out of the view
      Recalled turns: turn 2 (similarity 0.492), turn 3 (similarity 0.188)
    
    Turn 12
      User: What did I ask earlier about changing my number?
      Answer: Earlier, in turn 6, you asked: How do I change my registered mobile number? (similarity 0.555) [MEMORY]
      Tools called: none
      Buffer view size: 121 approximated tokens
      Older turns dropped from the buffer view: yes, 16 older entries left out of the view
      Recalled turns: turn 6 (similarity 0.555), turn 11 (similarity 0.306)
    
    Checks:
      Turn 3 (no order ID) answers delay 104, INR 100 for ORD000266: True
      Turn 11 names ORD000266 and Aarav: True
      Turn 11: older turns were dropped from the buffer view: True
      Turn 12 recalled turn 6 first: True
      Turn 12 answer mentions the registered mobile number question: True
      Buffer view never above 150 tokens: True
    
    Memory component that supplied each answer:
      Turn 3: key facts (the last order ID ORD000266 remembered from turn 2)
      Turn 11: key facts (name and last order ID), after older turns were dropped from the buffer view
      Turn 12: vector memory (recall of turn 6)


Context-window guard: history_for_prompt() returns the most recent buffer entries that fit within 150 whitespace-separated words, so the buffer view never exceeds 150 approximated tokens. Older entries are only left out of this view: they stay in the full buffer, in the vector memory and in the key facts, which is why turns 11 and 12 can still be answered.




###Task 7: Single agent or several

1. I built a single agent because the job is small: four quick tools, a short rule table that picks them in a fixed order, and one conversation per customer.
2. One Memory object per session keeps the buffer, the key facts and the vector memory in one place, so every step of every turn sees the same information and nothing has to be copied or summarised between agents.
3. One perceive, reason, act, observe loop gives one short trace that is easy to read, and the eight scenarios and the 12-turn session test the whole behaviour end to end.
4. Splitting would add hand-offs, and each hand-off is a place where an order ID or a remembered fact can be lost or misread.
5. I would split the agent if the tool list grew to dozens with conflicting rules, if some tools needed different permissions (for example an action that moves money and needs human approval), if parts had to run in parallel, or if the prompt grew too long for one context window.
6. If split, a Router agent would validate the message, run classify_ticket and pick a specialist. It would hand over the message, the ticket category, any order ID and the key facts.
7. An Order agent would own get_order_details, check_delay_compensation and predict_refund_risk, and hand back the tool results, the compensation amount and the risk flag.
8. A Policy agent would own search_policy and mock_llm and hand back the answer with its cited policy ID, with a human approving any refund decision before it is sent.





