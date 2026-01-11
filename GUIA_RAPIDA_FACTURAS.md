# GUÍA RÁPIDA: CÓMO USAR EL NUEVO FLUJO DE FACTURAS

## En 5 Pasos Simples

### PASO 1: Abrir Factura
```
1. Ve a Módulo → COMPRAS → Pestaña FACTURAS
2. Haz clic en 📋 VER DETALLES de una factura
3. Se abre la modal con toda la información
```

### PASO 2: Ver Sección de Recepción
```
La modal muestra una sección NARANJA:
"📦 RECEPCIÓN DE PRODUCTOS"

Contiene una tabla con todos los productos:
┌──────────────┬───────────┬──────────┐
│ Producto     │ Cantidad  │ Estado   │
├──────────────┼───────────┼──────────┤
│ Tornillo     │    100    │ Selector │
│ Tuerca       │     50    │ Selector │
│ Arandela     │    200    │ Selector │
└──────────────┴───────────┴──────────┘
```

### PASO 3: Marcar Cada Producto
```
Para CADA producto, haz clic en el selector:

┌─ ¿Llegó correctamente?
│  └─ SÍ → Selecciona: ✓ RECIBIDO
│
├─ ¿Llegó pero falta algo?
│  └─ PARCIAL → Selecciona: ⚠ PARCIAL
│     └─ Escribe en observaciones qué faltó
│
└─ ¿No llegó?
   └─ NO → Selecciona: ✗ PENDIENTE
      └─ Escribe en observaciones por qué
```

### PASO 4: Validar Recepción (Opcional)
```
Haz clic en botón GRIS:
[Validar Recepción]

Sistema verificará:
✓ Todos los productos están marcados
✓ Si OK → Mensaje verde
✗ Si NO OK → Muestra cuáles faltan
```

### PASO 5: Completar Factura
```
Haz clic en botón VERDE:
[Completar Factura]

Sistema automáticamente:
✓ Verifica que TODO esté marcado
✓ Actualiza el inventario
✓ Productos RECIBIDO/PARCIAL → Se agregan al stock
✓ Productos PENDIENTE → Se registran pero NO afectan stock
✓ Muestra resumen de cambios
```

---

## Ejemplos Prácticos

### Ejemplo 1: Todo Llegó Bien
```
📋 Factura #FAC-2026-001
├─ Tornillo (100 ud) → RECIBIDO ✓
├─ Tuerca (50 ud) → RECIBIDO ✓
└─ Arandela (200 ud) → RECIBIDO ✓

Resultado:
Stock Anterior:  Tornillo: 50,  Tuerca: 30,  Arandela: 100
Stock Nuevo:     Tornillo: 150, Tuerca: 80,  Arandela: 300
Inventario ACTUALIZADO ✓
```

### Ejemplo 2: Llegada Incompleta
```
📋 Factura #FAC-2026-002
├─ Tornillo (100 ud) → RECIBIDO ✓
├─ Tuerca (50 ud) → PARCIAL ⚠ (obs: "Faltó 2")
└─ Arandela (200 ud) → PENDIENTE ✗ (obs: "Aún no entrega")

Resultado:
Stock Anterior:  Tornillo: 50,  Tuerca: 30,  Arandela: 100
Stock Nuevo:     Tornillo: 150, Tuerca: 80,  Arandela: 100
Cambios:
  ✓ Tornillo: +100
  ✓ Tuerca: +50 (se registra obs: "Faltó 2")
  ✗ Arandela: +0 (se registra obs: "Aún no entrega")
```

### Ejemplo 3: Nada Llegó
```
📋 Factura #FAC-2026-003
├─ Tornillo (100 ud) → PENDIENTE ✗
├─ Tuerca (50 ud) → PENDIENTE ✗
└─ Arandela (200 ud) → PENDIENTE ✗

Resultado:
Stock Anterior:  Tornillo: 50,  Tuerca: 30,  Arandela: 100
Stock Nuevo:     Tornillo: 50,  Tuerca: 30,  Arandela: 100
Cambios: NINGUNO (nada llegó)
Nota: Se registran como PENDIENTES para seguimiento
```

---

## Palabras Clave

### ✓ RECIBIDO
**Significa**: Llegó completamente, conforme al pedido
**Efecto**: Se agrega al inventario
**Cuándo usarlo**: Cuando todo está bien

### ⚠ PARCIAL
**Significa**: Llegó algo, pero no todo / llegó con defectos menores
**Efecto**: Se agrega al inventario (con cantidad solicitada)
**Cuándo usarlo**: Cuando falta poco o hay problemas menores
**Importante**: Describe qué faltó en las observaciones

### ✗ PENDIENTE
**Significa**: No llegó / se espera en siguiente entrega
**Efecto**: NO se agrega al inventario
**Cuándo usarlo**: Cuando no hay nada que registrar aún
**Importante**: Anota cuándo se espera que llegue

---

## Preguntas Frecuentes

### ¿Qué pasa si me equivoco al marcar?
```
Puedes cambiar el estado cuantas veces quieras
MIENTRAS la factura esté en estado BORRADOR.
Simplemente selecciona otro estado del dropdown.
```

