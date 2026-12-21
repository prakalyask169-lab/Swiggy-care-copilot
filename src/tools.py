import re
import pandas as pd
from src.predict import RISK_THRESHOLD, predict_one
from src.rag import load_store, retrieve

ORDERS_PATH = "data/processed/orders_clean.csv"
ORDER_ID = re.compile(r"ORD\d{6}")
_cache = {}


def _orders():
    if "orders" not in _cache:
        _cache["orders"] = pd.read_csv(ORDERS_PATH)
    return _cache["orders"]


def is_valid_order_id(order_id):
    """True when the ID is ORD followed by exactly six digits"""
    return isinstance(order_id, str) and ORDER_ID.fullmatch(order_id) is not None


def _find(order_id):
    """Return (row, None) for a known order, or (None, error dictionary)"""
    if not is_valid_order_id(order_id):
        return None, {"error": "Malformed order ID: " + str(order_id)
                      + ". An order ID is ORD followed by exactly six digits."}
    orders = _orders()
    rows = orders[orders["order_id"] == order_id]
    if rows.empty:
        return None, {"error": "Order " + order_id + " was not found."}
    return rows.iloc[0], None


def get_order_details(order_id):
    """Look an order up in orders_clean.csv. Returns its order ID, city,
    payment mode, promised and actual delivery minutes, delay_min, order
    value and membership level, or {"error": ...} for a bad or unknown ID"""
    row, err = _find(order_id)
    if err:
        return err
    promised = int(row["promised_eta_min"])
    actual = int(row["actual_delivery_min"])
    return {"order_id": order_id, "city": str(row["city"]),
            "payment_mode": str(row["payment_mode"]),
            "promised_eta_min": promised, "actual_delivery_min": actual,
            "delay_min": actual - promised,
            "order_value_inr": round(float(row["order_value_inr"]), 2),
            "membership_level": str(row["membership_level"])}


def check_delay_compensation(order_id):
    """Apply policy P01: a delay of 60 minutes or more gets INR 100, a delay
    of 30 minutes or more gets INR 50, otherwise INR 0. Returns the delay,
    the INR amount and the policy ID, or {"error": ...}"""
    row, err = _find(order_id)
    if err:
        return err
    delay = int(row["actual_delivery_min"]) - int(row["promised_eta_min"])
    amount = 100 if delay >= 60 else (50 if delay >= 30 else 0)
    return {"order_id": order_id, "delay_min": delay,
            "compensation_inr": amount, "policy_id": "P01"}


def predict_refund_risk(order_id):
    """Build the order's features with the Part A functions, score it with
    models/model_v2.pkl, and return the risk probability and whether it is
    at or above RISK_THRESHOLD, or {"error": ...}"""
    row, err = _find(order_id)
    if err:
        return err
    record = row.drop(labels=["refund_requested"]).to_dict()
    p = predict_one(record)
    return {"order_id": order_id, "risk_probability": round(p, 4),
            "threshold": RISK_THRESHOLD, "at_or_above_threshold": bool(p >= RISK_THRESHOLD)}


def search_policy(query):
    """Retrieve the top 3 policy chunks for a question (the Part D retrieval).
    Returns {"query": ..., "results": [...]}, or {"error": ...} if empty"""
    if not isinstance(query, str) or not query.strip():
        return {"error": "The query is empty."}
    if "store" not in _cache:
        _cache["store"] = load_store()
    return {"query": query, "results": retrieve(query, 3, _cache["store"])}




