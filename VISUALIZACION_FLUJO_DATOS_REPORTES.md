# VISUALIZACIÓN DEL FLUJO DE DATOS - MÓDULO REPORTES

## 1️⃣ DIAGRAMA DE FLUJO: DE DÓNDE VIENEN LOS DATOS

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         ENTRADA DE PRODUCTOS AL ALMACÉN                      │
└─────────────────────────────────────────────────────────────────────────────┘

                            PROVEEDOR
                               │
                               ▼
                    FACTURA (Orden de Compra Pagada)
                    
    ejemplo: FAC-2025-001234
             Fecha: 06/12/2025
             Total: $4,873.50
             Proveedor: Cementos México
                               │
                               ▼
                   ┌─────────────────────────┐
                   │  DETALLE_FACTURA        │
                   ├─────────────────────────┤
                   │ Cemento 50kg | 57 uds   │
                   │ Precio: $85.50 c/u      │
                   │ Subtotal: $4,873.50     │
                   └─────────────────────────┘
                               │
                               ▼
              ╔═══════════════════════════════════════╗
              ║  LOTE CREADO (FIFO)                   ║
              ║  ID: LOTE-PRO-20251207-001            ║
              ║  Cantidad: 57 unidades                ║
              ║  Fecha Entrada: 06/12/2025            ║
              ║  Estado: DISPONIBLE (57 uds)          ║
              ╚═══════════════════════════════════════╝
                               │
                ┌──────────────┴──────────────┐
                │                             │
                ▼                             ▼
        REQUISICIÓN (Salida 1)        REQUISICIÓN (Salida 2)
        REQ-2025-0045                 REQ-2025-0046
        19 Cemento                    38 Cemento
        Obra A                        Obra B
                │                         │
                ▼                         ▼
        MOVIMIENTO_INVENTARIO      MOVIMIENTO_INVENTARIO
        TIPO: SALIDA               TIPO: SALIDA
        CANTIDAD: 19               CANTIDAD: 38
                │                         │
                └──────────────┬──────────┘
                               ▼
              ╔═══════════════════════════════════════╗
              ║  LOTE ACTUALIZADO                     ║
              ║  ID: LOTE-PRO-20251207-001            ║
              ║  Entrada: 57 unidades                 ║
              ║  Distribuido: 57 unidades (19+38)    ║
              ║  Disponible: 0 unidades               ║
              ║  Estado: AGOTADO                      ║
              ╚═══════════════════════════════════════╝


┌─────────────────────────────────────────────────────────────────────────────┐
│                      TABLA "LOTES FIFO" QUE VE EL USUARIO                    │
├─────────────────────────────────────────────────────────────────────────────┤
│ Lote #                  │ Producto    │ Entrada │ Distrib │ Dispon │ Estado │
├─────────────────────────┼─────────────┼─────────┼─────────┼────────┼────────┤
│ LOTE-PRO-20251207-001   │ Cemento 50k │   57    │   57    │   0    │ AGOTADO│
│ LOTE-PRO-20251208-002   │ Arena fina  │   100   │   75    │   25   │ PARCIAL│
│ LOTE-PRO-20251210-003   │ Grava       │   150   │   0     │   150  │ DISPON │
└─────────────────────────┴─────────────┴─────────┴─────────┴────────┴────────┘
```

---

## 2️⃣ DIAGRAMA DE FLUJO: CÁLCULOS DE KPIs

```
╔════════════════════════════════════════════════════════════════╗
║             KPIs = INDICADORES GERENCIALES (Métricas)         ║
╚════════════════════════════════════════════════════════════════╝

1. ROTACIÓN DE INVENTARIO
   ═══════════════════════════════════════════════════════════════
   
   Valor Promedio Stock = (Stock1 * Costo1) + (Stock2 * Costo2) + ...
                          ──────────────────────────────────────────
                                    Número de Productos
   
   Salidas Anuales = SUM(Cantidad * Costo) de todos MOVIMIENTO_INVENTARIO
                     WHERE tipo = 'SALIDA' AND fecha >= hace 365 días
   
   Rotación = Salidas Anuales / Valor Promedio Stock
   
   Ejemplo:
   - Valor Promedio: $50,000
   - Salidas Anuales: $200,000
   - Rotación = 200,000 / 50,000 = 4.0x/año ✅ BUENO
   
   Rango Óptimo: 3-5x/año
   Menos de 3: Inventario muy alto (dinero atrapado)
   Más de 5: Riesgo de stockouts

