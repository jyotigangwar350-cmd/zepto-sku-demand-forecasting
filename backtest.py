import pandas as pd

from forecast import make_forecast


def ape(actual, forecast):
    """Absolute percentage error, in percent."""
    return abs(actual - forecast) / actual * 100


weekly = pd.read_csv("data/weekly_demand.csv")
sku_master = pd.read_csv("data/sku_master.csv")

rows = []
for origin in [94, 113, 134]:
    fc = make_forecast(origin)
    for i in range(len(fc)):
        sku_id = fc.iloc[i]["sku_id"]
        week_no = fc.iloc[i]["week_no"]
        actual_rows = weekly[(weekly["sku_id"] == sku_id) & (weekly["week_no"] == week_no)]
        actual_units = actual_rows["weekly_units"].iloc[0]
        category = sku_master[sku_master["sku_id"] == sku_id]["category"].iloc[0]
        forecast_units = fc.iloc[i]["forecast_units"]
        baseline_units = fc.iloc[i]["baseline_units"]
        rows.append({
            "origin": origin,
            "sku_id": sku_id,
            "category": category,
            "week_no": week_no,
            "week_start": fc.iloc[i]["week_start"],
            "festival_label": fc.iloc[i]["festival_label"],
            "is_festive_week": actual_rows["is_festive_week"].iloc[0],
            "baseline_units": baseline_units,
            "multiplier": fc.iloc[i]["multiplier"],
            "forecast_units": forecast_units,
            "no_uplift_units": baseline_units,
            "actual_units": actual_units,
            "ape_model": ape(actual_units, forecast_units),
            "ape_no_uplift": ape(actual_units, baseline_units),
            "price_inr": fc.iloc[i]["price_inr"],
            "value_inr": fc.iloc[i]["value_inr"],
        })

backtest = pd.DataFrame(rows)
backtest.to_csv("outputs/backtest.csv", index=False)
print(backtest.shape)
print(backtest.head().to_string(index=False))

print("Overall MAPE")
print("Model:", round(backtest["ape_model"].mean(), 2))
print("No-uplift:", round(backtest["ape_no_uplift"].mean(), 2))
print("Festive vs Non-festive MAPE")
print(backtest.groupby("is_festive_week")[["ape_model", "ape_no_uplift"]].mean().round(2).to_string())
print("By category MAPE")
print(backtest.groupby("category")[["ape_model", "ape_no_uplift"]].mean().round(2).to_string())

print("C3 band factors")
e = (backtest["actual_units"] - backtest["forecast_units"]) / backtest["forecast_units"]
mu = e.mean()
s = e.std()
lower_factor = 1 + mu - 1.96 * s
upper_factor = 1 + mu + 1.96 * s
print("mu:", round(mu, 4))
print("s:", round(s, 4))
print("Lower factor:", round(lower_factor, 4))
print("Upper factor:", round(upper_factor, 4))
forecast_df = pd.read_csv("outputs/forecast_next4w.csv")
forecast_df["lower_units"] = forecast_df["forecast_units"] * lower_factor
forecast_df["upper_units"] = forecast_df["forecast_units"] * upper_factor
forecast_df.to_csv("outputs/forecast_next4w.csv", index=False)
print("Forecast file update band ke saath:", forecast_df.shape)
