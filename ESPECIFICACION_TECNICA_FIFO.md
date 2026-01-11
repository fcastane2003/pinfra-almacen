# 🔧 ESPECIFICACIÓN TÉCNICA - TRAZABILIDAD PEPS/FIFO
## Detalles de Implementación

---

## 📂 MODELO DE DATOS

### Tablas Existentes a Utilizar:

```
requisiciones
├── id (PK)
├── numero (VARCHAR)
├── solicitante_id (FK → usuarios)
├── supervisor_id
├── fecha_solicitud (DATETIME)
├── fecha_entrega (DATETIME)
├── estado (Aprobada, Entregada, etc.)
└── ...

requisiciones_detalle
├── id (PK)
├── requisicion_id (FK → requisiciones)
├── producto_id (FK → productos)
├── cantidad_solicitada (DECIMAL)
├── cantidad_entregada (DECIMAL)
└── ...

ordenes_compra
├── id (PK)
├── numero (VARCHAR)
├── proveedor_id (FK → proveedores)
├── fecha_creacion (DATE)
├── estado
└── ...

ordenes_compra_detalle
├── id (PK)
├── orden_id (FK → ordenes_compra)
├── producto_id (FK → productos)
├── cantidad (DECIMAL)
├── precio_unitario (DECIMAL)
└── ...

facturas
├── id (PK)
├── numero (VARCHAR)
├── fecha_factura (DATE)
├── orden_id (FK → ordenes_compra)
└── ...

movimientos_inventario
├── id (PK)
├── producto_id (FK → productos)
├── tipo_movimiento (Entrada, Salida, Ajuste)
├── cantidad (DECIMAL)
├── fecha_movimiento (DATETIME)
├── usuario_id (FK → usuarios)
├── lote_id
└── ...
```

---

## 🔌 NUEVAS TABLAS A CREAR

### Tabla: `trazabilidad_lotes_fifo`

```sql
CREATE TABLE trazabilidad_lotes_fifo (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    producto_id INTEGER NOT NULL,
    orden_compra_id INTEGER NOT NULL,
    numero_lote VARCHAR(50),
    cantidad_inicial DECIMAL(10, 2) NOT NULL,
    cantidad_disponible DECIMAL(10, 2) NOT NULL,
    cantidad_distribuida DECIMAL(10, 2) DEFAULT 0,
    fecha_entrada DATE NOT NULL,
    proveedor_id INTEGER,
    estado VARCHAR(20) DEFAULT 'Disponible',
    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    actualizado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (producto_id) REFERENCES productos(id),
    FOREIGN KEY (orden_compra_id) REFERENCES ordenes_compra(id),
    FOREIGN KEY (proveedor_id) REFERENCES proveedores(id),
    
    INDEX idx_producto (producto_id),
    INDEX idx_orden (orden_compra_id),
    INDEX idx_fecha (fecha_entrada)
);
```

### Tabla: `distribucion_salidas_lote`

```sql
CREATE TABLE distribucion_salidas_lote (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lote_id INTEGER NOT NULL,
    requisicion_detalle_id INTEGER NOT NULL,
    cantidad_asignada DECIMAL(10, 2) NOT NULL,
    fecha_asignacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (lote_id) REFERENCES trazabilidad_lotes_fifo(id),
    FOREIGN KEY (requisicion_detalle_id) REFERENCES requisiciones_detalle(id),
    
    INDEX idx_lote (lote_id),
    INDEX idx_requisicion (requisicion_detalle_id)
);
```

---

## 📊 VISTAS SQL

### Vista 1: `vw_trazabilidad_entradas`

```sql
CREATE VIEW vw_trazabilidad_entradas AS
SELECT 
    'ENTRADA' AS tipo_movimiento,
    oc.id AS referencia_id,
    oc.numero AS numero_referencia,
    p.id AS producto_id,
    p.sku,
    p.nombre AS producto_nombre,
    ocd.cantidad,
    ocd.precio_unitario,
    (ocd.cantidad * ocd.precio_unitario) AS valor_total,
    oc.fecha_creacion AS fecha_movimiento,
    prov.id AS proveedor_id,
    prov.nombre AS proveedor_nombre,
    f.numero AS factura_numero,
    NULL AS usuario_id,
    NULL AS usuario_nombre,
    oc.estado,
    1 AS orden_entrada
FROM ordenes_compra_detalle ocd
INNER JOIN ordenes_compra oc ON ocd.orden_id = oc.id
INNER JOIN productos p ON ocd.producto_id = p.id
INNER JOIN proveedores prov ON oc.proveedor_id = prov.id
LEFT JOIN facturas f ON oc.id = f.orden_id;
```