───────────────────────────────────────────────────────────────────

2. DÍAS DE INVENTARIO
   ═══════════════════════════════════════════════════════════════
   
   Días = 365 / Rotación
   
   Ejemplo:
   - Rotación = 4.0
   - Días = 365 / 4.0 = 91.25 días ⚠️ REVISAR
   
   Rango Óptimo: < 90 días
   Interpretación: Promedio de tiempo que un producto está en almacén

───────────────────────────────────────────────────────────────────

3. CUMPLIMIENTO FIFO
   ═══════════════════════════════════════════════════════════════
   
   % = (Movimientos en Orden Cronológico / Total Movimientos) × 100
   
   Orden correcto: Lote más viejo se agota ANTES que lote nuevo
   
   Lote A (entrada 01/12) → Debe salir primero
   Lote B (entrada 05/12) → Debe salir después
   
   Si Lote B se agota primero → INCUMPLIMIENTO FIFO
   
   Rango Óptimo: > 95%

───────────────────────────────────────────────────────────────────

4. PRECISIÓN INVENTARIO
   ═══════════════════════════════════════════════════════════════
   
   % = (Stock Sistema / Stock Real) × 100
   
   Stock Sistema = Suma de movimientos en base de datos
   Stock Real = Conteo físico en almacén
   
   Diferencias por:
   - Errores de digitación
   - Pérdidas o roturas
   - Discrepancias no registradas
   
   Rango Óptimo: > 99%

───────────────────────────────────────────────────────────────────

5. TASA DE ENTREGA
   ═══════════════════════════════════════════════════════════════
   
   % = (Requisiciones Completadas / Total Requisiciones) × 100
   
   Requisiciones Completadas = estado = 'Completada'
   
   Rango Óptimo: > 90%
   Interpretación: % de requisiciones entregadas a tiempo

───────────────────────────────────────────────────────────────────

6. COSTO PROMEDIO UNITARIO
   ═══════════════════════════════════════════════════════════════
   
   Promedio = SUM(Costo Promedio de cada Producto) / Número de Productos
   
   Costo Promedio = (Valor Total Stock) / (Cantidad Total)
   
   Información: Precio promedio por unidad en el almacén
```

---

## 3️⃣ DIAGRAMA DE BALANCE FINANCIERO

```
╔════════════════════════════════════════════════════════════════╗
║                    BALANCE FINANCIERO                          ║
║                 (Estado Económico del Almacén)                 ║
╚════════════════════════════════════════════════════════════════╝

PERÍODO: Últimos 30 días

┌─────────────────────────────────────────────────────────────────┐
│ ENTRADAS (¿Cuánto nos costó lo que entrró?)                    │
├─────────────────────────────────────────────────────────────────┤
│ Total Facturas:          12 órdenes de compra                  │
│ Subtotal Comprado:       $145,000.00                           │
│ Promedio por Factura:    $12,083.33                            │
│                          ──────────────────────────────────────│
│ TOTAL ENTRADAS:          $145,000.00  ▼ ENTRADA DE DINERO      │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│ SALIDAS (¿Cuánto nos costó lo que salió?)                      │
├─────────────────────────────────────────────────────────────────┤
│ Total Movimientos:       45 requisiciones                      │
│ Valor Distribuido:       $98,500.00  (costo al que salió)      │
│ Promedio por Salida:     $2,188.89                             │
│                          ──────────────────────────────────────│
│ TOTAL SALIDAS:           $98,500.00  ▲ SALIDA DE INVENTARIO    │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│ INVENTARIO ACTUAL EN ALMACÉN                                    │
├─────────────────────────────────────────────────────────────────┤
│ Valor Total en Almacén:  $46,500.00  (lo que queda)            │
│ Unidades en Stock:       234 unidades                          │
│ Costo Promedio Unitario: $198.72                               │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│ VERIFICACIÓN DE EQUILIBRIO (Balance de Ecuación)                │
├─────────────────────────────────────────────────────────────────┤
│ Entradas - Salidas = Stock Actual                              │
│                                                                 │
│ $145,000 - $98,500 = $46,500 ✅ CORRECTO                      │
│                                                                 │
│ La ecuación cuadra → No hay discrepancias                      │
│ Estado: ✅ EQUILIBRADO (Diferencia: $0.00)                    │
└─────────────────────────────────────────────────────────────────┘
```

---

## 4️⃣ ESTRUCTURA DE LA TABLA "REQUISICIONES ENTREGADAS"

```
╔═══════════════════════════════════════════════════════════════════╗
║          REQUISICIONES ENTREGADAS - TRAZABILIDAD FIFO             ║
╚═══════════════════════════════════════════════════════════════════╝

