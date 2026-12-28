import pandas as pd
import numpy as np

df = pd.read_csv("data/raw_daily_sales.csv", dtype={"sku_id": str})
print("Start: rows =", len(df), "| distinct sku_id =", df["sku_id"].nunique())

# Rule 1: drop exact duplicate rows
df = df.drop_duplicates()
print("Rule 1 ke baad: rows =", len(df), "| distinct sku_id =", df["sku_id"].nunique())

# Rule 2: strip spaces from sku_id and make uppercase
normalized = df["sku_id"].str.strip().str.upper()
print("Rule 2 - changed rows:", (df["sku_id"] != normalized).sum())
df["sku_id"] = normalized
print("Rule 2 ke baad: rows =", len(df), "| distinct sku_id =", df["sku_id"].nunique())

# Rule 3: turn selling_price text into whole-number price_inr
df["price_inr"] = df["selling_price"].astype(str).str.replace("[^0-9]", "", regex=True).astype(int)
print("Rule 3 ke baad: rows =", len(df), "| distinct sku_id =", df["sku_id"].nunique())

# Rule 4: units_sold above 1000 is an entry error, set it blank
df.loc[df["units_sold"] > 1000, "units_sold"] = np.nan
print("Rule 4 ke baad: rows =", len(df), "| distinct sku_id =", df["sku_id"].nunique())

# Rule 5: every other blank units_sold stays blank, do not fill 0
print("Rule 5 ke baad: rows =", len(df), "| distinct sku_id =", df["sku_id"].nunique(), "| blank units_sold =", df["units_sold"].isna().sum())

# Final clean table: keep only the required columns in order
clean_df = df[["sale_date", "sku_id", "units_sold", "price_inr"]]
clean_df.to_csv("data/clean_daily_sales.csv", index=False)
print("Saved clean_daily_sales.csv:", clean_df.shape)
print(clean_df.head().to_string(index=False))
