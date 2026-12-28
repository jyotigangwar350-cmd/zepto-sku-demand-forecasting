WITH totals AS (
    SELECT sku_id, SUM(value_inr) AS total_value_inr
    FROM forecast_next4w
    GROUP BY sku_id
),
with_category AS (
    SELECT
        t.sku_id,
        s.category,
        t.total_value_inr,
        SUM(t.total_value_inr) OVER (PARTITION BY s.category) AS category_value_inr,
        ROW_NUMBER() OVER (PARTITION BY s.category ORDER BY t.total_value_inr DESC) AS category_rank
    FROM totals t
    INNER JOIN sku_master s ON s.sku_id = t.sku_id
)
SELECT
    category,
    category_rank,
    sku_id,
    ROUND(total_value_inr, 2) AS total_value_inr,
    ROUND(100.0 * total_value_inr / category_value_inr, 2) AS share_pct
FROM with_category
WHERE category_rank <= 3
ORDER BY category, category_rank;
