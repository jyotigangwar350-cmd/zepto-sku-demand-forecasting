import pandas as pd

weekly = pd.read_csv("data/weekly_demand.csv")
sku_master = pd.read_csv("data/sku_master.csv")
calendar = pd.read_csv("data/calendar.csv")

def baseline(sku_id, week):
    """R2 baseline: mean non-festive weekly_units in previous 12 weeks, or None if fewer than 4."""
    rows = weekly[
        (weekly.sku_id == sku_id)
        & (weekly.week_no >= week - 12)
        & (weekly.week_no <= week - 1)
        & (weekly.is_festive_week == 0)
    ]
    if len(rows) < 4:
        return None
    return rows["weekly_units"].mean()

def festive_multipliers(origin):
    """R4: mean festive ratio (R3) by (category, festival_label) using only weeks up to origin."""
    category_of = dict(zip(sku_master["sku_id"], sku_master["category"]))
    ratios = {}
    festive_rows = weekly[(weekly["is_festive_week"] == 1) & (weekly["week_no"] <= origin)]
    for row in festive_rows.itertuples():
        base = baseline(row.sku_id, row.week_no)
        if base is None:
            continue
        key = (category_of[row.sku_id], row.festival_label)
        ratios.setdefault(key, []).append(row.weekly_units / base)
    return {key: sum(values) / len(values) for key, values in ratios.items()}

def make_forecast(origin):
    """R5 forecast for origin+1 to origin+4 for qualifying SKUs, using only sales weeks up to origin."""
    multipliers = festive_multipliers(origin)
    category_of = dict(zip(sku_master["sku_id"], sku_master["category"]))
    price_of = weekly.groupby("sku_id")["price_inr"].first().to_dict()
    calendar_by_week = calendar.drop_duplicates("week_no").set_index("week_no")
    rows = []
    for sku_id in weekly["sku_id"].unique():
        base = baseline(sku_id, origin + 1)
        if base is None:
            continue
        cat = category_of[sku_id]
        price = price_of[sku_id]
        for h in range(1, 5):
            week = origin + h
            cal_row = calendar_by_week.loc[week]
            raw_label = cal_row["festival_label"]
            if pd.isna(raw_label) or raw_label == "":
                label = None
                multiplier = 1.0
            else:
                label = raw_label
                multiplier = multipliers.get((cat, label), 1.0)
            forecast_units = base * multiplier
            rows.append({
                "sku_id": sku_id,
                "week_no": week,
                "week_start": cal_row["week_start"],
                "festival_label": label,
                "baseline_units": base,
                "multiplier": multiplier,
                "forecast_units": forecast_units,
                "price_inr": price,
                "value_inr": forecast_units * price,
            })
    return pd.DataFrame(rows, columns=["sku_id", "week_no", "week_start", "festival_label", "baseline_units", "multiplier", "forecast_units", "price_inr", "value_inr"])

if __name__ == "__main__":
    forecast_df = make_forecast(144)
    forecast_df.to_csv("outputs/forecast_next4w.csv", index=False)
    print("Saved outputs/forecast_next4w.csv:", forecast_df.shape)
    summary = forecast_df.groupby(["week_no", "week_start", "festival_label"], dropna=False)[["forecast_units", "value_inr"]].sum().round(2)
    print(summary.to_string())
    print("Total forecast units:", round(forecast_df["forecast_units"].sum(), 2))
    print("Total forecast value INR:", round(forecast_df["value_inr"].sum(), 2))

    cold_mult = festive_multipliers(144)
    cal_weeks = calendar.drop_duplicates("week_no")
    cold_rows = []
    for sku_id in ["SKU031", "SKU032", "SKU033"]:
        sku_rows = weekly[(weekly["sku_id"] == sku_id) & (weekly["is_festive_week"] == 0)]
        n_weeks = len(sku_rows)
        baseline_units = sku_rows["weekly_units"].mean()
        category = sku_master[sku_master["sku_id"] == sku_id]["category"].iloc[0]
        price_inr = sku_rows["price_inr"].iloc[0]
        for week_no in [145, 146, 147, 148]:
            cal_row = cal_weeks[cal_weeks["week_no"] == week_no].iloc[0]
            label_raw = cal_row["festival_label"]
            if pd.isna(label_raw) or label_raw == "":
                label = None
                multiplier = 1.0
            else:
                label = label_raw
                multiplier = cold_mult[(category, label)]
            forecast_units = baseline_units * multiplier
            cold_rows.append({
                "sku_id": sku_id,
                "week_no": week_no,
                "festival_label": label,
                "n_weeks": n_weeks,
                "baseline_units": baseline_units,
                "multiplier": multiplier,
                "forecast_units": forecast_units,
                "price_inr": price_inr,
                "value_inr": forecast_units * price_inr,
            })
    cold_df = pd.DataFrame(cold_rows, columns=["sku_id", "week_no", "festival_label", "n_weeks", "baseline_units", "multiplier", "forecast_units", "price_inr", "value_inr"])
    cold_df.to_csv("outputs/forecast_cold_start.csv", index=False)
    print("Saved outputs/forecast_cold_start.csv:", cold_df.shape)
    print("Cold total units:", round(cold_df["forecast_units"].sum(), 2))
    print("Cold total value INR:", round(cold_df["value_inr"].sum(), 2))
