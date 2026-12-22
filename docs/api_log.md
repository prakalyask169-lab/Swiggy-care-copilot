API log

###Task 2: Request log

Server start command (run from the repository root with the virtual environment active):

    python -m uvicorn app:app --port 8000

The requests below were sent to the running server by make_api_log.py. Response time is the full round trip measured by the client, in milliseconds. The first call to each endpoint is slower because tables and models are loaded the first time they are used.

### GET /health, call 1: service status

Request: no body

Response (HTTP 200):

```json
{
  "status": "ok",
  "model_version": "v2"
}
```

Response time: 103.4 ms

### POST /predict-risk, call 1: valid: order ORD000266

Request:

```json
{
  "order_id": "ORD000266",
  "customer_id": "C0861",
  "order_date": "2026-05-08",
  "order_hour": 22,
  "city": "Bengaluru",
  "city_tier": "Metro",
  "cuisine_category": "North Indian",
  "membership_level": "Gold",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 2,
  "order_value_inr": 406,
  "delivery_distance_km": 2.5,
  "promised_eta_min": 30,
  "actual_delivery_min": 134,
  "restaurant_rating": 3.7,
  "customer_age": 35.0,
  "customer_tenure_days": 899,
  "orders_last_90d": 15,
  "avg_order_value_inr": 338,
  "is_high_value_order": false
}
```

Response (HTTP 200):

```json
{
  "order_id": "ORD000266",
  "model_version": "v2",
  "risk_probability": 0.7674,
  "risk_threshold": 0.2,
  "flag": true
}
```

Response time: 200.8 ms

### POST /predict-risk, call 2: valid: a second real order

Request:

```json
{
  "order_id": "ORD002229",
  "customer_id": "C0566",
  "order_date": "2026-05-15",
  "order_hour": 17,
  "city": "Pune",
  "city_tier": "Metro",
  "cuisine_category": "Fast Food",
  "membership_level": "Basic",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 3,
  "order_value_inr": 376,
  "delivery_distance_km": 4.7,
  "promised_eta_min": 38,
  "actual_delivery_min": 41,
  "restaurant_rating": 3.8,
  "customer_age": 47.0,
  "customer_tenure_days": 49,
  "orders_last_90d": 3,
  "avg_order_value_inr": 358,
  "is_high_value_order": false
}
```

Response (HTTP 200):

```json
{
  "order_id": "ORD002229",
  "model_version": "v2",
  "risk_probability": 0.0348,
  "risk_threshold": 0.2,
  "flag": false
}
```

Response time: 61.2 ms

### POST /predict-risk, call 3: valid: a third real order

Request:

```json
{
  "order_id": "ORD001415",
  "customer_id": "C0928",
  "order_date": "2026-01-23",
  "order_hour": 12,
  "city": "Mumbai",
  "city_tier": "Metro",
  "cuisine_category": "Desserts",
  "membership_level": "Silver",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 3,
  "order_value_inr": 240,
  "delivery_distance_km": 10.2,
  "promised_eta_min": 56,
  "actual_delivery_min": 55,
  "restaurant_rating": 4.1,
  "customer_age": 51.0,
  "customer_tenure_days": 574,
  "orders_last_90d": 10,
  "avg_order_value_inr": 319,
  "is_high_value_order": false
}
```

Response (HTTP 200):

```json
{
  "order_id": "ORD001415",
  "model_version": "v2",
  "risk_probability": 0.0541,
  "risk_threshold": 0.2,
  "flag": false
}
```

Response time: 65.8 ms

### POST /predict-risk, call 4: INVALID: negative order value and unknown city tier

Request:

```json
{
  "order_id": "ORD003968",
  "customer_id": "C0647",
  "order_date": "2026-04-06",
  "order_hour": 20,
  "city": "Mumbai",
  "city_tier": "Village",
  "cuisine_category": "Fast Food",
  "membership_level": "Gold",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 3,
  "order_value_inr": -5,
  "delivery_distance_km": 4.9,
  "promised_eta_min": 40,
  "actual_delivery_min": 61,
  "restaurant_rating": 4.1,
  "customer_age": 55.0,
  "customer_tenure_days": 673,
  "orders_last_90d": 14,
  "avg_order_value_inr": 223,
  "is_high_value_order": false
}
```

Response (HTTP 422):

```json
{
  "detail": [
    {
      "type": "literal_error",
      "loc": [
        "body",
        "city_tier"
      ],
      "msg": "Input should be 'Metro' or 'Tier-2'",
      "input": "Village",
      "ctx": {
        "expected": "'Metro' or 'Tier-2'"
      }
    },
    {
      "type": "greater_than",
      "loc": [
        "body",
        "order_value_inr"
      ],
      "msg": "Input should be greater than 0",
      "input": -5,
      "ctx": {
        "gt": 0.0
      }
    }
  ]
}
```

Response time: 1.9 ms

### POST /predict-risk, call 5: INVALID: well-formed customer ID that does not exist

Request:

```json
{
  "order_id": "ORD001940",
  "customer_id": "C9999",
  "order_date": "2026-02-27",
  "order_hour": 20,
  "city": "Bengaluru",
  "city_tier": "Metro",
  "cuisine_category": "Biryani",
  "membership_level": "Gold",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 1,
  "order_value_inr": 443,
  "delivery_distance_km": 1.0,
  "promised_eta_min": 22,
  "actual_delivery_min": 33,
  "restaurant_rating": 3.5,
  "customer_age": 23.0,
  "customer_tenure_days": 692,
  "orders_last_90d": 13,
  "avg_order_value_inr": 310,
  "is_high_value_order": false
}
```

Response (HTTP 422):

```json
{
  "detail": "unknown customer_id: C9999"
}
```

Response time: 6.7 ms

### POST /triage, call 1: valid: late delivery

Request:

```json
{
  "text": "my order has not arrived and it is late"
}
```

Response (HTTP 200):

```json
{
  "category": "late_delivery",
  "confidence": 0.9999
}
```

Response time: 238.0 ms

### POST /triage, call 2: valid: food quality

Request:

```json
{
  "text": "the biryani was cold and soggy"
}
```

Response (HTTP 200):

```json
{
  "category": "food_quality",
  "confidence": 1.0
}
```

Response time: 63.9 ms

### POST /triage, call 3: valid: app problem

Request:

```json
{
  "text": "cannot log in, the otp never arrives on my phone"
}
```

Response (HTTP 200):

```json
{
  "category": "app_or_account",
  "confidence": 0.9995
}
```

Response time: 49.3 ms

### POST /triage, call 4: INVALID: blank text

Request:

```json
{
  "text": "   "
}
```

Response (HTTP 422):

```json
{
  "detail": [
    {
      "type": "value_error",
      "loc": [
        "body",
        "text"
      ],
      "msg": "Value error, text must not be empty",
      "input": "   ",
      "ctx": {
        "error": {}
      }
    }
  ]
}
```

Response time: 1.9 ms

### POST /triage, call 5: INVALID: text field missing

Request:

```json
{}
```

Response (HTTP 422):

```json
{
  "detail": [
    {
      "type": "missing",
      "loc": [
        "body",
        "text"
      ],
      "msg": "Field required",
      "input": {}
    }
  ]
}
```

Response time: 1.7 ms

### POST /ask, call 1: valid: greeting (session demo-1)

Request:

```json
{
  "message": "Hi, I am Aarav from Pune.",
  "session_id": "demo-1"
}
```

Response (HTTP 200):

