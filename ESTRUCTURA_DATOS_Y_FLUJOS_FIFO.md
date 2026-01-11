# 🗂️ ESTRUCTURA DE DATOS Y FLUJOS VISUALES

## 📊 BASE DE DATOS - MODELO ENTIDAD-RELACIÓN

```
┌─────────────────────┐
│    PRODUCTOS        │
├─────────────────────┤
│ id (PK)             │
│ sku                 │
│ nombre              │
│ categoría           │
│ precio              │
└──────────┬──────────┘
           │
    ┌──────┴──────┐
    │             │
    ▼             ▼
┌──────────────────┐  ┌──────────────────────────────┐
│ORDENES_COMPRA_   │  │TRAZABILIDAD_LOTES_FIFO (NEW)│
│DETALLE           │  ├──────────────────────────────┤
├──────────────────┤  │ id (PK)                      │
│ id (PK)          │  │ producto_id (FK)             │
│ orden_id (FK) ───┼──│ orden_compra_id (FK) ────────┼──┐
│ producto_id (FK)-┼──│ numero_lote                  │  │
│ cantidad         │  │ cantidad_inicial             │  │
│ precio_unitario  │  │ cantidad_disponible          │  │
└──────────────────┘  │ cantidad_distribuida         │  │
                      │ fecha_entrada                │  │
                      │ proveedor_id (FK)           │  │
                      │ estado (Disponible/Agotado)  │  │
                      │ creado_en                    │  │
                      │ actualizado_en               │  │
                      └──────────────┬───────────────┘  │
                                     │                  │
                              ┌──────┴──────┐           │
                              │             │           │
                              ▼             ▼           │
                    ┌──────────────────┐                │
                    │REQUISICIONES_    │                │
                    │DETALLE           │   ┌────────────┘
                    ├──────────────────┤   │
                    │ id (PK)          │   │
                    │ requisicion_id(FK)   │
                    │ producto_id (FK) ────┘
                    │ cantidad_solicitada  
                    │ cantidad_entregada   
                    └─────────┬──────────┘
                              │
                       ┌──────┴──────┐
                       │             │
                       ▼             ▼
            ┌──────────────────┐  ┌──────────────────────────────┐
            │REQUISICIONES     │  │DISTRIBUCION_SALIDAS_LOTE(NEW)│
            ├──────────────────┤  ├──────────────────────────────┤
            │ id (PK)          │  │ id (PK)                      │
            │ numero           │  │ lote_id (FK) ────────────────┼───┐
            │ solicitante_id(FK)  │ requisicion_detalle_id(FK)   │   │
            │ fecha_solicitud  │  │ cantidad_asignada            │   │
            │ fecha_entrega    │  │ fecha_asignacion             │   │
            │ estado           │  │                              │   │
            └──────────────────┘  └──────────────────────────────┘   │
                                                                       │
                                  ┌────────────────────────────────┐  │
                                  │ FLUJO: ENTRADA ORDEN COMPRA:   │  │
                                  │ 1. Crear Lote en              │  │
                                  │    trazabilidad_lotes_fifo    │  │
                                  │                               │  │
                                  │ FLUJO: SALIDA REQUISICION:    │  │
                                  │ 1. Asignar lote FIFO a        │  │
                                  │    distribucion_salidas_lote  │◄─┘
                                  │ 2. Actualizar cantidad_       │
                                  │    disponible en lote         │
                                  └────────────────────────────────┘
```

---

## 🔄 FLUJOS DE DATOS

### FLUJO 1: ENTRADA (Orden de Compra)

```
PROVEEDOR envía PRODUCTOS
           │
           ▼
ORDEN DE COMPRA creada
           │
           ▼
┌─────────────────────────────────────┐
│ sp_registrar_entrada_oc             │
│ (Procedimiento almacenado)          │
├─────────────────────────────────────┤
│ 1. Leer ordenes_compra_detalle      │
│ 2. Para cada producto:              │
│    └─ INSERT en                     │
│       trazabilidad_lotes_fifo       │
│       (nueva entrada de lote)       │
│ 3. Actualizar movimientos_inventario│
│ 4. Registrar en auditoría           │
└─────────────────────────────────────┘
           │
           ▼
LOTE creado y DISPONIBLE
           │
           ▼
INVENTARIO actualizado
(cantidad_disponible += cantidad)

DATOS EN BD:
┌────────────────────────────────┐
│ trazabilidad_lotes_fifo:       │
│ Lote#1 (OC-001)                │
│ ├─ producto_id: PROD-001       │
│ ├─ cantidad_inicial: 500        │
│ ├─ cantidad_disponible: 500     │
│ ├─ fecha_entrada: 01/01/2025   │
│ └─ estado: 'Disponible'         │
└────────────────────────────────┘
```

