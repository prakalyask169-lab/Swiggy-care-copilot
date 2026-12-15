from src.data import read_orders, audit_orders
result = audit_orders(read_orders("data/raw/orders.csv"))
print("Shape:", result["shape"])
print("Duplicate rows:", result["duplicate_rows"])
print("Misiing values:",result["missing"])