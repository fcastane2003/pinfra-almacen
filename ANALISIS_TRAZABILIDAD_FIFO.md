# ANÁLISIS DE TRAZABILIDAD PEPS/FIFO
## Sistema de Seguimiento de Productos - Entrada y Salida

---

## 📊 ESTADO ACTUAL DE LA BD

### Datos Reales Cargados:
- **77 Requisiciones** → 439 detalles de requisiciones
- **9 Órdenes de Compra** → 88 detalles 
- **9 Facturas** → 88 detalles
- **104 Productos** en inventario
- **15 Usuarios** del sistema
- **537 Movimientos de Inventario** registrados

### Tablas Clave Identificadas:

#### 1️⃣ **ENTRADA DE PRODUCTOS**
```
ordenes_compra (9 registros)
  ↓
ordenes_compra_detalle (88 registros)
  - producto_id
  - cantidad
  - precio_unitario
  - fecha_creacion
  ↓
facturas (9 registros)
  ↓
facturas_detalle (88 registros)
  - orden_id
  - producto_id
  - cantidad_recibida
  - fecha factura
```

#### 2️⃣ **SALIDA DE PRODUCTOS**
```
requisiciones (77 registros)
  - solicitante_id (usuario)
  - fecha_solicitud
  - estado (Aprobada, Entregada, etc.)
  ↓
requisiciones_detalle (439 registros)
  - producto_id
  - cantidad_solicitada
  - cantidad_entregada
  - requisicion_id
  ↓
entregas (existe tabla)
  - fecha de entrega
  - usuario que entregó
```

#### 3️⃣ **MOVIMIENTOS DE INVENTARIO**
```
movimientos_inventario (537 registros)
  - producto_id
  - tipo_movimiento (Entrada, Salida, Ajuste)
  - cantidad
  - lote_id (si aplica)
  - fecha_movimiento
  - usuario_id
```

#### 4️⃣ **LOTES (Actualmente vacío - 0 registros)**
```
lotes (0 registros)
  - producto_id
  - numero_lote
  - fecha_vencimiento
  - cantidad_inicial
  - cantidad_disponible
  - estado
```

---

## 🎯 RECOMENDACIÓN DE SOLUCIÓN

### **OPCIÓN A: MÓDULO DE INVENTARIO + REPORTE DE TRAZABILIDAD** (RECOMENDADO)

#### ✅ VENTAJAS:
1. **Información accesible desde el producto** - Los usuarios ven todo en contexto
2. **Análisis PEPS/FIFO integrado** - Automático en consultas
3. **2 niveles de detalle**:
   - **Panel principal**: Resumen de entradas/salidas
   - **Reporte avanzado**: Consulta granular con filtros

---

## 📋 ESTRUCTURA PROPUESTA

### **Nivel 1: DETALLE EN MÓDULO DE INVENTARIO**

**Ubicación:** Módulo Inventario → Productos → Seleccionar Producto → Pestaña "Trazabilidad"

**Mostrar:**

#### A) Historial de ENTRADAS (Ordenado por FIFO - Fecha más antigua primero)
```
┌─ ENTRADAS ────────────────────────────────────────────────────┐
│                                                               │
│ Orden    Factura    Cantidad   Fecha In    Proveedor         │
│ ────────────────────────────────────────────────────────────  │
│ ORD-001  FAC-001    100 U      2025-01-15  Proveedor A      │
│ ORD-002  FAC-002     50 U      2025-02-10  Proveedor B      │
│ ORD-003  FAC-003    200 U      2025-02-28  Proveedor A      │
│                                                               │
│ Total en Existencia: 350 U                                   │
└───────────────────────────────────────────────────────────────┘
```

