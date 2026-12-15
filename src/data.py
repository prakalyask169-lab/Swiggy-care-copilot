import pandas as pd
def read_orders(path):
    """Read the orders CSV into a DataFrame."""
    return pd.read_csv(path)
def read_tickets(path):
    """Read the tickets CSV into a DataFrame."""
    return pd.read_csv(path)
def audit_orders(df):
    """Return basic facts about the data."""
    return {
        "shape": df.shape,
        "dtypes": df.dtypes,
        "missing": df.isna().sum(),
        "duplicate_rows": int(df.duplicated().sum()),
        "describe": df.describe(),
    }  