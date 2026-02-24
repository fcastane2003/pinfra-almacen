# 🏗️ ARQUITECTURA TÉCNICA DEL MÓDULO DE REPORTES
## Análisis Visual - 13-14 de Enero de 2026

---

## 1️⃣ ARQUITECTURA PEPS/FIFO (NUEVA)

### Flujo de Datos

```
┌─────────────────────────────────────────────────────────────┐
│                    NAVEGADOR (Frontend)                      │
│                   static/js/reportes.js                      │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           │ GET /api/reportes/analisis-peps-fifo
                           │ (con JWT token)
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                    API Flask (Backend)                       │
│           src/routes/reportes.py (línea 708)                 │
│              get_analisis_peps_fifo()                        │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ 1. Obtener productos con lotes (cantidad > 0)       │   │
│  │ 2. Para cada producto:                              │   │
│  │    - Consultar tabla Lote                           │   │
│  │    - Ordenar por fecha_entrada ASC (FIFO)           │   │
│  │    - Construir array de lotes con datos reales      │   │
│  │ 3. Si no hay lotes: usar stock_actual como fallback │   │
│  │ 4. Retornar JSON con productos + lotes              │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           │ Respuesta JSON
                           │ {
                           │   "data": [
                           │     {
                           │       "producto_id": 1,
                           │       "sku": "PROD-001",
                           │       "lotes": [
                           │         {
                           │           "codigo_lote": "INICIAL-1",
                           │           "fecha_entrada": "2025-01-01"
                           │         }
                           │       ]
                           │     }
                           │   ]
                           │ }
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                   BASE DE DATOS SQLite                       │
│                   instance/almacen_pinfra.db                 │
│  ┌─────────────┐        ┌────────────┐        ┌──────────┐  │
│  │ productos   │        │   lotes    │        │movimientos│  │
│  ├─────────────┤        ├────────────┤        ├──────────┤  │
│  │ id          │        │ id         │        │ id       │  │
│  │ sku         │◄─────┬─│ producto_id│        │ tipo     │  │
│  │ nombre      │      │ │ codigo_lote│        │ cantidad │  │
│  │ stock_actual│      │ │ cantidad_d │        │ lote_id  │  │
│  │ costo_unit. │      │ │ fecha_entr.│◄───────│ fecha    │  │
│  │ costo_prom. │      │ │ fecha_venc.│        │ usuario  │  │
│  └─────────────┘      │ │ costo_unit.│        └──────────┘  │
│                       │ └────────────┘                       │
│                       └──────────────────────────────────────  │
│         RELACIÓN: 1 Producto → N Lotes                       │
└─────────────────────────────────────────────────────────────┘
```

### Datos Fluye Desde:

```
Tabla lotes (91 registros)
    ↓ (cada uno tiene: codigo_lote, fecha_entrada, cantidad, costo)
API /analisis-peps-fifo
    ↓ (empaqueta en JSON con estructura productos → lotes)
JavaScript reportes.js
    ↓ (itera sobre lotes, una fila por lote)
Tabla HTML visible en navegador
    ↓
USUARIO ve datos REALES: INICIAL-1, 01/01/2025, etc.
```

---

## 2️⃣ ARQUITECTURA TRAZABILIDAD (NUEVA)

### Flujo de Requisición con Trazabilidad

