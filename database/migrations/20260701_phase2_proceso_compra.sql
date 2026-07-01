-- Fase 2: Base de datos y estados de negocio
-- Nota: Este script representa la migración objetivo.
-- En SQLite productivo se ejecuta vía scripts/migrate_phase2.py (idempotente).

ALTER TABLE ordenes_compra ADD COLUMN requisicion_id INTEGER REFERENCES requisiciones(id);
ALTER TABLE ordenes_compra ADD COLUMN estado_pago VARCHAR(20) DEFAULT 'Pendiente';
ALTER TABLE ordenes_compra ADD COLUMN fecha_pago DATETIME;
ALTER TABLE ordenes_compra ADD COLUMN comprobante_pago_ruta VARCHAR(500);

ALTER TABLE proveedores ADD COLUMN rfc VARCHAR(13);
ALTER TABLE proveedores ADD COLUMN clabe VARCHAR(18);
ALTER TABLE proveedores ADD COLUMN banco VARCHAR(100);

CREATE TABLE IF NOT EXISTS solicitudes_compra (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    requisicion_id INTEGER NOT NULL,
    orden_compra_id INTEGER,
    estado VARCHAR(30) NOT NULL DEFAULT 'BORRADOR',
    observaciones TEXT,
    fecha_envio_compras DATETIME,
    fecha_aprobacion_compras DATETIME,
    creado_por_id INTEGER,
    actualizado_por_id INTEGER,
    creado_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    actualizado_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (requisicion_id) REFERENCES requisiciones(id),
    FOREIGN KEY (orden_compra_id) REFERENCES ordenes_compra(id),
    FOREIGN KEY (creado_por_id) REFERENCES usuarios(id),
    FOREIGN KEY (actualizado_por_id) REFERENCES usuarios(id)
);

CREATE TABLE IF NOT EXISTS pagos_proveedor (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    factura_id INTEGER NOT NULL,
    proveedor_id INTEGER NOT NULL,
    monto_pagado NUMERIC(12,2) NOT NULL,
    fecha_pago DATE NOT NULL,
    metodo_pago VARCHAR(50),
    referencia_pago VARCHAR(100),
    comprobante_ruta VARCHAR(500),
    estado VARCHAR(20) NOT NULL DEFAULT 'Pendiente',
    registrado_por_id INTEGER,
    creado_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    actualizado_en DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (factura_id) REFERENCES facturas(id),
    FOREIGN KEY (proveedor_id) REFERENCES proveedores(id),
    FOREIGN KEY (registrado_por_id) REFERENCES usuarios(id)
);

UPDATE requisiciones SET estado = 'Aprobada' WHERE estado = 'Aprobado';
UPDATE requisiciones SET estado = 'Rechazada' WHERE estado = 'Rechazado';
