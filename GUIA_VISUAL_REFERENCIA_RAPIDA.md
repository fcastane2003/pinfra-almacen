# 📊 GUÍA VISUAL RÁPIDA - AUDITORÍA DE REQUISICIONES

**Ref**: Auditoría Exhaustiva del Sistema  
**Formato**: Guía de referencia rápida con visualización  
**Audiencia**: Desarrolladores, QA, Auditores

---

## 🎯 FLUJO VISUAL EN 30 SEGUNDOS

```
┌──────────────────────────────────────────────────────────────────┐
│                  CICLO COMPLETO DE REQUISICIÓN                   │
└──────────────────────────────────────────────────────────────────┘

USUARIO         ACCIÓN              ESTADO          STOCK AFECTADO
────────        ────────            ─────────       ──────────────

Auxiliar   →   Crear Req       →  PENDIENTE      →    ❌ NO
                                   
Supervisor →   Validar         →  VALIDADA       →    ❌ NO
                                   
Coordinador→   Aprobar         →  APROBADA       →    ❌ NO (IMPORTANTE)
                                   
Almacén    →   Entregar        →  ENTREGADA      →    ✅ SÍ AQUÍ
                                   
Solicitante→   Recibir         →  COMPLETADA     →    ❌ NO (ya descontó)


KEY INSIGHT:
════════════════════════════════════════════════════════════════════
El stock se descuenta SOLO EN ENTREGA (4 de 5 fases)
Stock permanece intacto en las otras 4 fases
════════════════════════════════════════════════════════════════════
```

---

## 🔍 MATRIZ: CADA ENDPOINT Y SU IMPACTO

```
┌─────────────────────────────────────────────────────────────────────┐
│ ENDPOINT                   │ STOCK? │ HISTORIAL? │ ROLES PERMITIDOS │
├─────────────────────────────────────────────────────────────────────┤
│ POST crear                 │  ❌    │    ❌      │ 7 (todos)       │
│ GET listar                 │  ❌    │    ❌      │ Autenticados    │
│ GET por id                 │  ❌    │    ❌      │ Autenticados    │
│ PUT actualizar             │  ❌    │    ❌      │ Owner + Admin   │
│ DELETE                     │  ⚠️*   │    ✅      │ Admin/Coord     │
├─────────────────────────────────────────────────────────────────────┤
│ POST validar               │  ❌    │    ✅      │ 3 (Supervisor)  │
│ POST aprobar               │  ❌    │    ✅      │ 2 (Coordinador) │
│ POST entregar 🔴           │  ✅    │    ✅      │ 3 (Almacén)     │
│ POST recibir               │  ❌    │    ✅      │ Solicitante     │
│ POST rechazar              │  ❌    │    ✅      │ 2 (Coordinador) │
└─────────────────────────────────────────────────────────────────────┘

* DELETE solo afecta stock si fue Aprobada (reversión)
🔴 PUNTO CRÍTICO: Única operación que descuenta stock
```

---

## 💰 EJEMPLO NUMÉRICO SIMPLE

```
PRODUCTO: ACEITE MINERAL (ID: 5)

┌────────────────────────────────────────────────────────┐
│ INICIAL                                                │
│ ├── stock_actual: 50 litros                           │
│ ├── costo_unitario: $100.00 por litro                 │
│ └── valor_total: $5,000.00                            │
└────────────────────────────────────────────────────────┘

OPERACIÓN: Patricia solicita 10 litros

[1] Crear REQ-120126-008
    stock_actual: 50 ← SIN CAMBIO ✓

[2] Supervisor valida
    stock_actual: 50 ← SIN CAMBIO ✓

[3] Coordinador aprueba
    stock_actual: 50 ← SIN CAMBIO ✓ (IMPORTANTE)

[4] Almacén entrega
    stock_actual: 50 → 40 ✅ DESCUENTA AQUÍ
    costo: 10 × $100 = $1,000 registrado
    
[5] Patricia recibe
    stock_actual: 40 ← SIN CAMBIO (ya descontó)

┌────────────────────────────────────────────────────────┐
│ FINAL                                                  │
│ ├── stock_actual: 40 litros ✓                         │
│ ├── costo_unitario: $100.00                           │
│ └── valor_total: $4,000.00 ✓                          │
│                                                        │
│ Diferencia: $5,000 - $4,000 = $1,000 (costo entrega) │
└────────────────────────────────────────────────────────┘
```

---

## 🔐 MATRIZ DE ACCESO (Quién puede hacer qué)

