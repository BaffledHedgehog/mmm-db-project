-- Optional illustration. Remaining plan from Dec 2 to Dec 3, after the Dec 1 issue.
WITH need AS (
    SELECT b.material_code,SUM(p.planned_qty*b.qty_per_unit) AS required_qty
    FROM mmm_local.production_plan p
    JOIN mmm_local.bill_of_material b USING(model_code)
    WHERE p.plan_date BETWEEN DATE '2026-12-02' AND DATE '2026-12-03'
    GROUP BY b.material_code
)
SELECT s.material_code,s.unit,s.quantity_on_hand,
       COALESCE(n.required_qty,0) AS required_qty,s.reorder_point,
       GREATEST(COALESCE(n.required_qty,0)+s.reorder_point-s.quantity_on_hand,0) AS purchase_qty
FROM mmm_local.material_stock s LEFT JOIN need n USING(material_code)
ORDER BY s.material_code;