┌─────────────┬────────────────┬────────┬─────────────┬──────────────┐
│ REQ #       │ Producto       │ Cant.  │ Fecha       │ Estado       │
├─────────────┼────────────────┼────────┼─────────────┼──────────────┤
│ REQ-25-001  │ Cemento 50kg   │ 50 uds │ 06/12/2025  │ ✅ ENTREGADA │
├─────────────┼────────────────┼────────┼─────────────┼──────────────┤
│ REQ-25-002  │ Arena fina     │ 100ud  │ 07/12/2025  │ ⏳ 80% PARCIAL│
├─────────────┼────────────────┼────────┼─────────────┼──────────────┤
│ REQ-25-003  │ Grava          │ 75 uds │ 08/12/2025  │ ❌ PENDIENTE │
├─────────────┼────────────────┼────────┼─────────────┼──────────────┤
│ REQ-25-004  │ Cemento 50kg   │ 25 uds │ 09/12/2025  │ ✅ ENTREGADA │
└─────────────┴────────────────┴────────┴─────────────┴──────────────┘

ESTADÍSTICAS GENERALES:
- Total Requisiciones: 45
- Completadas: 41 (91%)
- Parciales: 3 (7%)
- Pendientes: 1 (2%)

TASA DE ENTREGA: 91% ✅ BUENA
Rango Óptimo: > 90%

LOTES UTILIZADOS POR REQUISICIÓN:
REQ-25-001: LOTE-PRO-20251207-001 (Cemento - Factura FAC-2025-001234)
REQ-25-002: LOTE-PRO-20251208-002 (Arena - Factura FAC-2025-001235)
REQ-25-003: LOTE-PRO-20251210-003 (Grava - Factura FAC-2025-001236)
```

---

## 5️⃣ DIAGRAMA DE AUDITORÍA - REGISTRO COMPLETO

```
╔════════════════════════════════════════════════════════════════╗
║                    LOG DE AUDITORÍA                            ║
║           (Quién hizo qué, cuándo, dónde y cómo)              ║
╚════════════════════════════════════════════════════════════════╝