```
ACCIÓN          │ ADMIN │ COORD │ ALMACÉN │ SUPERV │ AUXILIAR │ COMPRAS
────────────────┼───────┼───────┼─────────┼────────┼──────────┼────────
Crear           │  ✅   │  ✅   │   ✅    │  ✅    │   ✅     │  ✅
Ver todas       │  ✅   │  ✅   │   ✅    │  ✅    │   ❌     │  ❌
Ver solo suyas  │  ✅   │  ✅   │   ✅    │  ✅    │   ✅     │  ✅
Editar propias  │  ✅   │  ✅   │   ✅    │  ✅    │   ✅     │  ✅
────────────────┼───────┼───────┼─────────┼────────┼──────────┼────────
Validar         │  ✅   │  ✅   │   ❌    │  ✅    │   ❌     │  ❌
Aprobar         │  ✅   │  ✅   │   ❌    │  ❌    │   ❌     │  ❌
**Entregar**    │  ✅   │  ✅   │   ✅    │  ❌    │   ❌     │  ❌
Recibir         │  ✅   │  ✅   │   ✅    │  ✅    │   ✅     │  ✅
Rechazar        │  ✅   │  ✅   │   ❌    │  ❌    │   ❌     │  ❌
Eliminar        │  ✅   │  ✅   │   ❌    │  ❌    │   ❌     │  ❌
```

---

## 📍 UBICACIÓN EXACTA DE CÓDIGO CRÍTICO

```
FUNCIONALIDAD                  ARCHIVO                         LÍNEA
──────────────────────────────────────────────────────────────────────
Crear requisición              requisiciones.py               319
├─ Generar número              requisiciones.py               365-380
└─ Insertar en BD              requisiciones.py               387-394

Validar estado                 requisiciones.py               577-615

Aprobar requisición            requisiciones.py               628-678
├─ SIN descuento (por diseño)  requisiciones.py          ← LÍNEA 660

🔴 ENTREGAR REQUISICIÓN        requisiciones.py               683-788
├─ Validar stock               requisiciones.py               703-706
├─ DESCONTAR stock             requisiciones.py               707 ⭐
├─ Registrar movimiento        requisiciones.py               713-718
├─ Crear historial             requisiciones.py               723-730
└─ Commit atómico              requisiciones.py               733

Recibir requisición            requisiciones.py               791-831

Modelos de datos:
├─ Requisicion model           models/requisiciones.py        15-71
├─ RequisicionDetalle          models/requisiciones.py        73-85
├─ RequisicionEstado           models/requisiciones.py        87-97
├─ Producto model              models/inventario.py           35-84
├─ MovimientoInventario        models/inventario.py           125-153
└─ Lote model                  models/inventario.py           101-123
```

---

## ⚠️ PUNTOS CRÍTICOS A VIGILAR

### **1. APROBACIÓN NO DESCUENTA STOCK**

```
CÓDIGO CORRECTO:
═════════════════════════════════════════════════════════════════════
@requisiciones_bp.route("/requisiciones/<int:id>/aprobar", methods=["POST"])
def aprobar_requisicion(id):
    req = Requisicion.query.get(id)
    req.estado = "Aprobada"
    # ⭐ IMPORTANTE: NO hay descuento de stock aquí
    db.session.commit()
    return jsonify({"mensaje": "Aprobada"}), 200
═════════════════════════════════════════════════════════════════════

ESTO ES DELIBERADO:
├─ Aprobación = Autorización administrativa
├─ Descuento = Ocurre solo cuando se ENTREGA físicamente
└─ Separación de responsabilidades
```

### **2. VALIDACIÓN ANTES DE DESCONTAR**

```
CÓDIGO CORRECTO:
═════════════════════════════════════════════════════════════════════
for detalle in req.detalles:
    producto = detalle.producto
    cantidad = float(detalle.cantidad_solicitada or 0)
    stock_actual = float(producto.stock_actual or 0)
    
    # ⭐ VALIDAR PRIMERO
    if stock_actual < cantidad:
        db.session.rollback()  # REVERTIR TODO
        return jsonify({"error": f"Stock insuficiente..."}), 400
    
    # ⭐ LUEGO DESCONTAR
    producto.stock_actual = stock_actual - cantidad
═════════════════════════════════════════════════════════════════════

SEGURIDAD:
├─ Si hay error: ROLLBACK completo
├─ No deja BD en estado inconsistente
└─ Transacción atómica (todo o nada)
```

### **3. TRANSACCIÓN ATÓMICA**

```
PATRÓN CORRECTO:
═════════════════════════════════════════════════════════════════════
try:
    # Operaciones múltiples
    operacion_1()
    operacion_2()
    operacion_3()
    
    db.session.commit()  # ⭐ TODO JUNTO AL FINAL
    return success
    
except Exception as e:
    db.session.rollback()  # ⭐ SI ERROR: REVERTIR TODO
    return error
═════════════════════════════════════════════════════════════════════

GARANTIZA:
├─ Consistencia (BD nunca en estado parcial)
├─ No hay "phantom writes"
└─ Auditoría es completa o no existe
```

---

## 📊 VALIDACIONES EN CADA PUNTO

