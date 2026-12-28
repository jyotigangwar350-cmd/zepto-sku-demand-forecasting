Category lead needs to place cluster orders weekly so that Diwali demand in weeks 145 to 148 is covered without ordering above the band.

## Headline

Forecast for weeks 145 to 148 is 87707.21 units and INR 34970757.71 for 30 SKUs. The band is 70224.75 to 108558.24 units and INR 28000121.43 to INR 43284510.97. Week 147 (Diwali) is the peak week at 29851.68 units and INR 12222898.68, compared with week 146 at 23751.01 units and INR 9592991.16.

## Context

Forecast origin is week 144, and forecast weeks are 145 to 148 (2025-10-06 to 2025-11-02). Cold-start SKUs SKU031, SKU032 and SKU033 are excluded from cluster totals because each has only 2 non-festive weeks, below the R2 minimum of 4 weeks. Separately, the three cold-start SKUs total INR 4043766.49 in forecast_cold_start.csv and are not added to the cluster figures above.

## Insight

Top five SKUs by 4-week value among the 30 SKUs are SKU029 at INR 3449488.70, SKU026 at INR 2982038.13, SKU030 at INR 2794611.52, SKU006 at INR 1938768.19 and SKU007 at INR 1894290.98. Backtest MAPE for festive weeks is 10.39% for the model compared with 28.17% for no-uplift, while non-festive MAPE is 7.69% for both forecasts because the multiplier is 1.0 there. Week 148 forecast is 16500.80 units, below the week 145 forecast of 17603.73 units, and the cause of lower Post-Diwali demand is unknown from these sales tables alone.

## Recommendation

Category lead should approve orders weekly, with first approval by 2025-10-05. For week 147, order up to upper_units for each SKU. For weeks 145, 146 and 148, order at forecast_units for each SKU. Do not exceed upper_units for any SKU in forecast_next4w.csv.
