# DIAGRAMA VISUAL: FLUJO DE FACTURAS CORREGIDO

## Flujo Antes (Incorrecto) ❌

```
ORDEN DE COMPRA
    ↓
CREAR FACTURA (automática)
    ↓
COMPLETAR FACTURA (sin marcación)
    ↓
ACTUALIZA TODO AL INVENTARIO
    ↓
PROBLEMA: 
- No diferencia entre recibido/pendiente
- Actualiza inventario sin validar llegada
- No hay evidencia de qué llegó
```

---

## Flujo Después (Correcto) ✅

```
ORDEN DE COMPRA (SIN CAMBIOS)
├─ Registra productos a comprar
├─ Especifica cantidades
├─ Define costos
└─ Se aprueba

↓ ↓ ↓

CREAR FACTURA NUEVA
├─ Se vincula a la orden
├─ Obtiene detalles automáticamente
├─ Estado: BORRADOR
└─ Listo para recepción

↓ ↓ ↓

MARCAR RECEPCIÓN DE ITEMS
├─ Para cada producto:
│  ├─ Seleccionar: ✓ RECIBIDO
│  ├─ Seleccionar: ⚠ PARCIAL (falta algo)
│  ├─ Seleccionar: ✗ PENDIENTE (no llegó)
│  └─ Agregar observaciones (si es necesario)
│
└─ Todos los items DEBEN estar marcados

↓ ↓ ↓

VALIDAR RECEPCIÓN (Opcional pero recomendado)
├─ Sistema verifica que TODO está marcado
├─ Si hay items sin marcar → ERROR ❌
└─ Si todo OK → Mensaje verde ✓

↓ ↓ ↓

COMPLETAR FACTURA
├─ Sistema valida nuevamente
├─ Procesa inventario:
│  ├─ Items RECIBIDO → +cantidad al stock
│  ├─ Items PARCIAL → +cantidad al stock
│  └─ Items PENDIENTE → Sin cambios (0)
│
├─ Calcula costo promedio ponderado
├─ Crea movimientos de auditoría
├─ Marca factura como COMPLETADA
└─ Actualiza orden como COMPLETADA

↓ ↓ ↓

INVENTARIO EN TIEMPO REAL ✓
├─ Stock actualizado
├─ Costo promedio recalculado
├─ Movimientos registrados
└─ Auditoría completa
```

---

## Matriz de Decisión: Qué Pasa con Cada Item

### RECIBIDO ✓
```
Usuario marca: ✓ RECIBIDO
        ↓
¿Llegó completo?: SÍ
        ↓
Inventario se actualiza: SÍ
        ↓
Stock anterior: 100
Stock nuevo: 100 + 50 = 150
```

### PARCIAL ⚠
```
Usuario marca: ⚠ PARCIAL
Observaciones: "Faltó 1 unidad"
        ↓
¿Llegó parte?: SÍ (pero incompleto)
        ↓
Inventario se actualiza: SÍ (con cantidad solicitada)
        ↓
Stock anterior: 100
Stock nuevo: 100 + 50 = 150
Nota: Observación documenta la faltante
```

### PENDIENTE ✗
```
Usuario marca: ✗ PENDIENTE
Observaciones: "Aún no entrega el proveedor"
        ↓
¿Llegó?: NO
        ↓
Inventario se actualiza: NO
        ↓
Stock anterior: 100
Stock nuevo: 100 (sin cambios)
Nota: Se registra para auditoría/seguimiento
```

---

## Interfaz Usuario - Sección Recepción

```
┌─────────────────────────────────────────────────────┐
│ 📋 RECEPCIÓN DE PRODUCTOS                           │
├─────────────────────────────────────────────────────┤
│                                                     │
│ Marca cada producto como Recibido, Parcial o      │
│ Pendiente antes de completar la factura.          │
│                                                     │
│ ┌────────────────────────────────────────────────┐ │
│ │ Producto | Cantidad | Estado | Observaciones │ │
│ ├────────────────────────────────────────────────┤ │
│ │ Tornillo │   100    │ ✓ Recibido │         │ │
│ │ Tuerca   │    50    │ ⚠ Parcial  │ Falta 1 │ │
│ │ Arandela │   200    │ ✗ Pendiente│ Aún no  │ │
│ └────────────────────────────────────────────────┘ │
│                                                     │
│  [Validar Recepción]  [Completar Factura]         │
│                                                     │
└─────────────────────────────────────────────────────┘
```

---

## Validación de Completeness

```
ANTES DE COMPLETAR:
┌─ ¿Todos los items están marcados?
│  ├─ SÍ → Continuar ✓
│  └─ NO → ERROR ❌
│      "No se puede completar. X items sin marcar"
│
└─ Mostrar items sin marcar:
   - Tornillo ✗ Sin marcar
   - Tuerca ✗ Sin marcar
```

