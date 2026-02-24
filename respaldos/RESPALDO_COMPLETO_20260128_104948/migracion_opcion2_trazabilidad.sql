-- Migración: Opción 2 - Trazabilidad Completa en Requisiciones
-- Fecha: 13 de Enero de 2026
-- Descripción: Agregar campos para registrar quién entregó y quién recibió

-- 1. Agregar columnas a movimientos_inventario si no existen
ALTER TABLE movimientos_inventario ADD COLUMN usuario_recepcion_id INTEGER;
ALTER TABLE movimientos_inventario ADD COLUMN fecha_recepcion DATETIME;

-- 2. Agregar relación externa
ALTER TABLE movimientos_inventario 
ADD CONSTRAINT fk_movimientos_usuario_recepcion 
FOREIGN KEY (usuario_recepcion_id) REFERENCES usuarios(id);

-- 3. Cambiar estado "Completada" a "Recibida" en requisiciones
UPDATE requisiciones SET estado = 'Recibida' WHERE estado = 'Completada';

-- 4. Cambiar estado en el historial de requisiciones
UPDATE requisiciones_estados SET estado_nuevo = 'Recibida' WHERE estado_nuevo = 'Completada';

-- 5. Crear índices para mejor rendimiento
CREATE INDEX idx_movimientos_usuario_recepcion ON movimientos_inventario(usuario_recepcion_id);
CREATE INDEX idx_movimientos_fecha_recepcion ON movimientos_inventario(fecha_recepcion);

-- 6. Verificación
SELECT COUNT(*) as 'Requisiciones Recibidas'
FROM requisiciones
WHERE estado = 'Recibida';
SELECT COUNT(*) as 'Requisiciones Completadas'
FROM requisiciones
WHERE estado = 'Completada';