### FLUJO 2: SALIDA (Requisición)

```
USUARIO solicita PRODUCTOS
           │
           ▼
REQUISICION creada
           │
           ▼
┌──────────────────────────────────────┐
│ sp_asignar_lotes_peps                │
│ (Procedimiento almacenado)           │
├──────────────────────────────────────┤
│ 1. Recibir: requisicion_detalle_id   │
│    y cantidad_solicitada             │
│ 2. Buscar lotes DISPONIBLES          │
│    (ORDER BY fecha_entrada ASC)      │
│    ← ESTO ES FIFO                    │
│ 3. Para cada lote (en orden FIFO):   │
│    └─ INSERT en distribucion_        │
│       salidas_lote                   │
│       (cantidad = mínimo de:         │
│         cantidad_solicitada,         │
│         cantidad_disponible)         │
│ 4. UPDATE trazabilidad_lotes_fifo:   │
│    └─ cantidad_disponible -= qty     │
│    └─ cantidad_distribuida += qty    │
│ 5. Repetir hasta cantidad=0          │
└──────────────────────────────────────┘
           │
           ▼
LOTES asignados (FIFO)
           │
           ▼
INVENTARIO actualizado
(cantidad_disponible -= cantidad)

DATOS EN BD:
┌──────────────────────────────┐
│ distribucion_salidas_lote:   │
│ │ lote_id: 1                 │
│ ├─ requisicion_detalle_id:10 │
│ ├─ cantidad_asignada: 100    │
│ ├─ fecha_asignacion: 10/01/25│
│ │ lote_id: 2                 │
│ ├─ requisicion_detalle_id:10 │
│ ├─ cantidad_asignada: 50     │
│ └─ fecha_asignacion: 10/01/25│
│                              │
│ (Lote 1 se usó primero = FIFO)
└──────────────────────────────┘
```

---

## 📋 VISTAS SQL (PARA REPORTES Y UI)

### VISTA 1: vw_trazabilidad_entradas

```sql
ENTRADA DE PRODUCTO
│
├─ OC#: 001
├─ Proveedor: ABC Supplies
├─ Factura: FAC-2025-001
├─ Producto: Tornillos M5
├─ Cantidad: 500
├─ Precio: $50 c/u
├─ Total: $25,000
├─ Fecha: 01/01/2025
└─ Estado: Entregada
```

### VISTA 2: vw_trazabilidad_salidas

```sql
SALIDA DE PRODUCTO (linked to LOTE)
│
├─ REQ#: 001
├─ Usuario/Solicitante: Juan
├─ Producto: Tornillos M5
├─ Cantidad: 100
├─ Lote usado: Lote#1 (OC-001)
├─ Fecha salida: 10/01/2025
└─ Estado: Entregada
```

### VISTA 3: vw_movimientos_fifo_completo

```sql
UNION de Entradas + Salidas por Producto
│
Producto: Tornillos M5
├─ 01/01: ENTRADA (OC-001, 500 unid) → Lote#1
├─ 10/01: SALIDA (REQ-001, 100 unid) ← Lote#1
├─ 15/01: ENTRADA (OC-002, 750 unid) → Lote#2
├─ 15/01: SALIDA (REQ-005, 75 unid) ← Lote#1
├─ 18/01: SALIDA (REQ-010, 50 unid) ← Lote#1
├─ 20/02: ENTRADA (OC-003, 75 unid) → Lote#3
└─ 25/02: SALIDA (REQ-015, 200 unid) ← Lote#2 + resto Lote#1
```

---

## 🎯 EJEMPLO COMPLETO: FLUJO DE UN PRODUCTO

### Escenario Real

```
SITUACIÓN INICIAL:
─────────────────
Producto: Tornillos M5
Stock en BD: 0
```

### PASO 1: ENTRADA (01/01/2025)

