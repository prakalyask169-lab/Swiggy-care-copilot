from src.data import read_orders, clean_orders

raw = read_orders("data/raw/orders.csv")
clean = clean_orders(raw)
clean.to_csv("data/processed/orders_clean.csv", index=False)

print("Rows:", len(clean))
print("Missing values:", int(clean.isna().sum().sum()))
print("Duplicate order_id:", int(clean["order_id"].duplicated().sum()))
print("High value orders:", int(clean["is_high_value_order"].sum()))
dedup=raw.drop_duplicates()
print("Rating median used:", dedup["restaurant_rating"].median())
print("Age median used:", dedup["customer_age"].median())