---

## Respuesta del Sistema - Completación Exitosa

```
┌─────────────────────────────────────────┐
│ ✓ FACTURA COMPLETADA EXITOSAMENTE       │
├─────────────────────────────────────────┤
│                                         │
│ Factura #FAC-2026-001 completada       │
│ Inventario actualizado automáticamente │
│                                         │
│ PRODUCTOS INGRESADOS (2):               │
│ ┌─────────────────────────────────────┐ │
│ │ Producto  │ Estado    │ Cantidad   │ │
│ ├─────────────────────────────────────┤ │
│ │ Tornillo  │ ✓ Recibido│ +100       │ │
│ │ Tuerca    │ ⚠ Parcial │ +50        │ │
│ └─────────────────────────────────────┘ │
│                                         │
│ PRODUCTOS PENDIENTES (1):                │
│ ┌─────────────────────────────────────┐ │
│ │ Producto  │ Estado     │ Razón     │ │
│ ├─────────────────────────────────────┤ │
│ │ Arandela  │ ✗ Pendiente│ No llegó  │ │
│ └─────────────────────────────────────┘ │
│                                         │
│ Cambios realizados:                     │
│ ✓ Stock disponible actualizado          │
│ ✓ Costo promedio recalculado            │
│ ✓ Movimientos registrados para auditoría│
│ ✓ Orden marcada como completada         │
│                                         │
└─────────────────────────────────────────┘
```

---

## Endpoints API - Resumen

### 1. Marcar Recepción de Item
```
POST /api/compras/facturas/{factura_id}/detalles/{detalle_id}/marcar-recepcion
{
    "estado": "Recibido|Parcial|Pendiente",
    "observaciones": "Opcional"
}
→ 200 OK (item actualizado)
→ 400 Error (factura no en Borrador)
```

### 2. Validar Recepción
```
GET /api/compras/facturas/{factura_id}/validar-recepcion
→ 200 OK
{
    "valida": bool,
    "items_sin_marcar": int,
    "detalles": [...]
}
```

### 3. Completar Factura
```
POST /api/compras/facturas/{factura_id}/completar
→ 200 OK (factura completada, inventario actualizado)
→ 400 Error (items sin marcar)
```

---

## Casos de Uso Reales

### Caso 1: Recepción Perfecta ✓
```
Pedido: 100 Tornillos + 50 Tuercas
Llega: 100 Tornillos + 50 Tuercas
       ↓ Marcar TODOS como "Recibido"
       ↓ Completar
Resultado: Stock += 100 + 50
Inventario: ACTUALIZADO ✓
```

### Caso 2: Recepción Parcial ⚠
```
Pedido: 100 Tornillos + 50 Tuercas + 200 Arandelas
Llega: 100 Tornillos + 50 Tuercas (falta Arandelas)
       ↓ Marcar Tornillos: RECIBIDO
       ↓ Marcar Tuercas: RECIBIDO
       ↓ Marcar Arandelas: PENDIENTE (obs: "No llegaron")
       ↓ Completar
Resultado: Stock += 100 + 50 (sin Arandelas)
Inventario: ACTUALIZADO CON LO RECIBIDO ✓
Pendiente: REGISTRADO PARA SEGUIMIENTO ⚠
```

### Caso 3: Recepción Incompleta ✗
```
Pedido: 100 Tornillos + 50 Tuercas + 200 Arandelas
Llega: Solo 100 Tornillos
       ↓ Marcar Tornillos: RECIBIDO
       ↓ Marcar Tuercas: PENDIENTE (obs: "No entregó")
       ↓ Marcar Arandelas: PENDIENTE (obs: "No entregó")
       ↓ Completar
Resultado: Stock += 100 (solo Tornillos)
Inventario: ACTUALIZADO CON LO RECIBIDO ✓
Pendientes: REGISTRADOS PARA RECLAMACIÓN ✗
```

---

## Ventajas de la Nueva Solución

✅ **Control**: Cada item se marca explícitamente
✅ **Flexibilidad**: Maneja recepciones parciales y pendientes
✅ **Auditoría**: Todo queda registrado
✅ **Automatización**: Inventario actualiza sin intervención manual
✅ **Trazabilidad**: Puedes ver qué llegó, qué no, cuándo y quién
✅ **Integridad**: No se actualiza inventario sin evidencia
✅ **Reportes**: Puedes analizar recepciones incompletas

---

## Transición sin Impacto

- ORDEN DE COMPRA: 100% sin cambios ✓
- INVENTARIO: Mismo funcionamiento, mejor control ✓
- AUDITORÍA: Más completa que antes ✓
- USUARIOS: Interfaz intuitiva con guía clara ✓