```
Orden de Compra #001
└─ Proveedor: ABC Supplies
└─ Cantidad: 500 tornillos
└─ Factura: FAC-2025-001

ACCIÓN:
sp_registrar_entrada_oc(1)

BD RESULTANTE:
┌─ trazabilidad_lotes_fifo:
│  ├─ Lote#1
│  │  ├─ producto_id: PROD-001
│  │  ├─ orden_compra_id: 1
│  │  ├─ cantidad_inicial: 500
│  │  ├─ cantidad_disponible: 500
│  │  ├─ fecha_entrada: 01/01/2025
│  │  ├─ proveedor_id: ABC
│  │  └─ estado: 'Disponible'
│  
└─ movimientos_inventario:
   ├─ tipo_movimiento: 'ENTRADA'
   ├─ cantidad: 500
   ├─ fecha: 01/01/2025
   └─ lote_id: 1

STOCK ACTUAL: 500 unidades
```

### PASO 2: ENTRADA (15/01/2025)

```
Orden de Compra #002
└─ Proveedor: ABC Supplies
└─ Cantidad: 750 tornillos
└─ Factura: FAC-2025-002

ACCIÓN:
sp_registrar_entrada_oc(2)

BD RESULTANTE:
┌─ trazabilidad_lotes_fifo:
│  ├─ Lote#1
│  │  ├─ cantidad_disponible: 500
│  │  ├─ fecha_entrada: 01/01/2025 ← MÁS ANTIGUO
│  │  
│  └─ Lote#2
│     ├─ producto_id: PROD-001
│     ├─ orden_compra_id: 2
│     ├─ cantidad_inicial: 750
│     ├─ cantidad_disponible: 750
│     ├─ fecha_entrada: 15/01/2025 ← MÁS NUEVO
│     ├─ proveedor_id: ABC
│     └─ estado: 'Disponible'

STOCK ACTUAL: 1250 unidades
LOTES ORDENADOS (FIFO):
  1. Lote#1: 500 (01/01) ← USAR PRIMERO
  2. Lote#2: 750 (15/01) ← USAR DESPUÉS
```

### PASO 3: SALIDA (10/01/2025)

```
Requisición #001
└─ Solicitante: Juan
└─ Cantidad solicitada: 100 tornillos

ACCIÓN:
sp_asignar_lotes_peps(
  requisicion_detalle_id=1,
  producto_id=1,
  cantidad=100
)

LÓGICA FIFO:
1. Buscar lotes DISPONIBLES
2. Ordenar por fecha_entrada ASC (FIFO)
   → Lote#1 (01/01) está primero
3. Asignar de Lote#1:
   - Cantidad solicitada: 100
   - Cantidad disponible: 500
   - Usar: 100 (la menor)
4. Actualizar Lote#1:
   - cantidad_disponible: 500 - 100 = 400
   - cantidad_distribuida: 0 + 100 = 100

BD RESULTANTE:
┌─ distribucion_salidas_lote:
│  ├─ lote_id: 1 (Lote#1)
│  ├─ requisicion_detalle_id: 1
│  ├─ cantidad_asignada: 100
│  └─ fecha_asignacion: 10/01/2025
│
└─ trazabilidad_lotes_fifo:
   ├─ Lote#1
   │  ├─ cantidad_disponible: 400 (fue 500)
   │  └─ cantidad_distribuida: 100
   │
   └─ Lote#2
      ├─ cantidad_disponible: 750
      └─ cantidad_distribuida: 0

STOCK ACTUAL: 1250 - 100 = 1150 unidades
```

### PASO 4: SALIDA (15/01/2025) - Cantidad que requiere múltiples lotes

```
Requisición #005
└─ Solicitante: María
└─ Cantidad solicitada: 450 tornillos

ACCIÓN:
sp_asignar_lotes_peps(
  requisicion_detalle_id=3,
  producto_id=1,
  cantidad=450
)

LÓGICA FIFO (necesita 450, pero Lote#1 solo tiene 400):
1. De Lote#1 (disponible: 400):
   └─ Asignar: 400
2. Cantidad pendiente: 450 - 400 = 50
3. De Lote#2 (disponible: 750):
   └─ Asignar: 50
4. Cantidad pendiente: 50 - 50 = 0 ✓

BD RESULTANTE:
┌─ distribucion_salidas_lote:
│  ├─ Fila 1: lote_id=1, cantidad=400
│  └─ Fila 2: lote_id=2, cantidad=50
│
└─ trazabilidad_lotes_fifo:
   ├─ Lote#1
   │  ├─ cantidad_disponible: 0 (fue 400)
   │  └─ cantidad_distribuida: 500 (AGOTADO)
   │
   └─ Lote#2
      ├─ cantidad_disponible: 700 (fue 750)
      └─ cantidad_distribuida: 50

STOCK ACTUAL: 1150 - 450 = 700 unidades
```

