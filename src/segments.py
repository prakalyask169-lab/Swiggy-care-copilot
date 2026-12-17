import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

SEGMENT_COLUMNS = ["orders_last_90d", "avg_order_value_inr", "customer_tenure_days"]


def build_customer_table(orders):
    """One row per customer with the three segmentation columns"""
    return (orders[["customer_id"] + SEGMENT_COLUMNS].drop_duplicates(subset="customer_id").reset_index(drop=True))


def k_search(customers, k_values=range(2, 7)):
    """Return inertia and silhouette score for each K"""
    scaled = StandardScaler().fit_transform(customers[SEGMENT_COLUMNS])
    rows = []
    for k in k_values:
        km = KMeans(n_clusters=k, random_state=42, n_init=10).fit(scaled)
        rows.append({"K": k, "inertia": round(km.inertia_, 2),"silhouette": round(silhouette_score(scaled, km.labels_), 4)})
    return pd.DataFrame(rows)


import joblib

def fit_segments(customers, k=3, model_path="models/segmenter.pkl"):
    """Fit the final scaler and K-Means, save them, return customer-segment map"""
    scaler = StandardScaler().fit(customers[SEGMENT_COLUMNS])
    scaled = scaler.transform(customers[SEGMENT_COLUMNS])
    km = KMeans(n_clusters=k, random_state=42, n_init=10).fit(scaled)
    joblib.dump({"scaler": scaler, "kmeans": km}, model_path)
    out = customers[["customer_id"]].copy()
    out["segment"] = km.labels_
    return out


def segment_profile(orders_with_segment, customers_with_segment):
    """Per segment: customer count, mean of the three columns, order refund rate"""
    prof = customers_with_segment.groupby("segment").agg(
        customers=("customer_id", "count"),
        orders_last_90d=("orders_last_90d", "mean"),
        avg_order_value_inr=("avg_order_value_inr", "mean"),
        customer_tenure_days=("customer_tenure_days", "mean"),
    )
    rate = orders_with_segment.groupby("segment")["refund_requested"].mean()
    prof["order_refund_rate_pct"] = rate * 100
    return prof.round(2)