┌────────────────────────────────────────────────────────────────┐
│ [06/12/2025 10:30:45] CREAR FACTURA                           │
├────────────────────────────────────────────────────────────────┤
│ Usuario:      juan.gomez (Juan López - Encargado Compras)     │
│ IP:           192.168.1.100                                    │
│ Navegador:    Chrome 120.0                                     │
│ Acción:       CREAR                                            │
│ Tabla:        facturas                                         │
│ Registro:     FAC-2025-001234                                  │
│ Cambios:                                                       │
│   ├─ numero_factura: FAC-2025-001234                          │
│   ├─ proveedor_id: 45 (Cementos México)                       │
│   ├─ fecha_factura: 2025-12-06                                │
│   ├─ total: 4873.50                                            │
│   └─ estado: RECIBIDA                                          │
│ Resultado:    ✅ ÉXITO                                         │
│ Firma:        HASH: a7f3k2...                                  │
└────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────┐
│ [06/12/2025 11:15:30] CREAR MOVIMIENTO INVENTARIO             │
├────────────────────────────────────────────────────────────────┤
│ Usuario:      admin (Sistema - Automático)                     │
│ IP:           localhost                                        │
│ Acción:       CREAR                                            │
│ Tabla:        movimiento_inventario                            │
│ Cambios:                                                       │
│   ├─ tipo: ENTRADA                                             │
│   ├─ producto_id: 5 (Cemento 50kg)                            │
│   ├─ cantidad: 57                                              │
│   ├─ costo_unitario: 85.50                                     │
│   ├─ referencia_tipo: factura                                  │
│   ├─ referencia_id: 123 (FAC-2025-001234)                     │
│   └─ fecha: 2025-12-06 11:15:30                               │
│ Resultado:    ✅ ÉXITO                                         │
└────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────┐
│ [10/12/2025 14:20:15] CREAR REQUISICIÓN                       │
├────────────────────────────────────────────────────────────────┤
│ Usuario:      maria.lopez (María García - Obra A)             │
│ IP:           192.168.1.105                                    │
│ Acción:       CREAR                                            │
│ Tabla:        requisiciones                                    │
│ Cambios:                                                       │
│   ├─ numero: REQ-2025-0045                                     │
│   ├─ solicitante_id: 8 (María García)                         │
│   ├─ destino: Obra A                                           │
│   ├─ fecha_solicitud: 2025-12-10                              │
│   └─ estado: VALIDADA                                          │
│ Resultado:    ✅ ÉXITO                                         │
└────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────┐
│ [10/12/2025 14:30:00] CREAR MOVIMIENTO INVENTARIO             │
├────────────────────────────────────────────────────────────────┤
│ Usuario:      carlos.perez (Carlos Pérez - Almacén)           │
│ IP:           192.168.1.110                                    │
│ Acción:       CREAR                                            │
│ Tabla:        movimiento_inventario                            │
│ Cambios:                                                       │
│   ├─ tipo: SALIDA                                              │
│   ├─ producto_id: 5 (Cemento 50kg)                            │
│   ├─ cantidad: 19                                              │
│   ├─ costo_unitario: 85.50 (conserva costo original)          │
│   ├─ referencia_tipo: requisicion                             │
│   ├─ referencia_id: 45 (REQ-2025-0045)                        │
│   └─ fecha: 2025-12-10 14:30:00                               │
│ Resultado:    ✅ ÉXITO                                         │
│ Stock Actualizado: De 57 a 38 unidades                         │
└────────────────────────────────────────────────────────────────┘

ANÁLISIS:
✅ Trazabilidad completa de la transacción
✅ Usuario responsable identificado
✅ IP registrada para seguridad
✅ Timestamp exacto del evento
✅ Cambios antes/después registrados
✅ Firma digital (HASH) para integridad
```

---

## 6️⃣ ARQUITECTURA DE GRÁFICOS RECOMENDADOS

```
╔════════════════════════════════════════════════════════════════╗
║              GRÁFICOS PARA DASHBOARD DE REPORTES               ║
╚════════════════════════════════════════════════════════════════╝

TAB 1: GRÁFICOS
═════════════════════════════════════════════════════════════════

┌─ Distribución por Lote (DOUGHNUT)
│  ╔════════════════════════════════════════╗
│  ║  LOTE-PRO-20251207: 57 unidades        ║
│  ║  ┌──────────────────┬─────────────────┐ ║
│  ║  │ Distribuido: 38  │  Disponible: 19 │ ║
│  ║  │      [ROJO]      │    [VERDE]      │ ║
│  ║  └──────────────────┴─────────────────┘ ║
│  ║  LOTE-PRO-20251208: 100 unidades        ║
│  ║  ┌──────────────────┬─────────────────┐ ║
│  ║  │ Distribuido: 75  │  Disponible: 25 │ ║
│  ║  │      [ROJO]      │    [VERDE]      │ ║
│  ║  └──────────────────┴─────────────────┘ ║
│  ╚════════════════════════════════════════╝

