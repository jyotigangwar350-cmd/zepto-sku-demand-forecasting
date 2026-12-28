SELECT sku_id, COUNT(*) AS n_nonfestive_weeks
FROM weekly_demand
WHERE week_no BETWEEN 133 AND 144 AND is_festive_week = 0
GROUP BY sku_id
HAVING COUNT(*) < 4
ORDER BY sku_id;
