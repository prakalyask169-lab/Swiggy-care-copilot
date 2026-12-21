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








