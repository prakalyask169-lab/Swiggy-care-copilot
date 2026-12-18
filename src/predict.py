import joblib
import pandas as pd
from src.features import build_features
from src.train import DROP_COLUMNS, TARGET, load_model_data

RISK_THRESHOLD = 0.2

MODEL_FILES = {"v1": "models/model_v1.pkl", "v2": "models/model_v2.pkl"}
SEGMENTS_PATH = "data/processed/customer_segments.csv"

_models = {}
_cache = {}


def load_model(version="v2"):
    """Load model_v1.pkl or model_v2.pkl (kept in memory after the first call)"""
    if version not in MODEL_FILES:
        raise ValueError("version must be 'v1' or 'v2'")
    if version not in _models:
        _models[version] = joblib.load(MODEL_FILES[version])
    return _models[version]


def _feature_columns():
    """The exact columns, in order, that the models were trained on"""
    if "columns" not in _cache:
        X, _ = load_model_data()
        _cache["columns"] = list(X.columns)
    return _cache["columns"]


def _segment_lookup():
    """Map customer_id to its segment, from customer_segments.csv"""
    if "segments" not in _cache:
        seg = pd.read_csv(SEGMENTS_PATH)
        _cache["segments"] = dict(zip(seg["customer_id"], seg["segment"]))
    return _cache["segments"]


def _prepare(df):
    """Turn cleaned orders into the model's input columns"""
    df = df.drop(columns=[TARGET], errors="ignore")
    lookup = _segment_lookup()
    unknown = set(df["customer_id"]) - set(lookup)
    if unknown:
        raise ValueError("unknown customer_id: " + ", ".join(sorted(unknown)))
    feat = build_features(df)
    feat["segment"] = feat["customer_id"].map(lookup)
    feat = feat.drop(columns=DROP_COLUMNS, errors="ignore")
    feat = pd.get_dummies(feat, columns=["segment", "distance_band"], dtype=int)
    return feat.reindex(columns=_feature_columns(), fill_value=0).astype(float)


def predict_one(order_dict, version="v2"):
    """Risk probability for one cleaned order (a dict of its columns)"""
    X = _prepare(pd.DataFrame([order_dict]))
    return float(load_model(version).predict_proba(X)[0, 1])


def predict_batch(input_csv, output_csv, version="v2"):
    """Score a whole cleaned-orders CSV and write probabilities and flags"""
    df = pd.read_csv(input_csv)
    proba = load_model(version).predict_proba(_prepare(df))[:, 1]
    out = pd.DataFrame({"order_id": df["order_id"], "risk_probability": proba, "flag": proba >= RISK_THRESHOLD})
    out.to_csv(output_csv, index=False)
    return out

