Part E:
Agent Report
---



#### 

#### \###Task 1: Tools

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









