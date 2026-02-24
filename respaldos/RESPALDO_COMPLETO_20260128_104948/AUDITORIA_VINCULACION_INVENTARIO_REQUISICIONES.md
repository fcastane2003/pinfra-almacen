# 🔗 VINCULACIÓN INVENTARIO ↔ REQUISICIONES - TRAZABILIDAD CONTABLE

**Auditoría**: Relación entre cambios de requisición e impacto en inventario  
**Fecha**: 12 de Enero de 2026  
**Alcance**: Flujo completo de stock

---

## 📊 TABLA 1: IMPACTO EN STOCK POR ESTADO DE REQUISICIÓN

| Fase | Estado | Acción | stock_actual | MovimientoInventario | RequisicionDetalle.cantidad_entregada | Notas |
|------|--------|--------|:---:|:---:|:---:|---------|
| **1** | Pendiente | Crear | ❌ | ❌ | 0 | Solo creación de registro |
| **2** | Validada | Validar | ❌ | ❌ | 0 | Validación administrativo |
| **3** | Aprobada | Aprobar | ❌ | ❌ | 0 | Autorización (SIN DESCUENTO) |
| **4** | Entregada | Entregar | ✅ DESCUENTA | ✅ SALIDA | = cantidad_solicitada | 🔴 PUNTO CRÍTICO |
| **5** | Completada | Recibir | ❌ | ❌ | sin cambio | Confirmación (stock ya descontó) |

---

## 🔄 EJEMPLO PASO A PASO: DE SOLICITUD A DESCUENTO

### **ESCENARIO: Patricia solicita 10L de ACEITE MINERAL**

#### **ESTADO INICIAL DEL SISTEMA**

```
TABLA: productos (ID: 5, ACEITE MINERAL 500ML)
├── stock_actual: 50 litros
├── stock_minimo: 10 litros
├── stock_maximo: 100 litros
├── costo_unitario: $100.00 por litro
├── costo_promedio: $100.00
└── valor_total_inventario: 50 × $100 = $5,000.00

TABLA: lotes (para producto ID 5)
├── LOTE-202601-001: 50 litros @ $100.00
└── Cantidad disponible: 50 litros
```

---

### **FASE 1: CREACIÓN (Estado: PENDIENTE)**

```
ACCIÓN: Patricia crea requisición con 10 litros de ACEITE MINERAL

ENDPOINT: POST /api/requisiciones/requisiciones
BODY:
{
  "detalles": [
    {
      "producto_id": 5,
      "cantidad_solicitada": 10
    }
  ],
  "destino": "Almacén Central",
  "observaciones": "Reabastecimiento semanal"
}

RESPUESTA:
{
  "id": 85,
  "folio": "REQ-120126-008"
}

INSERCIONES EN BD:
┌─────────────────────────────────────────────────────────┐
│ TABLA: requisiciones (NUEVA FILA)                       │
├─────────────────────────────────────────────────────────┤
│ id               │ 85                                    │
│ numero           │ REQ-120126-008                        │
│ estado           │ "Pendiente" ← AQUÍ                   │
│ solicitante_id   │ 2 (Patricia)                          │
│ fecha_solicitud  │ 2026-01-12 10:30:00                  │
│ fecha_aprobacion │ NULL                                  │
│ fecha_entrega    │ NULL                                  │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│ TABLA: requisiciones_detalle (NUEVA FILA)              │
├─────────────────────────────────────────────────────────┤
│ id                       │ 1                             │
│ requisicion_id           │ 85                            │
│ producto_id              │ 5                             │
│ cantidad_solicitada      │ 10                            │
│ cantidad_entregada       │ 0 ← INICIALMENTE CERO        │
│ lotes_utilizados         │ NULL                          │
└─────────────────────────────────────────────────────────┘

ESTADO ACTUAL DE INVENTARIO:
├── stock_actual: 50 litros ← SIN CAMBIO ✅
├── costo_unitario: $100.00
└── valor: $5,000.00

MOVIMIENTOS_INVENTARIO:
├── Cantidad de registros: 0 ← NO SE REGISTRA AÚN
```

---

### **FASE 2: VALIDACIÓN (Estado: VALIDADA)**

