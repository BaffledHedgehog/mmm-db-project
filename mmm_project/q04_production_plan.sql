WITH daily AS (
    SELECT model_code,plan_date,SUM(planned_qty) AS daily_qty
    FROM mmm_local.production_plan
    WHERE plan_date BETWEEN DATE '2026-12-01' AND DATE '2026-12-03'
    GROUP BY model_code,plan_date
), ranked AS (
    SELECT *,MAX(daily_qty) OVER(PARTITION BY model_code) AS max_daily_qty
    FROM daily
)
SELECT model_code,SUM(daily_qty) AS total_plan,MAX(max_daily_qty) AS max_daily_plan,
       string_agg(to_char(plan_date,'YYYY-MM-DD'),', ' ORDER BY plan_date)
           FILTER(WHERE daily_qty=max_daily_qty) AS peak_dates
FROM ranked
GROUP BY model_code
ORDER BY model_code;