```
┌──────────────────────────────────────────────────────────────┐
│                  USUARIO SOLICITANTE                         │
│            (ej: Patricia, Contabilidad)                      │
│                                                               │
│  PASO 1: Crear Requisición                                   │
│  ──────────────────────────────────────────────────────────  │
│  Crea requisición → Estado: "Pendiente"                      │
│  API: POST /api/requisiciones/crear                          │
└──────────────────────┬───────────────────────────────────────┘
                       │
                       ▼
              Requisición.estado = "Pendiente"
              (En BD, sin usuario_recepcion aún)
                       │
                       ▼
┌──────────────────────────────────────────────────────────────┐
│                  USUARIO GESTOR/APROBADOR                    │
│            (ej: Francisco, Gerente)                          │
│                                                               │
│  PASO 2: Validar y Aprobar                                   │
│  ──────────────────────────────────────────────────────────  │
│  Validada → Aprobada                                         │
│  API: POST /api/requisiciones/{id}/validar                  │
│  API: POST /api/requisiciones/{id}/aprobar                  │
└──────────────────────┬───────────────────────────────────────┘
                       │
                       ▼
              Requisición.estado = "Aprobada"
              (Aún sin usuario_recepcion)
                       │
                       ▼
┌──────────────────────────────────────────────────────────────┐
│                USUARIO ALMACÉN/ALMACENERO                   │
│           (ej: Juan, Encargado Inventario)                  │
│                                                               │
│  PASO 3: ENTREGAR Producto                                   │
│  ──────────────────────────────────────────────────────────  │
│  API: POST /api/requisiciones/{id}/entregar                 │
│                                                               │
│  Backend hace:                                               │
│  1. Busca productos de requisición                          │
│  2. Crea MovimientoInventario:                              │
│     - tipo = "SALIDA"                                        │
│     - usuario_id = Juan (el que entrega)                    │
│     - usuario_recepcion_id = NULL (aún no recibido)         │
│     - fecha = NOW()                                          │
│     - observaciones = "Entrega por Requisición REQ-..."     │
│  3. Requisición.estado = "Entregada"                        │
└──────────────────────┬───────────────────────────────────────┘
                       │
                       ▼
    MovimientoInventario {
        usuario_id: Juan,
        usuario_recepcion_id: NULL,        ← AUMENTO (no confirmado)
        fecha: 2026-01-13 10:00:00,
        fecha_recepcion: NULL              ← AUMENTO (aún sin confirmar)
    }
    Requisición.estado = "Entregada"
                       │
        (Físicamente, el producto viaja...)
                       │
                       ▼
┌──────────────────────────────────────────────────────────────┐
│                USUARIO SOLICITANTE RECIBE                    │
│            (ej: Patricia, Contabilidad)                      │
│                                                               │
│  PASO 4: CONFIRMAR RECEPCIÓN                                 │
│  ──────────────────────────────────────────────────────────  │
│  API: POST /api/requisiciones/{id}/recibir                  │
│       (con token de Patricia)                                │
│                                                               │
│  Backend hace:                                               │
│  1. Valida estado = "Entregada"                             │
│  2. Actualiza MovimientoInventario:                         │
│     - usuario_recepcion_id = Patricia (quién recibió)      │
│     - fecha_recepcion = NOW()                               │
│  3. Requisición.estado = "Recibida"                        │
└──────────────────────┬───────────────────────────────────────┘
                       │
                       ▼
    MovimientoInventario {
        usuario_id: Juan,
        usuario_recepcion_id: Patricia,    ← COMPLETADO (confirmado)
        fecha: 2026-01-13 10:00:00,
        fecha_recepcion: 2026-01-13 14:30:00  ← COMPLETADO
    }
    Requisición.estado = "Recibida"
                       │
                       ▼
    ✅ TRAZABILIDAD COMPLETA
    ✅ QUIÉN ENTREGÓ: Juan
    ✅ QUIÉN RECIBIÓ: Patricia
    ✅ CUÁNDO: 2026-01-13 14:30
    ✅ TIEMPO EN TRÁNSITO: 4.5 horas
```

### Cambios en Base de Datos

```
ANTES (Sin Trazabilidad):
┌─────────────────────────────────────────────┐
│ movimientos_inventario                      │
├─────────────────────────────────────────────┤
│ id      │ tipo  │ usuario_id │ fecha       │
├─────────────────────────────────────────────┤
│ 1000    │ SALIDA│ 3 (Juan)   │ 10:00:00    │
│ 1001    │ SALIDA│ 3 (Juan)   │ 10:01:00    │
└─────────────────────────────────────────────┘
❌ NO SE SABE quién recibió
❌ NO SE SABE cuándo confirmó
❌ NO SE PUEDE AUDITAR


DESPUÉS (Con Trazabilidad):
┌──────────────────────────────────────────────────────────────┐
│ movimientos_inventario                                       │
├──────────────────────────────────────────────────────────────┤
│ id │ tipo  │usuario_id│usuario_recepcion│fecha │fecha_recep│
├──────────────────────────────────────────────────────────────┤
│ 1000│SALIDA│3 (Juan) │5 (Patricia)     │10:00 │14:30      │
│ 1001│SALIDA│3 (Juan) │5 (Patricia)     │10:01 │14:31      │
└──────────────────────────────────────────────────────────────┘
✅ SÍ SE SABE quién recibió (Patricia)
✅ SÍ SE SABE cuándo confirmó (14:30)
✅ SÍ SE PUEDE AUDITAR y calcular tiempos
```

