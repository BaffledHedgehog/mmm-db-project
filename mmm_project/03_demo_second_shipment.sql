SET search_path TO mmm_local, public;
BEGIN;
-- A warehouse employee ships three more units of line 1 in order 7001.
-- The header and all serial units are posted atomically; insufficient stock rolls back.
SELECT ship_order_item(1002,7001,1,DATE '2026-12-02',3) AS units_shipped;
COMMIT;
