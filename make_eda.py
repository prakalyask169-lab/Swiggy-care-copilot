   
import pandas as pd
from src.data import read_orders

df = read_orders("data/raw/orders.csv")
cols = ["order_value_inr", "delivery_distance_km", "actual_delivery_min", "restaurant_rating"]
out = []


def block(title, frame):
    out.append(title)
    out.append("")
    for line in frame.to_string().split("\n"):
        out.append("    " + line)
    out.append("")


out.append("# EDA findings")
out.append("")
out.append("Computed on the raw orders file (4080 rows, duplicates included).")
out.append("")

# a: five-number summary and skewness
a = {}
for c in cols:
    s = df[c].dropna()
    a[c] = [s.min(), s.quantile(0.25), s.median(),
            s.quantile(0.75), s.max(), s.skew()]
a = pd.DataFrame(a, index=["min", "Q1", "median", "Q3", "max", "skewness"])
block("## (a) Five-number summary and skewness", a.T.round(3))

out.append("Most skewed column among the four columns is order_value_inr with skewness 12.342 because a small number of very large orders, upto INR9000, stretch the right tail far above the median")
out.append("")

# b: outliers by the 1.5 x IQR rule
b = {}
for c in cols:
    s = df[c].dropna()
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    iqr = q3 - q1
    low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    count = int((s < low).sum() + (s > high).sum())
    b[c] = [low, high, count]
b = pd.DataFrame(b, index=["lower fence", "upper fence", "outliers"])
block("## (b) Outliers by the 1.5 x IQR rule", b.T.round(2))

# c: correlation with refund_requested
num = df.select_dtypes("number").drop(columns=["refund_requested"])
corr = num.corrwith(df["refund_requested"])
corr = corr.reindex(corr.abs().sort_values(ascending=False).index)
block("## (c) Correlation with refund_requested (sorted by absolute value)",
      corr.round(4).to_frame("correlation"))

# d: refund rate by group
out.append("## (d) Refund rate (percent) by group")
out.append("")
for g in ["city_tier", "payment_mode", "weather"]:
    rate = (df.groupby(g)["refund_requested"].mean() * 100).round(2)
    block("### By " + g, rate.to_frame("refund rate %"))

with open("docs/eda_findings.md", "w", encoding="utf-8") as f:
    f.write("\n".join(out))
print("Saved docs/eda_findings.md")