### Vista 2: `vw_trazabilidad_salidas`

```sql
CREATE VIEW vw_trazabilidad_salidas AS
SELECT 
    'SALIDA' AS tipo_movimiento,
    r.id AS referencia_id,
    r.numero AS numero_referencia,
    p.id AS producto_id,
    p.sku,
    p.nombre AS producto_nombre,
    rd.cantidad_entregada AS cantidad,
    NULL AS precio_unitario,
    NULL AS valor_total,
    r.fecha_entrega AS fecha_movimiento,
    NULL AS proveedor_id,
    NULL AS proveedor_nombre,
    NULL AS factura_numero,
    u.id AS usuario_id,
    u.nombre AS usuario_nombre,
    r.estado,
    2 AS orden_entrada
FROM requisiciones_detalle rd
INNER JOIN requisiciones r ON rd.requisicion_id = r.id
INNER JOIN productos p ON rd.producto_id = p.id
INNER JOIN usuarios u ON r.solicitante_id = u.id
WHERE rd.cantidad_entregada > 0;
```

### Vista 3: `vw_movimientos_fifo_completo`

```sql
CREATE VIEW vw_movimientos_fifo_completo AS
SELECT * FROM vw_trazabilidad_entradas
UNION ALL
SELECT * FROM vw_trazabilidad_salidas
ORDER BY producto_id, fecha_movimiento;
```

### Vista 4: `vw_balance_producto`

```sql
CREATE VIEW vw_balance_producto AS
SELECT 
    p.id,
    p.sku,
    p.nombre,
    COALESCE(SUM(CASE WHEN tipo_movimiento = 'ENTRADA' THEN cantidad ELSE 0 END), 0) AS total_entradas,
    COALESCE(SUM(CASE WHEN tipo_movimiento = 'SALIDA' THEN cantidad ELSE 0 END), 0) AS total_salidas,
    COALESCE(SUM(CASE WHEN tipo_movimiento = 'ENTRADA' THEN cantidad ELSE 0 END), 0) - 
    COALESCE(SUM(CASE WHEN tipo_movimiento = 'SALIDA' THEN cantidad ELSE 0 END), 0) AS saldo_actual
FROM productos p
LEFT JOIN vw_movimientos_fifo_completo vmf ON p.id = vmf.producto_id
GROUP BY p.id, p.sku, p.nombre;
```

---

## 🔄 PROCEDIMIENTOS ALMACENADOS

### Procedimiento 1: Asignar Lotes PEPS a Requisición

```sql
DELIMITER //

CREATE PROCEDURE sp_asignar_lotes_peps(
    IN p_requisicion_detalle_id INTEGER,
    IN p_producto_id INTEGER,
    IN p_cantidad_a_asignar DECIMAL(10,2)
)
BEGIN
    DECLARE v_cantidad_pendiente DECIMAL(10,2);
    DECLARE v_lote_id INTEGER;
    DECLARE v_cantidad_disponible DECIMAL(10,2);
    DECLARE v_cantidad_a_usar DECIMAL(10,2);
    
    DECLARE cur_lotes CURSOR FOR
    SELECT id, cantidad_disponible
    FROM trazabilidad_lotes_fifo
    WHERE producto_id = p_producto_id
      AND cantidad_disponible > 0
      AND estado = 'Disponible'
    ORDER BY fecha_entrada ASC;
    
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_lote_id = NULL;
    
    SET v_cantidad_pendiente = p_cantidad_a_asignar;
    
    OPEN cur_lotes;
    
    lote_loop: LOOP
        FETCH cur_lotes INTO v_lote_id, v_cantidad_disponible;
        
        IF v_lote_id IS NULL THEN
            LEAVE lote_loop;
        END IF;
        
        IF v_cantidad_pendiente <= 0 THEN
            LEAVE lote_loop;
        END IF;
        
        SET v_cantidad_a_usar = LEAST(v_cantidad_pendiente, v_cantidad_disponible);
        
        -- Insertar registro de distribución
        INSERT INTO distribucion_salidas_lote (
            lote_id,
            requisicion_detalle_id,
            cantidad_asignada
        ) VALUES (v_lote_id, p_requisicion_detalle_id, v_cantidad_a_usar);
        
        -- Actualizar disponibilidad del lote
        UPDATE trazabilidad_lotes_fifo
        SET cantidad_disponible = cantidad_disponible - v_cantidad_a_usar,
            cantidad_distribuida = cantidad_distribuida + v_cantidad_a_usar,
            actualizado_en = CURRENT_TIMESTAMP
        WHERE id = v_lote_id;
        
        SET v_cantidad_pendiente = v_cantidad_pendiente - v_cantidad_a_usar;
    END LOOP;
    
    CLOSE cur_lotes;
END //

DELIMITER ;
```

