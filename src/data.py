import pandas as pd
def read_orders(path):
    """Read the orders CSV into a DataFrame"""
    return pd.read_csv(path)
def read_tickets(path):
    """Read the tickets CSV into a DataFrame"""
    return pd.read_csv(path)
def audit_orders(df):
    """Return basic facts about the data"""
    return {
        "shape": df.shape,
        "dtypes": df.dtypes,
        "missing": df.isna().sum(),
        "duplicate_rows": int(df.duplicated().sum()),
        "describe": df.describe(),
    }


def clean_orders(df):
    """Return the cleaned orders table (4000 rows, no missing values)"""
    df = df.drop_duplicates(keep="first").copy()

    df["order_date"] = pd.to_datetime(df["order_date"], format="%d-%m-%Y")

    for col in ["restaurant_rating", "customer_age"]:
        df[col] = df[col].fillna(df[col].median())

    s = df["order_value_inr"]
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    IQR = q3 - q1
    low, high = q1 - 1.5 * IQR, q3 + 1.5 * IQR
    outside = (s < low).astype(int) + (s > high).astype(int)
    df["is_high_value_order"] = outside > 0

    return df.reset_index(drop=True)  