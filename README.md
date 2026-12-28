# Zepto - SKU-Level Demand-Forecasting Model

## A3. Data-quality log

Source: `data/raw_daily_sales.csv` with 30374 rows. `clean_data.py` applies Rules 1 to 5 in order and writes `data/clean_daily_sales.csv` with 30324 rows.

| Rule | Rows affected | Check that proves the fix |
|---|---|---|
| 1. Drop exact duplicate rows | 50 rows removed (30374 to 30324) | Row count after deduplication = 30324 |
| 2. Strip spaces from `sku_id` and make uppercase | 2143 rows changed | Distinct `sku_id` falls from 96 to 33; row count stays 30324; every `sku_id` equals its stripped uppercase form |
| 3. Convert `selling_price` text to whole-number `price_inr` | 30324 rows converted; 24188 rows had non-digit text removed | `price_inr` missing values = 0; maximum distinct `price_inr` values per SKU = 1 |
| 4. Set `units_sold` above 1000 to blank | 12 values set blank | Count of `units_sold > 1000` after cleaning = 0 |
| 5. Leave every other blank `units_sold` blank | 242 blank values left blank | Total blank `units_sold` after cleaning = 254 |


### Blank `units_sold`

- **Do I need this column?** Yes. A2 builds weekly demand from daily `units_sold`: `weekly_units` is 7 x the average of the non-blank daily values for that SKU in that week.
- **What does a blank mean?** A blank means sales for that day were not recorded. For the 12 Rule 4 values, the recorded number was an entry error, so the true value is unknown. A blank does not mean zero units were sold.
- **Would filling it invent information?** Yes. Filling 0 would invent a day with zero sales, and filling any other made-up value would invent sales that were not recorded. Both would change the weekly average without evidence. Leaving the value blank lets the weekly average use the recorded days only.
- Assumption: the recorded days in a week represent the missing day or days in that same week.

## B3. Top 3 SKUs by category by 4-week value

| category | category_rank | sku_id | total_value_inr | share_pct |
|---|---|---|---|---|
| Beverages | 1 | SKU025 | 1009204.55 | 30.52 |
| Beverages | 2 | SKU024 | 860388.49 | 26.02 |
| Beverages | 3 | SKU022 | 760680.55 | 23.00 |
| Diyas & Decor | 1 | SKU012 | 1070670.52 | 37.12 |
| Diyas & Decor | 2 | SKU011 | 878183.04 | 30.45 |
| Diyas & Decor | 3 | SKU015 | 363876.41 | 12.62 |
| Dry Fruits | 1 | SKU006 | 1938768.19 | 24.49 |
| Dry Fruits | 2 | SKU007 | 1894290.98 | 23.93 |
| Dry Fruits | 3 | SKU008 | 1609152.46 | 20.33 |
| Snacks | 1 | SKU016 | 1119986.50 | 36.65 |
| Snacks | 2 | SKU020 | 591581.10 | 19.36 |
| Snacks | 3 | SKU018 | 475724.99 | 15.57 |
| Staples | 1 | SKU029 | 3449488.70 | 28.42 |
| Staples | 2 | SKU026 | 2982038.13 | 24.57 |
| Staples | 3 | SKU030 | 2794611.52 | 23.03 |
| Sweets | 1 | SKU005 | 1582578.88 | 27.90 |
| Sweets | 2 | SKU004 | 1273620.14 | 22.46 |
| Sweets | 3 | SKU002 | 1254076.09 | 22.11 |

## C2. Accuracy tables (MAPE)

| Group | MAPE model (%) | MAPE no-uplift (%) |
|---|---|---|
| Overall | 8.81 | 16.22 |
| Non-festive | 7.69 | 7.69 |
| Festive | 10.39 | 28.17 |
| Beverages | 7.93 | 11.05 |
| Diyas & Decor | 10.07 | 20.11 |
| Dry Fruits | 10.10 | 18.59 |
| Snacks | 8.70 | 16.27 |
| Staples | 8.17 | 9.21 |
| Sweets | 7.92 | 22.10 |

- Overall: Model MAPE is 8.81% against 16.22% for no-uplift, so the uplift model reduces average percentage error by 7.41 percentage points over 360 backtest rows.
- Non-festive weeks: Both forecasts score 7.69% because the multiplier is 1.0 in non-festive weeks, making the model and no-uplift identical there.
- Festive weeks: Model MAPE is 10.39% against 28.17% for no-uplift, so most of the overall gain comes from festive weeks where the baseline alone misses festive demand.
- Beverages: Model MAPE is 7.93% against 11.05% for no-uplift, a gain of 3.12 percentage points for this category.
- Diyas & Decor: Model MAPE falls from 20.11% for no-uplift to 10.07% for the model, a gain of 10.04 percentage points, although 10.07% remains above the overall model MAPE of 8.81%.
- Dry Fruits: Model MAPE is 10.10% against 18.59% for no-uplift, leaving Dry Fruits with the highest model MAPE among the categories in the table.
- Snacks: Model MAPE is 8.70% against 16.27% for no-uplift, a gain of 7.57 percentage points, close to the overall model MAPE of 8.81%.
- Staples: Model MAPE is 8.17% against 9.21% for no-uplift, the smallest gain at 1.04 percentage points among the categories.
- Sweets: Model MAPE falls from 22.10% for no-uplift to 7.92% for the model, the largest gain at 14.18 percentage points among the categories.

## C3. Accuracy band

e = (actual_units - forecast_units) / forecast_units over 360 backtest rows. Band = forecast x (1 + mu - 1.96s) to forecast x (1 + mu + 1.96s).

