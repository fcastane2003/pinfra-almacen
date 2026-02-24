-- Migration 002: Normalize ORM attribute names (2026-02-24)
-- Nota: la mayoría de los cambios son renombrados en el nivel ORM; las columnas físicas
-- ya existen en la base de datos (p.ej. `codigo_lote`, `cantidad_disponible`, `costo_unitario`).
-- Este script documenta la intención y no aplica ALTERs destructivos.

-- Comprobaciones (no modifican la BD):
PRAGMA table_info(lotes);
PRAGMA table_info(productos);

-- Si alguna columna faltara, añadir manualmente con backup previo. Ejemplo (descomentarlo
-- sólo si se confirma la necesidad y se tiene backup):
-- ALTER TABLE lotes ADD COLUMN cantidad_disponible REAL DEFAULT 0;
-- ALTER TABLE lotes ADD COLUMN codigo_lote TEXT;
-- ALTER TABLE productos ADD COLUMN costo_unitario REAL DEFAULT 0;

-- Recomendación: ejecutar `alembic revision --autogenerate` en entorno controlado
-- para generar migraciones formales si se usa Alembic. Este archivo queda como referencia
-- para el PR que normaliza los modelos.