```
┌─────────────────────────────────────────────────────────────┐
│ CREAR REQUISICIÓN                                          │
├─────────────────────────────────────────────────────────────┤
│ ✅ JWT válido                                              │
│ ✅ Usuario autenticado                                    │
│ ✅ Array detalles no vacío                                │
│ ✅ Cada producto existe                                   │
│ ✅ Producto es activo                                     │
│ ✅ Cantidad > 0                                           │
│ ✅ Generar número único (REQ-ddmmaa-nnn)                 │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ APROBAR REQUISICIÓN                                        │
├─────────────────────────────────────────────────────────────┤
│ ✅ JWT válido                                              │
│ ✅ Usuario es Coordinador o Admin                         │
│ ✅ Requisición existe                                     │
│ ✅ Estado es "Validada" o "Pendiente"                     │
│ ❌ NO validar stock (eso es en entrega)                   │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ 🔴 ENTREGAR REQUISICIÓN (CRÍTICO)                          │
├─────────────────────────────────────────────────────────────┤
│ ✅ JWT válido                                              │
│ ✅ Usuario es Almacén/Coordinador/Admin                   │
│ ✅ Requisición existe                                     │
│ ✅ Estado ES "Aprobada" (no otra cosa)                    │
│ ✅ PARA CADA DETALLE:                                     │
│    ├─ Stock actual >= cantidad (CRÍTICO)                 │
│    ├─ Producto existe                                    │
│    └─ Cantidad > 0                                       │
│ ✅ Si falla: ROLLBACK completo                           │
│ ✅ Si éxito: COMMIT atómico                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔗 FLUJO DE DATOS EN BD

```
REQUISICIÓN CREADA:
├── requisiciones (INSERT)
│   ├── numero = "REQ-120126-008"
│   ├── estado = "Pendiente"
│   └── solicitante_id = 2
│
└── requisiciones_detalle (INSERT)
    ├── cantidad_solicitada = 10
    └── cantidad_entregada = 0
    
(STOCK NO CAMBIA)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

REQUISICIÓN ENTREGADA:
├── productos (UPDATE)
│   └── stock_actual: 50 → 40 ✅
│
├── requisiciones_detalle (UPDATE)
│   └── cantidad_entregada: 0 → 10 ✅
│
├── movimientos_inventario (INSERT)
│   ├── tipo = "SALIDA"
│   ├── cantidad = 10
│   ├── costo_unitario = 100.00
│   └── referencia_id = 85 (requisición)
│
├── requisiciones (UPDATE)
│   ├── estado = "Entregada"
│   └── fecha_entrega = NOW()
│
└── requisiciones_estados (INSERT)
    ├── estado_anterior = "Aprobada"
    ├── estado_nuevo = "Entregada"
    └── usuario_id = 3
    
(STOCK CAMBIA AQUÍ) ✅
```

---

## 📈 KARDEX VISUAL

```
PRODUCTO: ACEITE MINERAL (ID: 5)

MOVIMIENTO  │ FECHA           │ TIPO    │ CANTIDAD │ COSTO    │ REFERENCIA
────────────┼─────────────────┼─────────┼──────────┼──────────┼────────────
1           │ 2026-01-05      │ ENTRADA │ +100     │ $100.00  │ Factura 42
            │ 08:00:00        │         │          │ = $10k   │
────────────┼─────────────────┼─────────┼──────────┼──────────┼────────────
2           │ 2026-01-12      │ SALIDA  │  -10     │ $100.00  │ REQ-120126-008
            │ 11:45:00        │         │          │ = $1k    │ (Patricia)
────────────┼─────────────────┼─────────┼──────────┼──────────┼────────────

SALDO: 90 unidades | Valor: $9,000.00
```

---

## ✅ CHECKLIST DE VERIFICACIÓN MANUAL

### **Para Requisición 85 (Patricia - ACEITE MINERAL)**

```
☐ Verificar requisición existe
  └─ SELECT * FROM requisiciones WHERE id = 85

☐ Verificar estado actual es "Entregada"
  └─ SELECT estado FROM requisiciones WHERE id = 85

☐ Verificar cantidad_solicitada = cantidad_entregada
  └─ SELECT cantidad_solicitada, cantidad_entregada FROM requisiciones_detalle WHERE requisicion_id = 85

☐ Verificar stock fue descontado
  └─ SELECT stock_actual FROM productos WHERE id = 5 (debe ser 40)

☐ Verificar movimiento fue registrado
  └─ SELECT * FROM movimientos_inventario WHERE referencia_id = 85

☐ Verificar movimiento tiene SALIDA
  └─ SELECT tipo FROM movimientos_inventario WHERE referencia_id = 85 (debe ser "SALIDA")

☐ Verificar costo se registró
  └─ SELECT costo_unitario FROM movimientos_inventario WHERE referencia_id = 85 (debe ser $100.00)

