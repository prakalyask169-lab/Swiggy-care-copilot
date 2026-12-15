from src.data import read_orders, audit_orders

df = read_orders("data/raw/orders.csv")
r = audit_orders(df)

print("# Data audit")
print("\n## Raw shape")
print(f"{r['shape'][0]} rows, {r['shape'][1]} columns")
print("\n## Exact duplicate rows")
print(r["duplicate_rows"])

print("\n## Columns, data types and missing values")
print("| Column | Data type | Missing |")
print("|---|---|---|")
for col in df.columns:
    print(f"| {col} | {df[col].dtype} | {r['missing'][col]} |")

print("\n## Numeric summary (df.describe())")
d = r["describe"].round(2)
print("| stat | " + " | ".join(d.columns) + " |")
print("|---|" + "---|" * len(d.columns))
for stat, row in d.iterrows():
    print(f"| {stat} | " + " | ".join(str(v) for v in row) + " |")