### Procedimiento 2: Registrar Entrada de Orden de Compra

```sql
DELIMITER //

CREATE PROCEDURE sp_registrar_entrada_oc(
    IN p_orden_compra_id INTEGER
)
BEGIN
    DECLARE v_done INT DEFAULT FALSE;
    DECLARE v_producto_id INT;
    DECLARE v_cantidad DECIMAL(10,2);
    DECLARE v_precio DECIMAL(10,2);
    DECLARE v_proveedor_id INT;
    DECLARE v_fecha_oc DATE;
    
    DECLARE cur CURSOR FOR
    SELECT ocd.producto_id, ocd.cantidad, ocd.precio_unitario
    FROM ordenes_compra_detalle ocd
    WHERE ocd.orden_id = p_orden_compra_id;
    
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_done = TRUE;
    
    SELECT proveedor_id, fecha_creacion INTO v_proveedor_id, v_fecha_oc
    FROM ordenes_compra WHERE id = p_orden_compra_id;
    
    OPEN cur;
    
    read_loop: LOOP
        FETCH cur INTO v_producto_id, v_cantidad, v_precio;
        IF v_done THEN
            LEAVE read_loop;
        END IF;
        
        -- Crear lote para PEPS
        INSERT INTO trazabilidad_lotes_fifo (
            producto_id,
            orden_compra_id,
            numero_lote,
            cantidad_inicial,
            cantidad_disponible,
            fecha_entrada,
            proveedor_id,
            estado
        ) VALUES (
            v_producto_id,
            p_orden_compra_id,
            CONCAT('OC-', p_orden_compra_id, '-', v_producto_id),
            v_cantidad,
            v_cantidad,
            v_fecha_oc,
            v_proveedor_id,
            'Disponible'
        );
    END LOOP;
    
    CLOSE cur;
END //

DELIMITER ;
```

---

## 🎯 QUERIES ÚTILES

### Query 1: Trazabilidad completa de un producto

```sql
SELECT 
    vmf.tipo_movimiento,
    vmf.numero_referencia,
    vmf.producto_nombre,
    vmf.cantidad,
    vmf.fecha_movimiento,
    CASE 
        WHEN vmf.tipo_movimiento = 'ENTRADA' THEN vmf.proveedor_nombre
        WHEN vmf.tipo_movimiento = 'SALIDA' THEN vmf.usuario_nombre
    END AS tercero,
    vmf.estado,
    CASE 
        WHEN vmf.tipo_movimiento = 'ENTRADA' THEN vmf.valor_total
        ELSE NULL
    END AS costo_total
FROM vw_movimientos_fifo_completo vmf
WHERE vmf.sku = 'PROD-001'
ORDER BY vmf.fecha_movimiento;
```

### Query 2: Asignación PEPS de una requisición

```sql
SELECT 
    r.numero AS requisicion,
    p.nombre AS producto,
    rd.cantidad_entregada,
    dsl.lote_id,
    tlf.numero_lote,
    tlf.fecha_entrada AS fecha_entrada_lote,
    dsl.cantidad_asignada,
    tlf.proveedor_id,
    prov.nombre AS proveedor_origen
FROM distribucion_salidas_lote dsl
INNER JOIN requisiciones_detalle rd ON dsl.requisicion_detalle_id = rd.id
INNER JOIN requisiciones r ON rd.requisicion_id = r.id
INNER JOIN productos p ON rd.producto_id = p.id
INNER JOIN trazabilidad_lotes_fifo tlf ON dsl.lote_id = tlf.id
INNER JOIN proveedores prov ON tlf.proveedor_id = prov.id
WHERE r.id = ?
ORDER BY tlf.fecha_entrada, tlf.id;
```

### Query 3: Disponibilidad actual por lote

```sql
SELECT 
    p.nombre AS producto,
    tlf.numero_lote,
    tlf.fecha_entrada,
    prov.nombre AS proveedor,
    tlf.cantidad_inicial,
    tlf.cantidad_distribuida,
    tlf.cantidad_disponible,
    ROUND((tlf.cantidad_disponible / tlf.cantidad_inicial * 100), 2) AS porcentaje_disponible
FROM trazabilidad_lotes_fifo tlf
INNER JOIN productos p ON tlf.producto_id = p.id
INNER JOIN proveedores prov ON tlf.proveedor_id = prov.id
WHERE tlf.estado = 'Disponible'
ORDER BY p.id, tlf.fecha_entrada;
```

---

## 🔌 ENDPOINTS API