```json
{
  "session_id": "demo-1",
  "answer": "Hello Aarav! Thanks for getting in touch from Pune. How can I help you today? [MEMORY]",
  "tools_called": [],
  "trace": [
    {
      "thought": "Category late_delivery. Rule 3: the customer introduced themselves, so store the facts and greet, no tool.",
      "action": "read_memory",
      "action_input": {
        "kind": "intro"
      },
      "observation": "Key facts: name Aarav, city Pune, last order none"
    },
    {
      "thought": "Feed the tool results and memory to mock_llm through build_prompt.",
      "action": "mock_llm",
      "action_input": {
        "context_sources": [
          "MEMORY",
          "MEMORY"
        ]
      },
      "observation": "Hello Aarav! Thanks for getting in touch from Pune. How can I help you today? [MEMORY]"
    }
  ]
}
```

Response time: 100.0 ms

### POST /ask, call 2: valid: late order (same session)

Request:

```json
{
  "message": "My order ORD000266 was very late.",
  "session_id": "demo-1"
}
```

Response (HTTP 200):

```json
{
  "session_id": "demo-1",
  "answer": "Order ORD000266 was delayed by 104 minutes (promised 30, actual 134 minutes). Under policy P01 the compensation is INR 100. [P01]",
  "tools_called": [
    "get_order_details",
    "check_delay_compensation"
  ],
  "trace": [
    {
      "thought": "Category late_delivery. Rule 5: the well-formed order ID ORD000266 is in the message, so look the order up first, then check the delay compensation.",
      "action": "get_order_details",
      "action_input": {
        "order_id": "ORD000266"
      },
      "observation": {
        "order_id": "ORD000266",
        "city": "Bengaluru",
        "payment_mode": "UPI",
        "promised_eta_min": 30,
        "actual_delivery_min": 134,
        "delay_min": 104,
        "order_value_inr": 406.0,
        "membership_level": "Gold"
      }
    },
    {
      "thought": "Category late_delivery. Rule 5: the well-formed order ID ORD000266 is in the message, so look the order up first, then check the delay compensation.",
      "action": "check_delay_compensation",
      "action_input": {
        "order_id": "ORD000266"
      },
      "observation": {
        "order_id": "ORD000266",
        "delay_min": 104,
        "compensation_inr": 100,
        "policy_id": "P01"
      }
    },
    {
      "thought": "Feed the tool results and memory to mock_llm through build_prompt.",
      "action": "mock_llm",
      "action_input": {
        "context_sources": [
          "P01",
          "MEMORY",
          "MEMORY"
        ]
      },
      "observation": "Order ORD000266 was delayed by 104 minutes (promised 30, actual 134 minutes). Under policy P01 the compensation is INR 100. [P01]"
    }
  ]
}
```

Response time: 270.5 ms

### POST /ask, call 3: valid: compensation question with no order ID, answered from the session memory

Request:

```json
{
  "message": "Will I get any compensation for it?",
  "session_id": "demo-1"
}
```

Response (HTTP 200):

```json
{
  "session_id": "demo-1",
  "answer": "Order ORD000266 was delayed by 104 minutes (promised 30, actual 134 minutes). Under policy P01 the compensation is INR 100. [P01]",
  "tools_called": [
    "get_order_details",
    "check_delay_compensation"
  ],
  "trace": [
    {
      "thought": "Category refund_status. Rule 5: the well-formed order ID ORD000266 is remembered from an earlier turn, so look the order up first, then check the delay compensation.",
      "action": "get_order_details",
      "action_input": {
        "order_id": "ORD000266"
      },
      "observation": {
        "order_id": "ORD000266",
        "city": "Bengaluru",
        "payment_mode": "UPI",
        "promised_eta_min": 30,
        "actual_delivery_min": 134,
        "delay_min": 104,
        "order_value_inr": 406.0,
        "membership_level": "Gold"
      }
    },
    {
      "thought": "Category refund_status. Rule 5: the well-formed order ID ORD000266 is remembered from an earlier turn, so look the order up first, then check the delay compensation.",
      "action": "check_delay_compensation",
      "action_input": {
        "order_id": "ORD000266"
      },
      "observation": {
        "order_id": "ORD000266",
        "delay_min": 104,
        "compensation_inr": 100,
        "policy_id": "P01"
      }
    },
    {
      "thought": "Feed the tool results and memory to mock_llm through build_prompt.",
      "action": "mock_llm",
      "action_input": {
        "context_sources": [
          "P01",
          "MEMORY",
          "MEMORY",
          "MEMORY"
        ]
      },
      "observation": "Order ORD000266 was delayed by 104 minutes (promised 30, actual 134 minutes). Under policy P01 the compensation is INR 100. [P01]"
    }
  ]
}
```