```
ACCIÓN: Supervisor valida la requisición

ENDPOINT: POST /api/requisiciones/requisiciones/85/validar
BODY: {}

VALIDACIONES PREVIAS:
├── ¿Requisición 85 existe? SÍ ✓
├── ¿Estado actual es "Pendiente"? SÍ ✓
└── ¿Usuario es Supervisor? SÍ ✓

ACTUALIZACIÓN EN BD:
┌─────────────────────────────────────────────────────────┐
│ TABLA: requisiciones (ACTUALIZACIÓN)                    │
├─────────────────────────────────────────────────────────┤
│ estado              │ "Pendiente" → "Validada" ← CAMBIO │
│ supervisor_id       │ NULL → 3 (Supervisor)             │
│ fecha_solicitud     │ 2026-01-12 10:30:00 (sin cambio)  │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│ TABLA: requisiciones_estados (NUEVA FILA - HISTORIAL)  │
├─────────────────────────────────────────────────────────┤
│ requisicion_id      │ 85                                │
│ estado_anterior      │ "Pendiente"                       │
│ estado_nuevo         │ "Validada"                        │
│ usuario_id           │ 3 (Supervisor)                    │
│ comentarios          │ "Requisición validada..."         │
│ fecha               │ 2026-01-12 11:00:00               │
└─────────────────────────────────────────────────────────┘

ESTADO ACTUAL DE INVENTARIO:
├── stock_actual: 50 litros ← SIN CAMBIO ✅
├── Movimientos registrados: 0

⚠️ IMPORTANTE: El stock NO baja aquí, solo se está validando.
```

---

### **FASE 3: APROBACIÓN (Estado: APROBADA)**

```
ACCIÓN: Coordinador aprueba la requisición

ENDPOINT: POST /api/requisiciones/requisiciones/85/aprobar
BODY: {}

VALIDACIONES PREVIAS:
├── ¿Requisición 85 existe? SÍ ✓
├── ¿Estado actual IN ("Validada", "Pendiente")? SÍ ✓
└── ¿Usuario es Coordinador? SÍ ✓

ACTUALIZACIÓN EN BD:
┌─────────────────────────────────────────────────────────┐
│ TABLA: requisiciones (ACTUALIZACIÓN)                    │
├─────────────────────────────────────────────────────────┤
│ estado              │ "Validada" → "Aprobada" ← CAMBIO │
│ coordinador_id      │ NULL → 4 (Coordinador)            │
│ fecha_aprobacion    │ NULL → 2026-01-12 11:30:00        │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│ TABLA: requisiciones_estados (NUEVA FILA)              │
├─────────────────────────────────────────────────────────┤
│ requisicion_id      │ 85                                │
│ estado_anterior      │ "Validada"                        │
│ estado_nuevo         │ "Aprobada"                        │
│ usuario_id           │ 4 (Coordinador)                   │
│ fecha               │ 2026-01-12 11:30:00               │
└─────────────────────────────────────────────────────────┘

ESTADO ACTUAL DE INVENTARIO:
├── stock_actual: 50 litros ← SIN CAMBIO AÚN ✅
├── Movimientos registrados: 0

🚨 PUNTO CRÍTICO: Aunque la requisición está APROBADA,
   el stock NO se descuenta aún.
   Esto es deliberado: la aprobación es solo autorización.
   El descuento ocurre cuando REALMENTE se entrega.
```

---

### **FASE 4: ENTREGA (Estado: ENTREGADA) 🔴 DESCUENTO OCURRE AQUÍ**

