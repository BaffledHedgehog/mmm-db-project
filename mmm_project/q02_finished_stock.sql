SELECT p.model_code,p.model_name,s.quantity_on_hand
FROM mmm_local.product_model p
JOIN mmm_local.finished_stock s USING(model_code)
WHERE p.catalog_flg
ORDER BY p.model_code;