| Item | Value |
|---|---|
| mu | 0.0192 |
| s (sample standard deviation) | 0.1115 |
| Share within mu +/- 1s | 66.94% (241 of 360) against 68% |
| Share within mu +/- 2s | 96.94% (349 of 360) against 95% |
| Backtest actuals inside band | 96.67% (348 of 360) |
| Band factors | 0.8007 to 1.2377 |

Verdict: The band is usable for ordering because 96.67% of backtest actuals fell inside it, close to the nominal 95% level, although actual demand can still be about 20% below or 24% above the forecast.

## E3. Cold-start extension

Cold-start SKUs from `sql/03_cold_start.sql`: SKU031, SKU032 and SKU033, each with 2 non-festive weeks in weeks 133 to 144.

### E3(c) Reality check on Navratri weeks 143-144

Predicted = own baseline x category Navratri multiplier at origin 144. Multipliers used: Sweets 1.2476, Diyas & Decor 1.1080.

| sku_id | week_no | actual_units | predicted_units | ape |
|---|---|---|---|---|
| SKU031 | 143 | 886.00 | 764.78 | 13.68 |
| SKU031 | 144 | 718.00 | 764.78 | 6.51 |
| SKU032 | 143 | 804.00 | 630.66 | 21.56 |
| SKU032 | 144 | 791.00 | 630.66 | 20.27 |
| SKU033 | 143 | 409.00 | 337.40 | 17.51 |
| SKU033 | 144 | 370.00 | 337.40 | 8.81 |

Note: The origin 144 category multipliers already include weeks 143-144 for the 30 main SKUs, so the category part of this check is partly in-sample. The cold-start SKUs themselves were excluded from the multipliers because their baseline was None for those weeks.

### E3(d) Baseline intervals

Interval = baseline +/- 1.96 x (sample SD / sqrt(n)), where sample SD uses n - 1.

| sku_id | n | baseline_units | sd | lower_units | upper_units |
|---|---|---|---|---|---|
| SKU031 | 2 | 613.00 | 59.40 | 530.68 | 695.32 |
| SKU032 | 2 | 505.50 | 84.15 | 388.88 | 622.12 |
| SKU033 | 2 | 304.50 | 43.13 | 244.72 | 364.28 |

Trust these three forecasts much less than the 30 main SKU forecasts. Each cold-start baseline uses only n = 2 non-festive weeks, while main SKUs qualify with at least 4 non-festive weeks in a baseline window. With n = 2, a t-multiplier (12.71 rather than 1.96) would make each interval about 6.5 times wider, so these intervals are optimistic. Order these SKUs separately.

## E2. Model card

What is forecast: Weekly units and INR value for 30 core SKUs, weeks 145-148 (2025-10-06 to 2025-11-02), origin 144. SKU031-033 excluded; see E3.

Data: Synthetic weekly_demand.csv (4332 rows), weeks 1-144, 2023-01-02 to 2025-10-05. Fixed calendar labels; one fixed price_inr per SKU; money in INR.

Method:
1. A1 clean: drop duplicates, fix sku_id, price to price_inr, units>1000 blank, other blanks stay.
2. A2 weekly_units = 7 x average non-blank daily units per SKU-week.
3. R2 baseline: mean non-festive weekly_units, previous 12 weeks, if at least 4.
4. R4 multiplier: mean R3 ratios by category+festival_label, weeks <= origin only.
5. R5 forecast: baseline(origin+1) x multiplier (1 if no label); value = forecast_units x price_inr.

Accuracy bounds: Backtest origins 94, 113, 134 (360 rows): MAPE model 8.81% vs no-uplift 16.22% overall; festive 10.39% vs 28.17%; non-festive 7.69% both. e: mu 0.0192, s 0.1115; within +/-1s 66.94% vs 68%; +/-2s 96.94% vs 95%; band 0.8007-1.2377 contained 96.67% actuals.

Drift risks:
1. Demand drift: latest 4-week MAPE; refit if > 13.22% (1.5 x 8.81%).
2. Festive drift: latest festival observed category ratio (actual/baseline) vs model multiplier; refit category if relative gap > 20%.
3. Assortment drift: count SKUs with < 4 non-festive weeks in latest 12; refit if > 3 (now 3).

Limitations:
1. Synthetic data; results may not transfer to real Zepto sales.
2. Each festival has only two or three past occurrences at origin 144.
3. No price-change, promotion, stockout or weather data; demand-change cause unknown from tables alone.

## E5. Run order

Run from the repo root, in this order:

1. `python generate_data.py` - creates `data/raw_daily_sales.csv`, `data/sku_master.csv`, `data/calendar.csv`
2. `python clean_data.py` - creates `data/clean_daily_sales.csv`
3. `python run_sql.py sql/01_weekly_demand.sql data/weekly_demand.csv` - creates `data/weekly_demand.csv`
4. `python forecast.py` - creates `outputs/forecast_next4w.csv` and `outputs/forecast_cold_start.csv`
5. `python backtest.py` - creates `outputs/backtest.csv` and adds `lower_units` / `upper_units` to `outputs/forecast_next4w.csv`
6. `python run_sql.py sql/02_rank_forecast.sql` - prints B3 ranking (18 rows)
7. `python run_sql.py sql/03_cold_start.sql` - prints E3 cold-start SKUs (3 rows)

Note: decision memo (E1), model card (E2), Part D files and AI_LOG (E4) are written documents, not generated by the scripts above.
