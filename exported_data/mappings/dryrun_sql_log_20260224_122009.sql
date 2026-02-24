-- Dry-run SQL log generated at 20260224_122009
ALTER TABLE requisiciones_detalle ADD COLUMN precio_unitario REAL;
UPDATE requisiciones_detalle SET precio_unitario = (SELECT p.costo_unitario FROM productos p WHERE p.id = requisiciones_detalle.producto_id) WHERE precio_unitario IS NULL;
