from contextlib import asynccontextmanager
from datetime import date
from typing import Literal

import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator

from src.agent import run_agent
from src.memory import Memory
from src.predict import RISK_THRESHOLD, load_model, predict_one
from src.text import classify_ticket

MODEL_VERSION = "v2"
CUISINES = set(pd.read_csv("data/processed/orders_clean.csv")["cuisine_category"])
SESSIONS = {}  # one Memory per session_id


@asynccontextmanager
async def lifespan(app):
    """Load the model and the ticket classifier once, when the server starts"""
    load_model(MODEL_VERSION)
    classify_ticket("warm up")
    yield


app = FastAPI(title="Swiggy Care Copilot", lifespan=lifespan)


class OrderIn(BaseModel):
    """A cleaned order: every column of orders_clean.csv except refund_requested"""
    order_id: str = Field(pattern=r"^ORD\d{6}$")
    customer_id: str = Field(pattern=r"^C\d{4}$")
    order_date: date
    order_hour: int = Field(ge=0, le=23)
    city: str = Field(min_length=1)
    city_tier: Literal["Metro", "Tier-2"]
    cuisine_category: str
    membership_level: Literal["Basic", "Silver", "Gold"]
    payment_mode: Literal["UPI", "Card", "Cash on Delivery", "Wallet"]
    weather: Literal["Clear", "Rain"]
    items_count: int = Field(ge=1, le=50)
    order_value_inr: float = Field(gt=0)
    delivery_distance_km: float = Field(gt=0, le=14)
    promised_eta_min: int = Field(ge=1)
    actual_delivery_min: int = Field(ge=0)
    restaurant_rating: float = Field(ge=0, le=5)
    customer_age: float = Field(ge=0, le=120)
    customer_tenure_days: int = Field(ge=0)
    orders_last_90d: int = Field(ge=0)
    avg_order_value_inr: float = Field(gt=0)
    is_high_value_order: bool

    @field_validator("cuisine_category")
    @classmethod
    def known_cuisine(cls, v):
        if v not in CUISINES:
            raise ValueError("unknown cuisine_category, use one of: "
                             + ", ".join(sorted(CUISINES)))
        return v


class TriageIn(BaseModel):
    text: str

    @field_validator("text")
    @classmethod
    def not_blank(cls, v):
        if not v.strip():
            raise ValueError("text must not be empty")
        return v


class AskIn(BaseModel):
    message: str = Field(max_length=2000)
    session_id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")


@app.get("/health")
def health():
    """Status and the model version in use."""
    return {"status": "ok", "model_version": MODEL_VERSION}


@app.post("/predict-risk")
def predict_risk(order: OrderIn):
    """Refund-risk probability for one cleaned order"""
    record = order.model_dump()
    record["order_date"] = record["order_date"].isoformat()
    try:
        p = predict_one(record, MODEL_VERSION)
    except ValueError as err:
        raise HTTPException(status_code=422, detail=str(err))
    return {"order_id": order.order_id, "model_version": MODEL_VERSION,
            "risk_probability": round(p, 4), "risk_threshold": RISK_THRESHOLD,
            "flag": bool(p >= RISK_THRESHOLD)}


@app.post("/triage")
def triage(ticket: TriageIn):
    """Category and confidence for one ticket text"""
    category, confidence = classify_ticket(ticket.text)
    return {"category": category, "confidence": round(confidence, 4)}


@app.post("/ask")
def ask(req: AskIn):
    """Answer a message with the care agent, keeping one Memory per session"""
    if req.session_id not in SESSIONS:
        SESSIONS[req.session_id] = Memory()
    result = run_agent(req.message, SESSIONS[req.session_id])
    return {"session_id": req.session_id, "answer": result["answer"],
            "tools_called": result["tools_called"], "trace": result["trace"]}