### ¿Qué pasa después de completar?
```
La factura pasa a COMPLETADA.
El inventario ya fue actualizado.
Ya no puedes editar.
Se muestra un resumen de los cambios.
```

### ¿Puedo deshacer una factura completada?
```
SÍ. Haz clic en botón "ANULAR FACTURA".
Esto revierte TODOS los cambios de inventario.
Se registra como "Anulada" en el sistema.
```

### ¿Qué pasa si tengo items PENDIENTES?
```
El inventario NO se actualiza con esos items.
Quedan documentados para seguimiento.
Puedes crear una nueva factura cuando lleguen.
O marcarlos directamente como recibidos si llegan después.
```

### ¿Se ve afectado el reporte de inventario?
```
SÍ. El inventario se actualiza en tiempo real.
Los PENDIENTES no aparecen en el stock.
Puedes generar un reporte de "Recepciones Pendientes".
```

### ¿Quién puede completar facturas?
```
Cualquier usuario con rol: Almacenero, Supervisor, Admin.
Se registra quién completó cada factura.
Se audita fecha y hora del cambio.
```

---

## Flujo Paso a Paso Visual

```
PASO 1: ABRIR FACTURA
    ↓
    [Click en VER DETALLES]
    ↓
PASO 2: VER SECCIÓN NARANJA "RECEPCIÓN"
    ↓
    [Ves tabla con productos]
    ↓
PASO 3: MARCAR CADA PRODUCTO
    ↓
    [Click en dropdown → Selecciona estado]
    [Agrega observación si es necesario]
    ↓ (REPITE para cada producto)
    ↓
PASO 4: VALIDAR (OPCIONAL)
    ↓
    [Click en "Validar Recepción"]
    [Verifica que todos estén marcados]
    ↓
PASO 5: COMPLETAR
    ↓
    [Click en "Completar Factura"]
    [Sistema procesa inventario]
    [Muestra resumen de cambios]
    ↓
FIN: Factura COMPLETADA, Inventario ACTUALIZADO
```

---

## Troubleshooting

### Problema: No veo la sección de Recepción
```
SOLUCIÓN:
- Verifica que la factura esté en estado BORRADOR
- Si está COMPLETADA, no aparece (ya fue procesada)
- Recarga la página (F5)
```

### Problema: No puedo marcar items
```
SOLUCIÓN:
- Verifica que la factura esté en BORRADOR
- Verifica que tengas permiso de edición
- Intenta cambiar el estado del dropdown
```

### Problema: Dice "Items sin marcar" al completar
```
SOLUCIÓN:
- Regresa a la tabla de recepción
- Busca los items que dicen "-- Seleccionar --"
- Marca cada uno (incluso si es PENDIENTE)
- Intenta completar de nuevo
```

### Problema: El inventario no actualizó
```
SOLUCIÓN:
- Verifica que la factura esté COMPLETADA
- Abre el módulo de INVENTARIO para confirmar
- Recarga la página para ver cambios
- Revisa si los items fueron marcados como PENDIENTES
```

### Problema: Completé pero veo un error
```
SOLUCIÓN:
- Anota el mensaje de error exacto
- Verifica que todos los productos existan
- Verifica que todos los items estén marcados
- Intenta nuevamente
- Si persiste, contacta al Administrador
```

---

## Tips y Trucos

✨ **TIP 1**: Agrega observaciones siempre
```
Incluso si está RECIBIDO, escribe "Conforme"
Ayuda en auditoría y seguimiento
```

✨ **TIP 2**: Usa PARCIAL para casos especiales
```
Ejemplo: "Llegaron 99 de 100 (1 dañado)"
Sistema registra 100 pero documenta el daño
```

✨ **TIP 3**: Documenta bien los PENDIENTES
```
Escribe CUÁNDO se espera que llegue
Ayuda a seguimiento con proveedor
```

✨ **TIP 4**: Valida antes de completar
```
Usa el botón "Validar Recepción" primero
Evita errores al completar
```

✨ **TIP 5**: Revisa el resumen después
```
Lee los cambios mostrados al completar
Confirma que todo es correcto
```

---

## Resumen Final

| Acción | Atajo | Resultado |
|--------|-------|-----------|
| Abrir factura | Click VER DETALLES | Ves detalles + Recepción |
| Marcar Recibido | Dropdown → ✓ Recibido | +cantidad al stock |
| Marcar Parcial | Dropdown → ⚠ Parcial | +cantidad al stock |
| Marcar Pendiente | Dropdown → ✗ Pendiente | 0 al stock (registrado) |
| Validar | Click [Validar] | Verifica que todo esté marcado |
| Completar | Click [Completar] | Procesa y cierra factura |
| Anular | Click [Anular] | Revierte todos los cambios |

---

¡Listo! Ya sabes cómo usar el nuevo flujo de facturas. 

Si tienes dudas, consulta la **GUÍA COMPLETA** en `FLUJO_FACTURAS_CORREGIDO.md`