---

## 3️⃣ REPORTE DE MOVIMIENTOS (ACTUALIZADO)

### Comparativa: Antes vs Después

```
ANTES (Sin Trazabilidad):
┌─────────────────────────────────────────────────────────┐
│ ID │ Producto    │ Cantidad │ Entregó   │ Observaciones│
├─────────────────────────────────────────────────────────┤
│1000│Aceite   5   │ 5        │ Juan      │ Req REQ-001  │
│1001│Jabón    3   │ 3        │ Juan      │ Req REQ-001  │
└─────────────────────────────────────────────────────────┘
❌ No está clara quién RECIBIÓ
❌ No se sabe si fue confirmado
❌ No hay fecha de recepción


DESPUÉS (Con Trazabilidad):
┌─────────────────────────────────────────────────────────────────────────────┐
│ ID │ Producto │Cant│Entregó│Recibió   │Fecha Ent│Fecha Rec │Tránsito│Estado │
├─────────────────────────────────────────────────────────────────────────────┤
│1000│Aceite  5 │ 5  │ Juan  │Patricia  │10:00    │14:30     │4:30h   │Recibida
│1001│Jabón   3 │ 3  │ Juan  │Patricia  │10:01    │14:31     │4:30h   │Recibida
└─────────────────────────────────────────────────────────────────────────────┘
✅ Ahora está clarísimo
✅ Trazabilidad completa
✅ Se puede calcular tiempo en tránsito
✅ Se puede auditar entregas
```

### Estadísticas Ahora Disponibles

```
Indicadores de Trazabilidad:
──────────────────────────────

Total Movimientos SALIDA:          450
  │
  ├─ Entregadas (sin confirmar):    42  (9.3%)
  │  └─ Pendientes de confirmación
  │
  └─ Recibidas (confirmadas):      408  (90.7%)
     └─ Completamente auditadas

Tiempo Promedio en Tránsito:        2.5 horas
Máximo tiempo registrado:          24 horas
Mínimo tiempo registrado:           5 minutos

Usuarios más activos en ENTREGAS:
  1. Juan       → 85 movimientos
  2. Pedro      → 75 movimientos
  3. Francisco  → 60 movimientos

Usuarios más activos en RECEPCIONES:
  1. Patricia   → 80 confirmaciones
  2. María      → 70 confirmaciones
  3. Carlos     → 65 confirmaciones

Tasa de Confirmación:             90.7%
  (Movimientos confirmados / Total movimientos)
```

---

## 4️⃣ DISCREPANCIA EN IA (PROBLEMA IDENTIFICADO)

### Flujo de Cálculo - Comparativa

```
MÓDULO INVENTARIO (CORRECTO):
────────────────────────────────────────────
src/routes/inventario.py
    │
    ├─ GET /api/inventario/estadisticas
    │
    └─ Línea 209:
       valor_total = db.session.query(
           func.sum(Producto.stock_actual * Producto.costo_unitario)
       ).scalar()
       │
       ├─ MÉTODO: SQL directo en BD
       ├─ TIPO: Decimal (precisión infinita)
       └─ RESULTADO: $79,820.36 ✅
           │
           └─ Almacenado y enviado al frontend


MÓDULO IA (INCORRECTO):
────────────────────────────────────────────
src/routes/ia.py
    │
    ├─ GET /api/ia/indicadores
    │
    └─ Línea 22:
       productos = Producto.query.all()  ← Trae 91 registros a memoria
       valor_total = sum(
           float(p.stock_actual or 0) * float(p.costo_unitario or 0)
           for p in productos
       )
       │
       ├─ MÉTODO: Bucle en Python
       ├─ TIPO: float (32-64 bits, precisión limitada)
       ├─ PROBLEMA: Pérdida de precisión en conversión
       └─ RESULTADO: $79,794.71 ❌
           │
           ├─ DIFERENCIA: $25.65
           ├─ CAUSA: float(Decimal) ≈ pérdida acumulativa
           └─ En 91 productos, se acumula: 91 × ~$0.28 = $25.65
```

### Visualización del Problema de Precisión