```
ACCIÓN: Francisco (Almacén) entrega los 10 litros

ENDPOINT: POST /api/requisiciones/requisiciones/85/entregar
BODY: {}

VALIDACIONES PREVIAS CRÍTICAS:
├── ¿Requisición 85 existe? SÍ ✓
├── ¿Estado actual es "Aprobada"? SÍ ✓
│
├─ FOR EACH detalle IN requisición.detalles:
│  │
│  ├─ Detalle 1: producto_id=5, cantidad_solicitada=10
│  │  │
│  │  ├─ Obtener producto 5
│  │  ├─ stock_actual = 50
│  │  ├─ ¿50 >= 10? SÍ ✓ → PROCEDER
│  │  └─ Continuar...

█████████████████████████████████████████████████████████
OPERACIÓN ATÓMICA: COMIENZA TRANSACCIÓN
█████████████████████████████████████████████████████████

PASO 1: DESCONTAR STOCK DEL PRODUCTO
┌─────────────────────────────────────────────────────────┐
│ TABLA: productos (ACTUALIZACIÓN) ← CAMBIO IMPORTANTE    │
├─────────────────────────────────────────────────────────┤
│ stock_actual        │ 50 → 40 litros ✅ DESCUENTADO    │
│ costo_unitario      │ $100.00 (sin cambio)             │
│ valor_inventario    │ $5,000 → $4,000 ✅               │
│ fecha_actualizacion │ 2026-01-12 11:45:00              │
└─────────────────────────────────────────────────────────┘

PASO 2: MARCAR CANTIDAD ENTREGADA
┌─────────────────────────────────────────────────────────┐
│ TABLA: requisiciones_detalle (ACTUALIZACIÓN)            │
├─────────────────────────────────────────────────────────┤
│ cantidad_entregada  │ 0 → 10 litros ✅                  │
│ lotes_utilizados    │ "LOTE-202601-001" (JSON)          │
└─────────────────────────────────────────────────────────┘

PASO 3: REGISTRAR MOVIMIENTO EN KARDEX
┌─────────────────────────────────────────────────────────┐
│ TABLA: movimientos_inventario (NUEVA FILA) ← AUDITORÍA │
├─────────────────────────────────────────────────────────┤
│ id                  │ 1 (auto)                          │
│ tipo                │ "SALIDA" ← TIPO DE MOVIMIENTO     │
│ producto_id         │ 5 (ACEITE MINERAL)                │
│ lote_id             │ 1 (LOTE-202601-001 - PEPS)        │
│ cantidad            │ 10 litros ← CANTIDAD SALIDA       │
│ costo_unitario      │ $100.00 ← COSTO EN MOMENTO        │
│ referencia_tipo     │ "requisicion" ← TRAZABILIDAD      │
│ referencia_id       │ 85 (ID de requisición)            │
│ usuario_id          │ 3 (Francisco - Almacén)           │
│ observaciones       │ "Entrega por REQ-120126-008"      │
│ fecha               │ 2026-01-12 11:45:00 ← TIMESTAMP   │
└─────────────────────────────────────────────────────────┘

PASO 4: ACTUALIZAR LOTE (PEPS)
┌─────────────────────────────────────────────────────────┐
│ TABLA: lotes (ACTUALIZACIÓN)                            │
├─────────────────────────────────────────────────────────┤
│ codigo_lote         │ LOTE-202601-001                   │
│ cantidad_inicial    │ 50 (sin cambio - historial)       │
│ cantidad_disponible │ 50 → 40 litros ✅ (PEPS)          │
│ fecha_salida        │ 2026-01-12 11:45:00               │
└─────────────────────────────────────────────────────────┘

PASO 5: CAMBIAR ESTADO REQUISICIÓN
┌─────────────────────────────────────────────────────────┐
│ TABLA: requisiciones (ACTUALIZACIÓN)                    │
├─────────────────────────────────────────────────────────┤
│ estado              │ "Aprobada" → "Entregada" ✅       │
│ almacen_id          │ NULL → 3 (Francisco)              │
│ fecha_entrega       │ NULL → 2026-01-12 11:45:00        │
└─────────────────────────────────────────────────────────┘

PASO 6: REGISTRAR CAMBIO EN HISTORIAL
┌─────────────────────────────────────────────────────────┐
│ TABLA: requisiciones_estados (NUEVA FILA)              │
├─────────────────────────────────────────────────────────┤
│ requisicion_id      │ 85                                │
│ estado_anterior      │ "Aprobada"                        │
│ estado_nuevo         │ "Entregada"                       │
│ usuario_id           │ 3 (Francisco)                     │
│ comentarios          │ "Productos entregados..."         │
│ fecha               │ 2026-01-12 11:45:00               │
└─────────────────────────────────────────────────────────┘

COMMIT ATÓMICO: TODAS LAS TABLAS SE GUARDAN JUNTAS ✅

█████████████████████████████████████████████████████████
FIN DE TRANSACCIÓN: TODO GUARDADO O NADA (no hay punto medio)
█████████████████████████████████████████████████████████

RESPUESTA (200):
{
  "mensaje": "Productos entregados y stock actualizado"
}

ESTADO FINAL DE INVENTARIO:
├── stock_actual: 40 litros (era 50, ahora -10) ✅
├── costo_unitario: $100.00
├── valor_inventario: $4,000.00 (era $5,000)
└── Movimientos registrados: 1 (SALIDA)
```