#### B) Historial de SALIDAS (Ordenado por Usuario y Requisición)
```
┌─ SALIDAS (REQUISICIONES) ─────────────────────────────────────┐
│                                                               │
│ Requisicion  Usuario          Cantidad   Fecha Out   Lote   │
│ ────────────────────────────────────────────────────────────  │
│ REQ-001      Juan Lopez        50 U      2025-02-01  ORD-001│
│ REQ-002      Maria Garcia      25 U      2025-02-05  ORD-001│
│ REQ-005      Carlos Rodriguez  50 U      2025-02-12  ORD-002│
│ REQ-008      Juan Lopez        75 U      2025-02-20  ORD-003│
│                                                               │
│ Total Distribuido: 200 U                                    │
│ Stock Actual: 150 U                                         │
└───────────────────────────────────────────────────────────────┘
```

#### C) CÁLCULO PEPS/FIFO (Automático)
```
Aplicación de FIFO:
  100 U de ORD-001 (2025-01-15)
   ├─ 50 U → REQ-001 (Juan Lopez, 2025-02-01)
   ├─ 25 U → REQ-002 (Maria Garcia, 2025-02-05)
   └─ 25 U → Disponible

   50 U de ORD-002 (2025-02-10)
   ├─ 25 U → REQ-005 (Carlos Rodriguez, 2025-02-12)
   └─ 25 U → Disponible

  200 U de ORD-003 (2025-02-28)
   ├─ 75 U → REQ-008 (Juan Lopez, 2025-02-20) [Se utiliza de ORD-001]
   └─ 200 U → Disponible
```

---

### **Nivel 2: REPORTE AVANZADO (Nueva Vista)**

**Ubicación:** Reportes → Trazabilidad de Productos

**Características:**
1. **Filtros**:
   - Por Producto
   - Por Rango de Fechas
   - Por Usuario (Solicitante)
   - Por Proveedor
   - Por Estado de Requisición

2. **Tabla unificada**:
```
┌─ MOVIMIENTOS COMPLETOS ────────────────────────────────────┐
│                                                            │
│ Tipo    Ref       Producto   Cantidad  Fecha      Usuario  │
│ ───────────────────────────────────────────────────────── │
│ ENTR    ORD-001   Detergente  100 U   2025-01-15  AUTO    │
│ SALI    REQ-001   Detergente   50 U   2025-02-01  Juan    │
│ SALI    REQ-002   Detergente   25 U   2025-02-05  Maria   │
│ ENTR    ORD-002   Detergente   50 U   2025-02-10  AUTO    │
│ SALI    REQ-005   Detergente   50 U   2025-02-12  Carlos  │
│ ...                                                        │
│ BALANCE ACTUAL: 150 U                                     │
└────────────────────────────────────────────────────────────┘
```

3. **Exportación**:
   - Excel con formato
   - PDF con gráficos
   - CSV para análisis

---

## 🛠️ IMPLEMENTACIÓN TÉCNICA

### **TABLAS A CREAR/MODIFICAR**

#### 1. Crear Tabla `trazabilidad_lotes` (Mejora)
```sql
CREATE TABLE trazabilidad_lotes (
    id INTEGER PRIMARY KEY,
    producto_id INTEGER NOT NULL,
    orden_compra_id INTEGER,
    numero_lote VARCHAR(50),
    cantidad_inicial DECIMAL(10,2),
    cantidad_disponible DECIMAL(10,2),
    fecha_entrada DATE,
    proveedor_id INTEGER,
    created_at TIMESTAMP,
    FOREIGN KEY (producto_id) REFERENCES productos(id),
    FOREIGN KEY (orden_compra_id) REFERENCES ordenes_compra(id)
);
```