├─ Cantidad por Producto (BAR CHART)
│  ╔════════════════════════════════════════╗
│  ║ Cemento 50kg    ▰▰▰▰▰▰▰▰▰▰▰▰▰ 157 uds  ║
│  ║ Arena fina      ▰▰▰▰▰▰▰▰▰▰▰ 125 uds    ║
│  ║ Grava           ▰▰▰▰▰▰▰▰▰▰▰▰ 150 uds   ║
│  ║ Acero           ▰▰▰▰▰ 75 uds            ║
│  ║ Ladrillo        ▰▰▰▰▰▰▰ 99 uds          ║
│  ╚════════════════════════════════════════╝

└─ Entradas vs Salidas (LINE CHART)
   ╔════════════════════════════════════════╗
   ║ 200├
   ║    │      ╱╲         ╱╲
   ║ 150├    ╱  ╲       ╱  ╲
   ║    │   ╱    ╲─────╱    ╲
   ║ 100├  ╱                  ╲
   ║    │ ╱      ─────────      ╲
   ║  50├╱                        ╲
   ║    │───────────────────────────
   ║    └─────────────────────────────
   ║      1  2  3  4  5  6  7  8  9 10
   ║  
   ║  Línea Verde (━): Entradas
   ║  Línea Roja  (—): Salidas
   ╚════════════════════════════════════════╝

TAB 2: KPIs (Tarjetas Individuales)
═════════════════════════════════════════════════════════════════

┌──────────────────────┬──────────────────────┬──────────────────────┐
│  Rotación Inventario │  Días de Inventario  │  Cumplimiento FIFO   │
├──────────────────────┼──────────────────────┼──────────────────────┤
│     4.2x/año         │     86 días          │      97.5%           │
│   ✅ BUENO           │   ✅ BUENO           │   ✅ EXCELENTE       │
│  (Rango: 3-5)        │  (Rango: <90)        │  (Rango: >95%)       │
└──────────────────────┴──────────────────────┴──────────────────────┘

┌──────────────────────┬──────────────────────┬──────────────────────┐
│ Precisión Inventario │  Tasa de Entrega     │ Costo Promedio Unitario
├──────────────────────┼──────────────────────┼──────────────────────┤
│      99.8%           │      92.3%           │      $198.72         │
│   ✅ EXCELENTE       │   ✅ BUENO           │   ℹ️  INFORMATIVO   │
│  (Rango: >99%)       │  (Rango: >90%)       │  (Sin rango)         │
└──────────────────────┴──────────────────────┴──────────────────────┘

TAB 3: TIMELINE (Histórico Vertical)
═════════════════════════════════════════════════════════════════

   ⬇️ [06/12/2025 10:30] ENTRADA - FAC-2025-001234
   │  Cemento 50kg | 57 unidades | $85.50 c/u | Juan López
   │
   ├─ [07/12/2025 09:15] ENTRADA - FAC-2025-001235
   │  Arena fina | 100 unidades | $32.00 c/u | Juan López
   │
   ├─ [10/12/2025 14:30] SALIDA - REQ-2025-0045
   │  Cemento 50kg | 19 unidades | Obra A | Carlos Pérez
   │
   └─ [12/12/2025 16:45] SALIDA - REQ-2025-0046
      Arena fina | 75 unidades | Obra B | Carlos Pérez
```

---

## 7️⃣ FLUJO DE DATOS EN TIEMPO REAL

```
USER INTERFACE (Web Browser)
    ▲
    │ actualiza cada 30 segundos
    │
    └──────► /api/reportes/lotes-fifo
             /api/reportes/movimientos
             /api/reportes/balance-financiero
             /api/reportes/kpis
             
                    ▲
                    │
              BACKEND (Python Flask)
                    │
        ┌───────────┼───────────┐
        ▼           ▼           ▼
    BASE DE DATOS (SQLite)
    
    ├─ facturas            (Órdenes de compra)
    ├─ detalle_factura     (Productos por orden)
    ├─ productos           (Catálogo + stock)
    ├─ movimiento_inventario (Historial de cambios)
    ├─ requisiciones       (Salidas)
    ├─ usuarios            (Quién hizo qué)
    └─ audit_log           (Trazabilidad)
```

---

Esta visualización debe ayudarte a entender exactamente de dónde viene cada dato en el dashboard.