---

### **VERIFICACIÓN CONTABLE DESPUÉS DE ENTREGA**

```
ANTES DE ENTREGA:
┌────────────────────────────────────────┐
│ PRODUCTO: ACEITE MINERAL (ID: 5)       │
├────────────────────────────────────────┤
│ stock_actual:     50 unidades          │
│ costo_unitario:   $100.00              │
│ Valor total:      $5,000.00            │
│                                        │
│ KARDEX:                                │
│ Movimientos:      0 registros          │
│ Último registro:  (ninguno)            │
└────────────────────────────────────────┘

OPERACIÓN: Entrega de 10 unidades REQ-120126-008
├── usuario: Francisco (Almacén)
├── lote: LOTE-202601-001 (PEPS)
└── fecha: 2026-01-12 11:45:00

DESPUÉS DE ENTREGA:
┌────────────────────────────────────────┐
│ PRODUCTO: ACEITE MINERAL (ID: 5)       │
├────────────────────────────────────────┤
│ stock_actual:     40 unidades          │
│ costo_unitario:   $100.00              │
│ Valor total:      $4,000.00            │
│                                        │
│ KARDEX:                                │
│ ├─ ENTRADA: 2026-01-05 / +100 / @$100 │
│ └─ SALIDA:  2026-01-12 / -10  / @$100 │
│            ▲ NUEVA FILA REGISTRADA    │
│                                        │
│ COSTO DE ENTREGA: $1,000.00            │
│ (10 litros × $100.00)                  │
└────────────────────────────────────────┘

REQUISICIÓN 85:
├── estado: "Entregada" ✓
├── cantidad_solicitada: 10
├── cantidad_entregada: 10 ✓ (100% entregado)
├── lote_usado: LOTE-202601-001
└── fecha_entrega: 2026-01-12 11:45:00

TRAZABILIDAD COMPLETA:
┌────────────────────────────────────────────────────────────┐
│ requisicion_id: 85 (REQ-120126-008)                        │
├────────────────────────────────────────────────────────────┤
│ → producto_id: 5 (ACEITE MINERAL)                          │
│ → cantidad: 10 litros                                      │
│ → costo_unitario: $100.00                                  │
│ → movimiento_id: (linked in movimientos_inventario)        │
│ → lote_id: 1 (LOTE-202601-001)                             │
│ → usuario_id: 3 (Francisco)                                │
│ → timestamp: 2026-01-12 11:45:00                           │
└────────────────────────────────────────────────────────────┘
```

---

### **FASE 5: RECEPCIÓN (Estado: COMPLETADA)**

```
ACCIÓN: Patricia (Solicitante) confirma que recibió

ENDPOINT: POST /api/requisiciones/requisiciones/85/recibir
BODY: {}

VALIDACIONES:
├── ¿Requisición 85 existe? SÍ ✓
├── ¿Estado es "Entregada"? SÍ ✓
└── ¿Usuario es solicitante O admin? SÍ ✓

ACTUALIZACIÓN EN BD:
┌─────────────────────────────────────────────────────────┐
│ TABLA: requisiciones (ACTUALIZACIÓN)                    │
├─────────────────────────────────────────────────────────┤
│ estado              │ "Entregada" → "Completada" ✅     │
│ stock_actual        │ 40 (SIN CAMBIO - ya descontó)     │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│ TABLA: requisiciones_estados (NUEVA FILA)              │
├─────────────────────────────────────────────────────────┤
│ estado_anterior      │ "Entregada"                       │
│ estado_nuevo         │ "Completada"                      │
│ usuario_id           │ 2 (Patricia)                      │
│ fecha               │ 2026-01-12 12:00:00               │
└─────────────────────────────────────────────────────────┘

ESTADO FINAL DE INVENTARIO:
├── stock_actual: 40 litros ← SIN CAMBIO (ya descontó en fase 4)
├── Movimientos: 1 (SALIDA) ← REGISTRADO EN FASE 4

⚠️ IMPORTANTE: El stock NO cambia en esta fase.
   La entrega ya se contabilizó en la FASE 4.
   Esta es solo una CONFIRMACIÓN.
```