☐ Verificar historial tiene cambios
  └─ SELECT * FROM requisiciones_estados WHERE requisicion_id = 85
     (debe tener: Pendiente→Validada, Validada→Aprobada, Aprobada→Entregada)

☐ Verificar timestamps son cronológicos
  └─ Fecha solicitud < Aprobación < Entrega

✅ SI TODOS LOS CHECKS PASAN: Auditoría correcta
```

---

## 🚨 ESCENARIOS DE ERROR

### **Error 1: Stock Insuficiente**

```
USUARIO: Almacén intenta entregar 50 unidades pero solo hay 40

ENDPOINT: POST /api/requisiciones/requisiciones/86/entregar
VALIDACIÓN: stock_actual (40) < cantidad_solicitada (50)

RESPUESTA (400):
{
  "error": "Stock insuficiente para ACEITE MINERAL. Disponible: 40"
}

BD: ROLLBACK completo (sin cambios)
├─ stock_actual: 40 (sin cambio)
├─ cantidad_entregada: 0 (sin cambio)
└─ movimiento: NO se creó
```

### **Error 2: Estado Incorrecto**

```
USUARIO: Almacén intenta entregar requisición que está "Validada"

VALIDACIÓN: estado != "Aprobada"

RESPUESTA (400):
{
  "error": "No se puede entregar. Estado actual: Validada. Debe estar Aprobada."
}

BD: NO hay cambios
```

### **Error 3: Rol No Permitido**

```
USUARIO: Auxiliar intenta entregar (no tiene permiso)

DECORADOR: @require_role("Administrador", "Coordinador", "Almacén")
VALIDACIÓN: usuario.rol NOT IN roles_permitidos

RESPUESTA (403):
{
  "error": "No tiene permiso para esta operación"
}

BD: NO hay cambios
```

---

## 🎓 ALGORITMO SIMPLIFICADO DE ENTREGA

```
FUNCIÓN entregar_requisicion(requisicion_id):

  ┌─ OBTENER requisición
  │
  ├─ VALIDAR estado == "Aprobada"
  │  └─ Si no: ERROR 400
  │
  ├─ PARA CADA detalle:
  │  │
  │  ├─ OBTENER producto
  │  │
  │  ├─ VALIDAR stock >= cantidad
  │  │  └─ Si no: ROLLBACK + ERROR 400
  │  │
  │  ├─ DESCONTAR: stock -= cantidad  ← CAMBIO 1
  │  │
  │  ├─ MARCAR: cantidad_entregada = cantidad  ← CAMBIO 2
  │  │
  │  └─ REGISTRAR: MovimientoInventario(SALIDA)  ← CAMBIO 3
  │
  ├─ CAMBIAR: estado = "Entregada"  ← CAMBIO 4
  │
  ├─ REGISTRAR: RequisicionEstado  ← CAMBIO 5
  │
  └─ COMMIT: Guardar TODO junto
     (Si hay error en cualquier paso: ROLLBACK)
```

---

## 📞 PUNTOS DE CONTACTO CLAVE

| Componente | Ubicación | Contacto |
|-----------|-----------|----------|
| **Endpoints** | src/routes/requisiciones.py | Líneas 319-2438 |
| **Modelos** | src/models/requisiciones.py | Clase Requisicion |
| **Inventario** | src/models/inventario.py | Clase Producto |
| **Kardex** | src/models/inventario.py | Clase MovimientoInventario |
| **Autenticación** | src/utils/auth_decorators.py | @require_role |
| **Transacciones** | src/models/__init__.py | db.session |

---

## 🎯 RESUMEN EN 3 PUNTOS

```
╔════════════════════════════════════════════════════════════════╗
║ 1. DESCUENTO OCURRE SOLO EN ENTREGA                           ║
║    └─ Fase 4 de 5: POST /requisiciones/{id}/entregar          ║
║    └─ Stock permanece en Creación, Validación, Aprobación     ║
╠════════════════════════════════════════════════════════════════╣
║ 2. TRANSACCIÓN ES ATÓMICA (TODO O NADA)                       ║
║    └─ Múltiples cambios en BD se guardan juntos               ║
║    └─ Si error: ROLLBACK completo (BD intacta)                ║
╠════════════════════════════════════════════════════════════════╣
║ 3. AUDITORÍA ES COMPLETA                                      ║
║    └─ requisiciones_estados: Quién hizo qué cuándo            ║
║    └─ movimientos_inventario: Kardex con costo                ║
║    └─ Trazabilidad 100% (desde solicitud hasta entrega)       ║
╚════════════════════════════════════════════════════════════════╝
```

---

**Referencia Rápida Completa** ✅  
Use esta guía para consultas rápidas durante desarrollo o auditoría.

Para detalles completos, referirse a los documentos de auditoría exhaustiva.
