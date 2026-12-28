
# D2. Draft audit

The draft was run on the raw tables (`raw_daily_sales`, `sku_master`, `calendar`). Each defect below has a proof number or query result and its fix.

## Defect 1 - Wrong Diwali week

Proof query:
    SELECT DISTINCT week_no, week_start, festival_label, is_festive_week
    FROM calendar
    WHERE week_no BETWEEN 83 AND 96
    ORDER BY week_no;

Result: week 95 is Diwali run-up starting 2024-10-21, while week 96 is Diwali starting 2024-10-28.

Fix: Use week_no = 96 for Diwali 2024 instead of week_no = 95.

## Defect 2 - Festive weeks included in base

Proof: The calendar result in Defect 1 shows weeks 86 (Raksha Bandhan), 88 (Ganesh Chaturthi), 92 (Navratri) and 93 (Navratri) have is_festive_week = 1. All 4 weeks lie inside the draft base window 83 to 94. The draft base query has no is_festive_week filter, so these 4 festive weeks are included in the base average.

Fix: Add AND is_festive_week = 0 in the base. In the corrected window 84 to 95, the eligible non-festive weeks are 84, 85, 87, 89, 90, 91 and 94 (7 weeks).

## Defect 3 - Base window shifted

Proof: Week 96 starts on 2024-10-28, so the 12 calendar weeks before it are 84 to 95. The draft uses 83 to 94, which are the 12 weeks before week 95.

Fix: Use week_no BETWEEN 84 AND 95, together with the festive filter from Defect 2.

## Defect 4 - Raw sku_id rows do not join to sku_master

Proof query:
    SELECT COUNT(*) AS raw_rows,
           SUM(CASE WHEN s.sku_id IS NOT NULL THEN 1 ELSE 0 END) AS matched_rows,
           SUM(CASE WHEN s.sku_id IS NULL THEN 1 ELSE 0 END) AS unmatched_rows
    FROM raw_daily_sales d
    LEFT JOIN sku_master s ON d.sku_id = s.sku_id;

Result: raw_rows = 30374, matched_rows = 28225, unmatched_rows = 2149. The draft INNER JOIN drops all 2149 unmatched rows. Distinct raw sku_id values are 96 against 33 in sku_master, because of lowercase values and trailing spaces.

Fix: Use cleaned weekly_demand, where A1 stripped spaces and uppercased sku_id (33 distinct values), so the join to sku_master matches.

## Defect 5 - Exact duplicates remain in raw sums

Proof:
    import pandas as pd
    raw = pd.read_csv("data/raw_daily_sales.csv")
    print(raw.duplicated().sum())

Result: 50 exact duplicate rows. The draft SUM counts each duplicated SKU-day twice.

Fix: Use weekly_demand, which was built from cleaned daily data after dropping exact duplicates in A1.

## Defect 6 - Entry errors above 1000 remain in raw sums

Proof: On the same raw table loaded in Defect 5, `(raw["units_sold"] > 1000).sum()` gives 12. After A1 cleaning, the count above 1000 is 0. The draft SUM treats these 12 values as real sales.

Fix: Use weekly_demand, built from cleaned daily data where values above 1000 were set blank in A1 before the weekly average was taken.

## Defect 7 - Daily SUM instead of weekly_units (R1)

Proof: The draft uses `SUM(d.units_sold)` grouped by category and week. On the same raw table, `raw["units_sold"].isna().sum()` gives 242 blank days. A blank day adds nothing to a SUM, so the draft weekly total is only the sum of recorded days. R1 defines weekly_units as 7 x the average of non-blank daily values for that SKU in that week.

Fix: Use `SUM(weekly_units)` by category and week from weekly_demand, where each SKU-week weekly_units was already built with the R1 formula in A2.

## Corrected query (on cleaned weekly_demand)

    WITH wk AS (
        SELECT s.category, w.week_no, w.is_festive_week, SUM(w.weekly_units) AS units
        FROM weekly_demand w
        INNER JOIN sku_master s ON s.sku_id = w.sku_id
        GROUP BY s.category, w.week_no, w.is_festive_week
    ),
    base AS (
        SELECT category, AVG(units) AS base_units
        FROM wk
        WHERE week_no BETWEEN 84 AND 95 AND is_festive_week = 0
        GROUP BY category
    )
    SELECT c.category, ROUND(c.units, 2) AS diwali_week_units, ROUND(b.base_units, 2) AS base_units,
           ROUND(c.units / b.base_units, 2) AS uplift
    FROM wk c
    INNER JOIN base b ON b.category = c.category
    WHERE c.week_no = 96
    ORDER BY c.category;

## Before-and-after uplift by category

| Category | Draft uplift | Corrected uplift |
|---|---|---|
| Beverages | 1.12 | 1.17 |
| Diyas & Decor | 1.49 | 3.22 |
| Dry Fruits | 1.64 | 2.27 |
| Snacks | 1.36 | 1.85 |
| Staples | 1.02 | 1.27 |
| Sweets | 1.48 | 2.46 |

Why the corrected values differ:
Corrected uplifts are higher mainly because week 96 is the actual Diwali week whereas the draft used the lower run-up week 95, and the corrected base excludes festive weeks that raised the draft denominator. Using cleaned weekly_demand also removes the unmatched raw sku_id rows, exact duplicates and entry errors above 1000 from the draft raw daily sums.