---

## 💼 VALIDACIÓN CONTABLE Y FINANCIERA

### **FÓRMULA 1: COSTO TOTAL DEL PRODUCTO EN INVENTARIO**

```
Valor Total = stock_actual × costo_unitario

ANTES:  50 × $100.00 = $5,000.00 ✓
DESPUÉS: 40 × $100.00 = $4,000.00 ✓

DIFERENCIA: $5,000.00 - $4,000.00 = $1,000.00
            = Costo de la entrega (10 × $100) ✓
```

---

### **FÓRMULA 2: COSTO DE ENTREGA (Costo de Venta / Costo de Servicio)**

```
Costo de Entrega = Cantidad Entregada × Costo Unitario (del lote PEPS)

CÁLCULO:
├── Cantidad: 10 litros
├── Costo unitario PEPS: $100.00 (de LOTE-202601-001)
└── Total: 10 × $100.00 = $1,000.00 ✅

REGISTRO EN:
├── MovimientoInventario.costo_unitario = $100.00
├── MovimientoInventario.cantidad = 10
└── OBSERVACIÓN: Se puede multiplicar para obtener costo total
```

---

### **FÓRMULA 3: ACTUALIZACIÓN DE COSTO PROMEDIO (PMP)**

```
Si hubiera otra entrada después de esta entrega:

NUEVA ENTRADA: 50 unidades @ $110.00

Costo Promedio Nuevo = (stock_actual × costo_anterior + entrada × costo_entrada) 
                        / (stock_actual + entrada)

                      = (40 × $100.00 + 50 × $110.00) 
                        / (40 + 50)
                      
                      = ($4,000 + $5,500) / 90
                      
                      = $9,500 / 90
                      
                      = $105.56 por unidad

Stock final sería: 90 unidades @ $105.56 = $9,500.00 ✓
```

---

### **FÓRMULA 4: MÉTODO PEPS - ORDEN DE CONSUMO**

```
LOTES DEL PRODUCTO:
├── LOTE-202601-001: 50 unidades @ $100.00 (entrada: 2026-01-05)
├── LOTE-202602-001: 30 unidades @ $110.00 (entrada: 2026-01-10)
└── Total: 80 unidades

PRIMERA SALIDA: 10 unidades
├── Consumir: LOTE-202601-001 (el más antiguo)
├── Costo: 10 × $100.00 = $1,000.00
└── LOTE-202601-001 queda: 40 unidades

SEGUNDA SALIDA (si fuera): 50 unidades
├── Consumir resto de LOTE-202601-001: 40 unidades @ $100.00 = $4,000.00
├── Consumir de LOTE-202602-001: 10 unidades @ $110.00 = $1,100.00
├── Total: $5,100.00
└── LOTE-202602-001 queda: 20 unidades

✅ PEPS garantiza que los productos más antiguos se usan primero
```

---

## 📈 IMPACTO EN ESTADOS FINANCIEROS

### **EJEMPLO: Requisición REQ-120126-008 de Patricia**

#### **Balance Inicial (Antes de Entrega)**
```
ACTIVOS:
├── Inventario (Productos)
│   └── ACEITE MINERAL: 50 × $100.00 = $5,000.00
├── Efectivo: $50,000.00
└── Otros: $20,000.00
        ─────────────
TOTAL ACTIVOS: $75,000.00

PASIVOS: $25,000.00
PATRIMONIO: $50,000.00
```

#### **Movimiento: Entrega de Requisición (10 litros)**
```
┌──────────────────────────────────────────┐
│ IMPACTO CONTABLE DE LA ENTREGA           │
├──────────────────────────────────────────┤
│                                          │
│ DESCUENTO DE ACTIVO:                     │
│ Inventario (Activos)    -$1,000.00       │
│                                          │
│ COSTO INCURRIDO:                         │
│ Costo de Entrega        +$1,000.00       │
│                                          │
│ Resultado Neto:         $0.00            │
│ (Es un movimiento interno de recursos)   │
│                                          │
└──────────────────────────────────────────┘

En este sistema de Requisiciones INTERNAS:
- No hay ingreso (es consumo interno)
- No hay ganancia ni pérdida
- Solo es reclasificación de activos
- El costo se registra para auditoría y control
```

