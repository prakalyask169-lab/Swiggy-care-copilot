import pandas as pd
from src.segments import build_customer_table, k_search

orders = pd.read_csv("data/processed/orders_features.csv")
customers = build_customer_table(orders)
print("Customers:", len(customers))
print(k_search(customers).to_string(index=False))