### Endpoint 1: GET /api/inventario/productos/{id}/trazabilidad

**Response:**
```json
{
    "producto": {
        "id": 1,
        "sku": "PROD-001",
        "nombre": "Detergente",
        "stock_actual": 150
    },
    "entradas": [
        {
            "orden_id": 1,
            "numero": "ORD-001",
            "cantidad": 100,
            "fecha": "2025-01-15",
            "proveedor": "Proveedor A",
            "factura": "FAC-001"
        }
    ],
    "salidas": [
        {
            "requisicion_id": 1,
            "numero": "REQ-001",
            "cantidad": 50,
            "fecha": "2025-02-01",
            "usuario": "Juan Lopez",
            "lote_asignado": "ORD-001"
        }
    ],
    "analisis_fifo": {
        "total_entradas": 350,
        "total_salidas": 200,
        "saldo_actual": 150,
        "secuencia_consumo": [...]
    }
}
```

### Endpoint 2: GET /api/reportes/trazabilidad

**Query Parameters:**
```
?producto_id=1
&fecha_inicio=2025-01-01
&fecha_fin=2025-12-31
&usuario_id=5
&proveedor_id=3
&formato=json|excel|pdf
```

---

## 🧪 CASOS DE PRUEBA

### Caso 1: Entrada y Salida Simple
```
1. Crear Orden de Compra: ORD-001 → 100 U Detergente
2. Sistema crea lote automático
3. Crear Requisición: REQ-001 → 50 U Detergente
4. Sistema asigna 50 U del lote ORD-001
5. Verificar: Saldo = 50 U disponibles
```

### Caso 2: PEPS con múltiples lotes
```
1. ORD-001: 100 U (2025-01-15)
2. ORD-002: 50 U (2025-02-10)
3. REQ-001: 80 U (2025-02-05)
   → Asigna: 80 U de ORD-001 (queda 20)
4. REQ-002: 50 U (2025-02-12)
   → Asigna: 20 U de ORD-001 + 30 U de ORD-002
5. Verificar FIFO correcto
```

---

## 📊 MODELOS PYTHON (SQLAlchemy)

```python
class TrazabilidadLoteFifo(BaseModel):
    __tablename__ = 'trazabilidad_lotes_fifo'
    
    producto_id = db.Column(db.Integer, db.ForeignKey('productos.id'), nullable=False)
    orden_compra_id = db.Column(db.Integer, db.ForeignKey('ordenes_compra.id'), nullable=False)
    numero_lote = db.Column(db.String(50))
    cantidad_inicial = db.Column(db.Numeric(10, 2), nullable=False)
    cantidad_disponible = db.Column(db.Numeric(10, 2), nullable=False)
    cantidad_distribuida = db.Column(db.Numeric(10, 2), default=0)
    fecha_entrada = db.Column(db.Date, nullable=False)
    proveedor_id = db.Column(db.Integer, db.ForeignKey('proveedores.id'))
    estado = db.Column(db.String(20), default='Disponible')
    
    # Relaciones
    producto = db.relationship('Producto', backref='lotes_fifo')
    orden_compra = db.relationship('OrdenCompra')
    proveedor = db.relationship('Proveedor')

class DistribucionSalidaLote(BaseModel):
    __tablename__ = 'distribucion_salidas_lote'
    
    lote_id = db.Column(db.Integer, db.ForeignKey('trazabilidad_lotes_fifo.id'), nullable=False)
    requisicion_detalle_id = db.Column(db.Integer, db.ForeignKey('requisiciones_detalle.id'), nullable=False)
    cantidad_asignada = db.Column(db.Numeric(10, 2), nullable=False)
    
    # Relaciones
    lote = db.relationship('TrazabilidadLoteFifo')
    requisicion_detalle = db.relationship('RequisicionDetalle')
```

---

## ✅ CHECKLIST DE IMPLEMENTACIÓN

- [ ] Crear tablas `trazabilidad_lotes_fifo` y `distribucion_salidas_lote`
- [ ] Crear 4 vistas SQL
- [ ] Crear 2 procedimientos almacenados
- [ ] Crear modelos Python con SQLAlchemy
- [ ] Implementar endpoint GET `/api/inventario/productos/{id}/trazabilidad`
- [ ] Implementar endpoint GET `/api/reportes/trazabilidad` con filtros
- [ ] Crear servicio de lógica PEPS/FIFO
- [ ] Crear componente Vue para pestaña Trazabilidad
- [ ] Crear vista Reporte de Trazabilidad
- [ ] Testing de PEPS/FIFO
- [ ] Testing de endpoints
- [ ] Documentación de usuario

---

**Status**: Especificación técnica completa, listo para codificación.
