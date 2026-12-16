import pandas as pd

DISTANCE_EDGES = [0, 2, 4, 7, 10, 14]
DISTANCE_LABELS = ["0-2 km", "2-4 km", "4-7 km", "7-10 km", "10-14 km"]
MEMBERSHIP_ORDER = {"Basic": 0, "Silver": 1, "Gold": 2}
NOMINAL_COLUMNS = ["city_tier", "cuisine_category", "payment_mode", "weather"]


def build_features(df):
    """Return the cleaned orders with extra feature columns added"""
    df = df.copy()

    # Date-time features
    dates = pd.to_datetime(df["order_date"])
    df["order_month"] = dates.dt.month
    df["order_dayofweek"] = dates.dt.dayofweek
    df["is_weekend"] = df["order_dayofweek"] >= 5

    # Derived features
    df["delay_min"] = df["actual_delivery_min"] - df["promised_eta_min"]
    df["delay_ratio"] = df["delay_min"] / df["promised_eta_min"]
    df["value_per_item"] = df["order_value_inr"] / df["items_count"]

    # Binned feature with manual edges
    df["distance_band"] = pd.cut(
        df["delivery_distance_km"],
        bins=DISTANCE_EDGES,
        labels=DISTANCE_LABELS,
        include_lowest=True,
    )

    # Ordinal encoding: Basic < Silver < Gold
    df["membership_level_code"] = df["membership_level"].map(MEMBERSHIP_ORDER)

    # One-hot encoding for the nominal columns
    df = pd.get_dummies(df, columns=NOMINAL_COLUMNS, dtype=int)

    return df