Response time: 316.2 ms

### POST /ask, call 4: valid payload, refused politely by the agent: malformed order ID

Request:

```json
{
  "message": "Where is ORD00026?",
  "session_id": "demo-2"
}
```

Response (HTTP 200):

```json
{
  "session_id": "demo-2",
  "answer": "Sorry, ORD00026 is not a valid order ID. An order ID is ORD followed by exactly six digits, for example ORD000123. Please check it and try again.",
  "tools_called": [],
  "trace": [
    {
      "thought": "Category app_or_account. Rule 2: ORD00026 is not a well-formed order ID, so refuse and call no tool.",
      "action": "refuse",
      "action_input": {
        "message": "Where is ORD00026?"
      },
      "observation": "Sorry, ORD00026 is not a valid order ID. An order ID is ORD followed by exactly six digits, for example ORD000123. Please check it and try again."
    }
  ]
}
```

Response time: 79.2 ms

### POST /ask, call 5: INVALID: session_id missing

Request:

```json
{
  "message": "hello"
}
```

Response (HTTP 422):

```json
{
  "detail": [
    {
      "type": "missing",
      "loc": [
        "body",
        "session_id"
      ],
      "msg": "Field required",
      "input": {
        "message": "hello"
      }
    }
  ]
}
```

Response time: 2.5 ms

### POST /ask, call 6: INVALID: session_id has a space and a symbol

Request:

```json
{
  "message": "hello",
  "session_id": "bad id!"
}
```

Response (HTTP 422):

```json
{
  "detail": [
    {
      "type": "string_pattern_mismatch",
      "loc": [
        "body",
        "session_id"
      ],
      "msg": "String should match pattern '^[A-Za-z0-9_-]{1,64}$'",
      "input": "bad id!",
      "ctx": {
        "pattern": "^[A-Za-z0-9_-]{1,64}$"
      }
    }
  ]
}
```

Response time: 1.6 ms




###Task 3: Batch versus real-time prediction

average time of 100 predict_one calls: 10.92 ms
total time of one predict_batch call over 4000 orders (includes reading and writing the CSV): 0.047 s

| mode | orders scored | total time | per-order time |
| --- | --- | --- | --- |
| predict_one (real time) | 100 | 1.092 s | 10.916 ms |
| predict_batch (whole file) | 4000 | 0.047 s | 0.0117 ms |

predict_batch is about 930 times cheaper per order than predict_one.


Why the gap is so large: predict_batch reads the file once and scores all 4000 orders in one pass, while every predict_one call builds the features and runs the model for a single order. The batch time includes reading and writing the CSV.

Which mode for which use case:
- Batch: the nightly list of orders to check proactively. All 4000 orders are scored in 0.047 s in one file-in, file-out run, and nobody is waiting for a single answer.
- Batch: the weekly review of how many orders the model flags and the monitoring checks for retraining, because the whole file is scored at 0.0117 ms per order.
- Real time: a care manager opening one order during a live chat. One prediction takes about 10.9 ms, far below what a person notices, and no file has to be prepared.
- Real time: the /predict-risk endpoint and the agent's predict_refund_risk tool, because each request needs an immediate answer for one order.
- Both modes return the same probabilities (largest difference 0.0 over 20 orders), so the choice depends only on latency and volume.