#### 2. Crear Vista `vista_movimientos_fifo`
```sql
CREATE VIEW vista_movimientos_fifo AS
SELECT 
    'ENTRADA' AS tipo_movimiento,
    ocd.id,
    oc.numero AS referencia,
    p.sku,
    p.nombre AS producto,
    ocd.cantidad,
    oc.fecha_creacion AS fecha_movimiento,
    prov.nombre AS proveedor,
    NULL AS usuario,
    oc.id AS orden_id,
    NULL AS requisicion_id,
    ROW_NUMBER() OVER (PARTITION BY ocd.producto_id ORDER BY oc.fecha_creacion) AS secuencia
FROM ordenes_compra_detalle ocd
JOIN ordenes_compra oc ON ocd.orden_id = oc.id
JOIN productos p ON ocd.producto_id = p.id
JOIN proveedores prov ON oc.proveedor_id = prov.id
UNION ALL
SELECT 
    'SALIDA' AS tipo_movimiento,
    rd.id,
    r.numero AS referencia,
    p.sku,
    p.nombre AS producto,
    rd.cantidad_entregada,
    r.fecha_entrega,
    NULL,
    u.nombre AS usuario,
    NULL,
    r.id,
    ROW_NUMBER() OVER (PARTITION BY rd.producto_id ORDER BY r.fecha_entrega) AS secuencia
FROM requisiciones_detalle rd
JOIN requisiciones r ON rd.requisicion_id = r.id
JOIN productos p ON rd.producto_id = p.id
JOIN usuarios u ON r.solicitante_id = u.id
ORDER BY producto, fecha_movimiento;
```

---

## 📱 COMPONENTES A DESARROLLAR

### **Frontend (Vue.js / JavaScript)**

#### 1. Componente: `TrazabilidadProducto.vue`
```
Módulo Inventario → Pestaña "Trazabilidad"
- Gráfico de flujo Entrada/Salida
- Tabla de entradas con FIFO
- Tabla de salidas por usuario
- Indicador de disponibilidad
- Botón "Ver Reporte Completo"
```

#### 2. Componente: `ReporteTrazabilidad.vue`
```
Nueva vista de Reportes
- Filtros avanzados
- Tabla con paginación
- Gráficos de tendencia
- Exportación (Excel/PDF)
- Análisis PEPS/FIFO
```

### **Backend (Flask)**

#### 1. Endpoint: `GET /api/inventario/productos/{id}/trazabilidad`
```python
Retorna:
{
    "entradas": [
        {
            "orden_id": 1,
            "factura_id": 1,
            "cantidad": 100,
            "fecha": "2025-01-15",
            "proveedor": "Proveedor A"
        }
    ],
    "salidas": [
        {
            "requisicion_id": 1,
            "cantidad": 50,
            "fecha": "2025-02-01",
            "usuario": "Juan Lopez",
            "lote_fifo": "ORD-001"
        }
    ],
    "stock_actual": 150,
    "analisis_fifo": { ... }
}
```

#### 2. Endpoint: `GET /api/reportes/trazabilidad`
```
Con filtros:
- ?producto_id=1
- ?fecha_inicio=2025-01-01&fecha_fin=2025-12-31
- ?usuario_id=5
- ?proveedor_id=3
```

---

## 📈 VENTAJAS DE ESTA SOLUCIÓN

✅ **Visibilidad Total**: Desde el producto ves entrada y salida  
✅ **PEPS/FIFO Automático**: El sistema calcula automáticamente  
✅ **Trazabilidad Completa**: Sigue cada unidad de producto  
✅ **Auditoría**: Registro de quién sacó qué y cuándo  
✅ **Datos Históricos**: Análisis de tendencias  
✅ **Flexible**: Filtros para análisis específicos  
✅ **Exportable**: Para reportes gerenciales  

---

## ⏱️ TIEMPO DE IMPLEMENTACIÓN ESTIMADO

| Componente | Tiempo |
|-----------|--------|
| BD: Vistas y Tablas | 2-3 horas |
| Backend: Endpoints | 3-4 horas |
| Frontend: Componente Trazabilidad | 4-5 horas |
| Frontend: Reporte Avanzado | 3-4 horas |
| Testing | 2-3 horas |
| **TOTAL** | **14-19 horas** |

---

## ✅ PRÓXIMOS PASOS

1. **Confirmar estructura**: ¿Te parece esta arquitectura?
2. **Iniciar con Nivel 1**: Pestaña de trazabilidad en producto
3. **Luego Nivel 2**: Reporte avanzado

¿Procedo con la implementación?