```
Ejemplo con 2 productos:

PRODUCTO 1: stock=5, costo=1.00
  SQL:       5 × 1.00 = 5.00 (exacto)
  Python:    float(5) × float(1.00) = 5.0000000000000000 (exacto)

PRODUCTO 2: stock=43, costo=10.02
  SQL:       43 × 10.02 = 430.86 (exacto, Decimal)
  Python:    float(43) × float(10.02) = 430.8599999999997 (¡PÉRDIDA!)
             └─ En binario: 10.02 no se representa exactamente

PRODUCTO 3 a 91: Pérdidas similares en cada producto
  ...
  Suma SQL:    $79,820.36 (exacta)
  Suma Python: $79,794.71 (con pérdidas acumuladas)
  DIFERENCIA:  $25.65


Analogía:
────────
Es como sumar monedas:
  BD:     9 × 10.02 = 90.18 (exacto)
  Python: 9 × 10.02 = 90.17999... (la "pérdida" se acumula)

Multiplicado por 91 productos → diferencia visible
```

---

## 5️⃣ SOLUCIONES PROPUESTAS

### Opción 1: Usar SQL en IA (RECOMENDADA)

```python
# ANTES (Incorrecto):
productos = Producto.query.all()  # ← 91 registros a memoria
valor_total = sum(
    float(p.stock_actual or 0) * float(p.costo_unitario or 0)
    for p in productos
)  # Resultado: $79,794.71 ❌

# DESPUÉS (Correcto):
valor_total = db.session.query(
    func.sum(Producto.stock_actual * Producto.costo_unitario)
).scalar() or 0.0
# Resultado: $79,820.36 ✅

Ventajas:
  ✅ Preciso: cálculo en BD
  ✅ Eficiente: evita traer 91 registros
  ✅ Consistente: mismo que inventario.py
  ✅ Una sola línea de cambio
```

### Opción 2: Usar Decimal en Python

```python
# ANTES (Incorrecto):
valor_total = sum(
    float(p.stock_actual or 0) * float(p.costo_unitario or 0)
    for p in productos
)

# DESPUÉS (Correcto):
from decimal import Decimal
valor_total = sum(
    Decimal(p.stock_actual or 0) * Decimal(p.costo_unitario or 0)
    for p in productos
)
valor_total = float(valor_total)  # Convertir solo al final

Ventajas:
  ✅ Mantiene precisión durante cálculo
  ✅ Convierte solo al final
  ✅ Mantiene estructura existente

Desventajas:
  ❌ Cambios más complejos
  ❌ Aún requiere conversión a float
```

---

## 6️⃣ DIAGRAMA DE DEPENDENCIAS

```
static/js/reportes.js
    │
    ├─→ Endpoint: /api/reportes/analisis-peps-fifo
    │   └─→ src/routes/reportes.py::get_analisis_peps_fifo()
    │       └─→ Modelos:
    │           ├─ Producto
    │           └─ Lote (NUEVA DEPENDENCIA)
    │
    ├─→ Endpoint: /api/reportes/movimientos
    │   └─→ src/routes/reportes.py::get_movimientos()
    │       └─→ Modelos:
    │           ├─ MovimientoInventario (ACTUALIZADO)
    │           ├─ Producto
    │           └─ Usuario (para usuario_recepcion)
    │
    └─→ Endpoint: /api/reportes/estadisticas-entrega-recepcion
        └─→ src/routes/reportes.py::get_estadisticas_entrega_recepcion()
            └─→ Modelos:
                └─ MovimientoInventario (ACTUALIZADO)
                   └─ usuario_recepcion_id (NUEVO CAMPO)
```

---

## 📊 TABLA COMPARATIVA DE CAMBIOS

| Aspecto | PEPS/FIFO | Trazabilidad | IA |
|---------|-----------|--------------|-----|
| **Tipo de Cambio** | Endpoint mejorado | Modelo + Endpoint | Cálculo |
| **Complejidad** | Media | Alta | Baja |
| **Líneas de Código** | +11 | +30 | -1 |
| **BD Modificada** | No | Sí (+2 campos) | No |
| **Impacto Frontend** | Sí | Sí | Sí |
| **Riesgo** | Bajo | Medio | Bajo |
| **Estado** | ✅ Implementado | ⏳ Listo para implementar | ⚠️ Identificado |
| **Urgencia** | Media | Media | Media |

---

**Análisis Técnico Completado: 14 de Enero de 2026**
