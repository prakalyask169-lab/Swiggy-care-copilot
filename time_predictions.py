import time
import pandas as pd
from src.predict import load_model, predict_batch, predict_one

INPUT = "data/processed/orders_clean.csv"
orders = pd.read_csv(INPUT)
records = orders.head(100).to_dict("records")

load_model("v2")
predict_one(records[0])  # warm-up call: loads the cached tables, not timed

start = time.perf_counter()
for rec in records:
    predict_one(rec)
single_total = time.perf_counter() - start
single_avg_ms = single_total / 100 * 1000

start = time.perf_counter()
out = predict_batch(INPUT, "data/processed/risk_scores.csv")
batch_total = time.perf_counter() - start
batch_per_ms = batch_total / len(out) * 1000

BAR = chr(124)

def row(cells):
    return BAR + BAR.join(" " + str(c) + " " for c in cells) + BAR


lines = ["average time of 100 predict_one calls: " + str(round(single_avg_ms, 2)) + " ms",
         "total time of one predict_batch call over " + str(len(out))
         + " orders (includes reading and writing the CSV): "
         + str(round(batch_total, 3)) + " s", "",
         row(["mode", "orders scored", "total time", "per-order time"]),
         row(["---"] * 4),
         row(["predict_one (real time)", 100, str(round(single_total, 3)) + " s",
              str(round(single_avg_ms, 3)) + " ms"]),
         row(["predict_batch (whole file)", len(out), str(round(batch_total, 3)) + " s",
              str(round(batch_per_ms, 4)) + " ms"]), "",
         "predict_batch is about " + str(round(single_avg_ms / batch_per_ms))
         + " times cheaper per order than predict_one."]
print("\n".join(lines))
with open("docs/_f3_draft.md", "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