#### **Balance Posterior (Después de Entrega)**
```
ACTIVOS:
├── Inventario (Productos)
│   └── ACEITE MINERAL: 40 × $100.00 = $4,000.00 ← DESCUENTO
├── Efectivo: $50,000.00
└── Otros: $20,000.00
        ─────────────
TOTAL ACTIVOS: $74,000.00 ← DISMINUYÓ $1,000

PASIVOS: $25,000.00
PATRIMONIO: $49,000.00 ← DISMINUYÓ $1,000 (por consumo)

KARDEX REGISTRA:
├── Salida: 10 unidades @ $100.00 = $1,000.00
├── Referencia: REQ-120126-008 (Patricia)
├── Lote usado: LOTE-202601-001 (PEPS)
└── Usuario: Francisco (Almacén)
```

---

## 🔐 AUDITORÍA DE INTEGRIDAD

### **CONSISTENCIA: ¿El stock siempre coincide?**

```
VALIDACIÓN 1: stock_actual debe coincidir con KARDEX

Fórmula:
stock_actual = stock_inicial + Σ(ENTRADAS) - Σ(SALIDAS)

ANTES:
├── Stock inicial: 50
├── Entradas: 0
├── Salidas: 0
└── stock_actual: 50 ✓ Coincide

DESPUÉS DE ENTREGA:
├── Stock inicial: 50
├── Entradas: 0
├── Salidas: 10 (REQ-120126-008)
└── stock_actual: 40 ✓ Coincide

VALIDACIÓN 2: ¿Cada salida está vinculada a una requisición?

MovimientoInventario WHERE tipo='SALIDA':
├── referencia_tipo: "requisicion"
├── referencia_id: 85
└── cantidad: 10 ✓ Trazable

VALIDACIÓN 3: ¿Cada requisición entregada está en KARDEX?

Requisicion WHERE estado='Entregada':
├── id: 85
├── numero: REQ-120126-008
└── ¿Existe en MovimientoInventario? SÍ ✓

✅ CONCLUSIÓN: La integridad es perfecta
```

---

## 📊 TABLA COMPARATIVA: ESTADOS Y CAMBIOS

| Estadio | Requisición | Detalle | Producto | Movimiento | Lote |
|---------|:---:|:---:|:---:|:---:|:---:|
| **Creación** | INSERT | INSERT | --- | --- | --- |
| **Validación** | UPDATE estado | --- | --- | --- | --- |
| **Aprobación** | UPDATE estado | --- | --- | --- | --- |
| **Entrega** 🔴 | UPDATE estado | UPDATE cantidad_entregada | UPDATE stock | INSERT | UPDATE disponible |
| **Recepción** | UPDATE estado | --- | --- | --- | --- |

---

## ✅ CONCLUSIONES FINALES

### **1. DESCUENTO OCURRE UNA SOLA VEZ**
- ✅ En la FASE 4 (Entrega)
- ❌ NO en Creación, Validación, Aprobación ni Recepción
- ✅ Registrado en MovimientoInventario (tipo=SALIDA)

### **2. VINCULACIÓN ES COMPLETA**
- ✅ Requisición → Detalle → Producto
- ✅ Producto → MovimientoInventario (Kardex)
- ✅ MovimientoInventario → Lote (PEPS)
- ✅ Todo rastreable con IDs y timestamps

### **3. CONTABILIDAD ES CORRECTA**
- ✅ Costo unitario se registra
- ✅ Cantidad se valida antes de descontar
- ✅ Método PEPS implementado
- ✅ Costo promedio ponderado disponible

### **4. TRANSACCIONES SON ATÓMICAS**
- ✅ Todo se guarda junto o nada
- ✅ Rollback automático en errores
- ✅ No hay estado inconsistente posible

### **5. AUDITORÍA ES EXHAUSTIVA**
- ✅ Quién hizo (usuario_id)
- ✅ Qué hizo (tipo de movimiento)
- ✅ Cuándo (timestamp)
- ✅ Por qué (referencia a requisición)
- ✅ Historial completo (requisiciones_estados)

---

**FIN DE VINCULACIÓN INVENTARIO-REQUISICIONES** ✅
