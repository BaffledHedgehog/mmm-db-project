WITH daily AS (
    SELECT model_code, plan_date, SUM(planned_qty) AS daily_qty
    FROM vaxge_0141.production_plan
    WHERE plan_date BETWEEN DATE '2026-12-01' AND DATE '2026-12-03'
    GROUP BY model_code, plan_date
), totals AS (
    SELECT model_code, plan_date, daily_qty,
           SUM(daily_qty) OVER (PARTITION BY model_code) AS total_plan,
           MAX(daily_qty) OVER (PARTITION BY model_code) AS max_daily_plan
    FROM daily
)
SELECT model_code, total_plan, max_daily_plan, plan_date AS peak_date
FROM totals
WHERE daily_qty = max_daily_plan
ORDER BY model_code, peak_date;