---

## 📊 CÓMO SE MUESTRA EN UI

### EN INVENTARIO (Detalle Producto)

```
LOTES FIFO DISPONIBLES:
┌────────────────────────────────────┐
│ Lote #1 (de OC-001)                │
│ Fecha entrada: 01/01/2025 (ANTIGUO)│
│ Disponible: 0 unidades ❌ AGOTADO   │
│ Distribuido: 500 unidades          │
│                                    │
│ Lote #2 (de OC-002)                │
│ Fecha entrada: 15/01/2025          │
│ Disponible: 700 unidades ✓ ACTIVO  │
│ Distribuido: 50 unidades           │
└────────────────────────────────────┘

ÚLTIMAS SALIDAS:
├─ 10/01: REQ-001 (100) → Lote #1
├─ 15/01: REQ-005 (400→Lote#1 + 50→Lote#2)
└─ ...

↓ ORDEN FIFO OBSERVADO:
  Lote #1 (antiguo) se agotó ANTES
  que Lote #2 (nuevo) ✓ CORRECTO
```

### EN REPORTES (Trazabilidad Completa)

```
PRODUCTO: Tornillos M5
PERÍODO: 01/01/2025 - 31/01/2025

ENTRADAS:
Fecha   │ OC     │ Proveedor     │ Cantidad │ Total
────────┼────────┼───────────────┼──────────┼─────────
01/01   │ OC-001 │ ABC Supplies  │ 500      │ $25,000
15/01   │ OC-002 │ ABC Supplies  │ 750      │ $36,000
────────┴────────┴───────────────┴──────────┴─────────
TOTAL ENTRADAS: 1250 unidades | $61,000

SALIDAS (FIFO TRACKING):
Fecha  │ REQ    │ Usuario │ Cantidad │ Lote usado
───────┼────────┼─────────┼──────────┼────────────
10/01  │ REQ-001│ Juan    │ 100      │ Lote #1
15/01  │ REQ-005│ María   │ 450      │ Lote #1(400)
       │        │         │          │ Lote #2(50)
───────┴────────┴─────────┴──────────┴────────────
TOTAL SALIDAS: 550 unidades

BALANCE:
Total Entradas:  1250
Total Salidas:    -550
────────────────────
Stock Actual:     700 ✓

FIFO VALIDACIÓN: ✅ CORRECTA
- Lote #1 (antiguo) se consumió primero
- Lote #2 (nuevo) se está consumiendo después
```

---

## 🔍 VALIDACIÓN DE FIFO

```
ALGORITMO DE VALIDACIÓN:
═══════════════════════════

Para cada producto:
  1. Obtener orden de entrada (por fecha_entrada ASC)
  2. Obtener orden de salida (por fecha_salida ASC)
  3. Rastrear qué lote se usó en cada salida
  4. Validar: ¿Se usaron lotes antiguos ANTES que nuevos?
  
RESULTADO: ✅ FIFO CORRECTO o ❌ FIFO INCORRECTO

EJEMPLO:
Entradas (orden correcto):
├─ Lote#1: 01/01/2025
└─ Lote#2: 15/01/2025

Salidas (validación):
├─ REQ#001: 10/01 → Lote#1 ✓ (antiguo primero)
└─ REQ#005: 15/01 → Lote#1, Lote#2 ✓ (agotó antiguo)

RESULTADO: ✅ FIFO CORRECTO
```

---

## 📈 ESTADÍSTICAS EN REPORTES

```
Una vez tenemos distribucion_salidas_lote, podemos calcular:

1. ROTACIÓN DEL INVENTARIO
   Promedio días en almacén = (fecha_salida - fecha_entrada)
   
2. COBERTURA POR PROVEEDOR
   ¿Cuántos días de stock tenemos del Proveedor X?
   
3. PRODUCTOS MÁS SOLICITADOS
   Top 10 por volumen de salidas
   
4. TENDENCIA DE CONSUMO
   ¿Consumo aumentando o disminuyendo?
   
5. COSTO DE ALMACENAMIENTO (OPCIONAL)
   Costo de mantener producto X en almacén Y días
```

---

## ✅ RESUMEN

```
CON ESTA ESTRUCTURA LOGRAS:

✓ Trazabilidad completa entrada → salida
✓ Validación FIFO automática
✓ Reporting detallado
✓ Auditoría completa
✓ Base de datos normalizada
✓ Procedimientos reutilizables
```
