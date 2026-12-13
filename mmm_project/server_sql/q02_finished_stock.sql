SELECT m.model_code, m.model_name, COUNT(v.serial_no) AS stock_qty
FROM vaxge_0141.product_model m
LEFT JOIN vaxge_0141.vehicle v
    ON v.model_code = m.model_code AND v.in_stock = true
WHERE m.in_catalog = true
GROUP BY m.model_code, m.model_name
ORDER BY m.model_code;
