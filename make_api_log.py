import json
import time
import urllib.error
import urllib.request

import pandas as pd

BASE = "http://127.0.0.1:8000"
START = "python -m uvicorn app:app --port 8000"
FENCE = chr(96) * 3
orders = pd.read_csv("data/processed/orders_clean.csv")


def order_payload(i):
    """One real cleaned order (without refund_requested) as a JSON-ready dict"""
    rec = orders.iloc[[i]].drop(columns=["refund_requested"])
    return json.loads(rec.to_json(orient="records"))[0]


def call(method, path, payload=None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers={"Content-Type": "application/json"})
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req) as resp:
            status, body = resp.status, resp.read().decode("utf-8")
    except urllib.error.HTTPError as err:
        status, body = err.code, err.read().decode("utf-8")
    except urllib.error.URLError:
        raise SystemExit("Cannot reach the server. Start it first with: " + START)
    ms = round((time.perf_counter() - start) * 1000, 1)
    return status, json.loads(body), ms


first = int(orders.index[orders["order_id"] == "ORD000266"][0])
bad = order_payload(5)
bad["order_value_inr"] = -5
bad["city_tier"] = "Village"
ghost = order_payload(6)
ghost["customer_id"] = "C9999"

PLAN = [
    ("GET", "/health", "service status", None, 200),
    ("POST", "/predict-risk", "valid: order ORD000266", order_payload(first), 200),
    ("POST", "/predict-risk", "valid: a second real order", order_payload(100), 200),
    ("POST", "/predict-risk", "valid: a third real order", order_payload(2000), 200),
    ("POST", "/predict-risk", "INVALID: negative order value and unknown city tier", bad, 422),
    ("POST", "/predict-risk", "INVALID: well-formed customer ID that does not exist", ghost, 422),
    ("POST", "/triage", "valid: late delivery", {"text": "my order has not arrived and it is late"}, 200),
    ("POST", "/triage", "valid: food quality", {"text": "the biryani was cold and soggy"}, 200),
    ("POST", "/triage", "valid: app problem", {"text": "cannot log in, the otp never arrives on my phone"}, 200),
    ("POST", "/triage", "INVALID: blank text", {"text": "   "}, 422),
    ("POST", "/triage", "INVALID: text field missing", {}, 422),
    ("POST", "/ask", "valid: greeting (session demo-1)", {"message": "Hi, I am Aarav from Pune.", "session_id": "demo-1"}, 200),
    ("POST", "/ask", "valid: late order (same session)", {"message": "My order ORD000266 was very late.", "session_id": "demo-1"}, 200),
    ("POST", "/ask", "valid: compensation question with no order ID, answered from the session memory", {"message": "Will I get any compensation for it?", "session_id": "demo-1"}, 200),
    ("POST", "/ask", "valid payload, refused politely by the agent: malformed order ID", {"message": "Where is ORD00026?", "session_id": "demo-2"}, 200),
    ("POST", "/ask", "INVALID: session_id missing", {"message": "hello"}, 422),
    ("POST", "/ask", "INVALID: session_id has a space and a symbol", {"message": "hello", "session_id": "bad id!"}, 422),
]

lines = ["## Part F, task 2: Request log", "",
         "Server start command (run from the repository root with the "
         "virtual environment active):", "", "    " + START, "",
         "The requests below were sent to the running server by "
         "make_api_log.py. Response time is the full round trip measured by "
         "the client, in milliseconds. The first call to each endpoint is "
         "slower because tables and models are loaded the first time they "
         "are used.", ""]
counts, summary, mismatch = {}, [], []
for method, path, label, payload, expected in PLAN:
    status, body, ms = call(method, path, payload)
    counts[path] = counts.get(path, 0) + 1
    if status != expected:
        mismatch.append((method, path, label, status))
    summary.append(method + " " + path + " -> HTTP " + str(status) + ", "
                   + str(ms) + " ms")
    lines += ["### " + method + " " + path + ", call " + str(counts[path])
              + ": " + label, ""]
    if payload is None:
        lines += ["Request: no body", ""]
    else:
        lines += ["Request:", "", FENCE + "json", json.dumps(payload, indent=2),
                  FENCE, ""]
    lines += ["Response (HTTP " + str(status) + "):", "", FENCE + "json",
              json.dumps(body, indent=2), FENCE, "",
              "Response time: " + str(ms) + " ms", ""]

with open("docs/_f2_draft.md", "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print("\n".join(summary))
print("All status codes as expected:", not mismatch)
for m in mismatch:
    print("UNEXPECTED:", m)

