import pandas as pd
from src.features import build_features

clean = pd.read_csv("data/processed/orders_clean.csv")
feat = build_features(clean)
feat.to_csv("data/processed/orders_features.csv", index=False)

print("Shape:", feat.shape)
print("distance_band missing:", int(feat["distance_band"].isna().sum()))
print(feat["distance_band"].value_counts().sort_index())
print(feat[["membership_level", "membership_level_code"]].drop_duplicates().sort_values("membership_level_code"))
print(feat.columns.tolist())