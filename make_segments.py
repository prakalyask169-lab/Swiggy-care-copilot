import pandas as pd
from src.segments import build_customer_table, fit_segments, segment_profile

orders = pd.read_csv("data/processed/orders_features.csv")
customers = build_customer_table(orders)

seg = fit_segments(customers, k=3)
seg.to_csv("data/processed/customer_segments.csv", index=False)

orders_model = orders.merge(seg, on="customer_id", how="left")
orders_model.to_csv("data/processed/orders_model.csv", index=False)

cust_seg = customers.merge(seg, on="customer_id")
print(segment_profile(orders_model, cust_seg))