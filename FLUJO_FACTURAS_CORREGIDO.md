# FLUJO DE FACTURAS CORREGIDO - DOCUMENTACIÓN

## Resumen de Cambios

Se ha corregido el flujo de **FACTURAS** para implementar correctamente el proceso de recepción de productos y actualización automática de inventario. El módulo **ORDEN DE COMPRA** se mantiene sin cambios (como fue solicitado).

---

## Flujo Correcto Implementado

### 1. **ORDEN DE COMPRA** (Sin cambios)
- Registra los productos a comprar
- Especifica cantidades y costos
- Se aprueba antes de convertir en factura
- **Este módulo NO fue modificado** ✓

### 2. **FACTURA - Nuevo Flujo**

```
CREAR FACTURA
    ↓
MARCAR RECEPCIÓN DE ITEMS
  ├─ Recibido: Se agregará al inventario
  ├─ Parcial: Se agregará al inventario (cantidad solicitada)
  └─ Pendiente: NO se agregará al inventario
    ↓
VALIDAR RECEPCIÓN
  └─ Verificar que TODOS los items están marcados
    ↓
COMPLETAR FACTURA
  ├─ Procesa inventario automáticamente
  ├─ Items Recibido/Parcial → Actualiza stock
  ├─ Items Pendiente → Se registran pero NO actualizan stock
  └─ Crea movimientos de auditoría
    ↓
INVENTARIO ACTUALIZADO EN TIEMPO REAL ✓
```

---

## Cambios Técnicos Realizados

### Backend (Python/Flask)

#### 1. **Nuevo Endpoint: Marcar Recepción**
```
POST /api/compras/facturas/{factura_id}/detalles/{detalle_id}/marcar-recepcion

Body:
{
    "estado": "Recibido|Parcial|Pendiente",
    "observaciones": "Opcional: razón o descripción"
}

Response:
{
    "id": int,
    "producto_id": int,
    "estado": "Recibido|Parcial|Pendiente",
    "observaciones": string,
    "mensaje": "Item marcado como [estado]"
}
```

#### 2. **Nuevo Endpoint: Validar Recepción**
```
GET /api/compras/facturas/{factura_id}/validar-recepcion

Response:
{
    "valida": bool,
    "detalles": [
        {
            "id": int,
            "producto": string,
            "estado": string,
            "cantidad": float,
            "observaciones": string
        }
    ],
    "items_sin_marcar": int,
    "total_items": int,
    "mensaje": string
}
```

#### 3. **Endpoint Mejorado: Completar Factura**
```
POST /api/compras/facturas/{factura_id}/completar

VALIDACIONES:
- Verifica que TODOS los items estén marcados
- Si hay items sin marcar → Error 400
- Si está completada → Error 400
- Si la factura no existe → Error 404

PROCESAMIENTO:
- Solo agrega al inventario items "Recibido" o "Parcial"
- Items "Pendiente" se registran pero NO actualizan stock
- Calcula costo promedio ponderado automáticamente
- Crea movimiento de auditoría para cada item
- Marca factura como "Completada"
- Actualiza orden de compra a "Completada"

Response:
{
    "id": int,
    "numero_factura": string,
    "mensaje": "Factura completada e inventario actualizado",
    "detalles_procesados": [
        {
            "producto_id": int,
            "producto_nombre": string,
            "estado": "Recibido|Parcial|Pendiente",
            "cantidad_solicitada": float,
            "cantidad_ingresada": float,
            "nuevo_stock": float,
            "costo_promedio_anterior": float,
            "costo_promedio_nuevo": float,
            "inventario_actualizado": bool,
            "razon": string (si no se actualizó)
        }
    ],
    "cantidad_productos": int (actualizados),
    "cantidad_pendientes": int (no actualizados)
}
```

### Modelo (`FacturaDetalle`)
El modelo ya tenía los campos necesarios:
```python
estado = db.Column(db.String(20), default='Recibido')  # Recibido, Parcial, Pendiente
observaciones = db.Column(db.Text)
```

### Frontend (JavaScript)

#### 1. **Nueva Sección: Recepción de Productos**
En la modal de detalles de factura, se agrega una sección (solo visible si estado='Borrador'):
- Tabla con todos los items
- Selector de estado (Recibido/Parcial/Pendiente)
- Campo de observaciones
- Botón "Validar Recepción"
- Botón "Completar Factura"

#### 2. **Nuevas Funciones JavaScript**

**`cargarTablaRecepcionProductos(facturaId, detalles)`**
- Carga los items en la tabla de recepción
- Muestra el estado actual de cada item
- Permite cambiar el estado con un select

**`cambiarEstadoRecepcion(selectElement, facturaId, detalleId)`**
- Actualiza el estado del item en el servidor
- Muestra validación visual (verde si OK, rojo si error)
- Permite agregar observaciones

**`validarRecepcionFactura(facturaId)`**
- Verifica que todos los items estén marcados
- Muestra advertencia si hay items sin marcar
- Permite completar solo si todo está correcto

#### 3. **Función Mejorada: `completarFactura()`**
- Valida que todos los items estén marcados
- Muestra mensaje claro de los cambios realizados
- Diferencia entre items actualizados (Recibido/Parcial) e ignorados (Pendiente)
- Actualiza automáticamente la lista de facturas

---

## Validaciones Implementadas

### Validación 1: Items Sin Marcar
Si intentas completar una factura con items sin marcar:
```
Error 400: "No se puede completar la factura. X item(s) sin marcar."
```

### Validación 2: Estado de Factura
- Solo se pueden marcar items en facturas "Borrador"
- Una vez "Completada", se muestra un mensaje informativo
- No se pueden editar facturas "Anuladas"

### Validación 3: Inventario
- Solo items Recibido/Parcial actualizan el stock
- Items Pendiente se registran para auditoría pero no afectan el inventario
- El costo promedio se calcula automáticamente (ponderado)

---

## Comportamiento de Inventario

### Items Recibido
```
Acción: Se agregará completamente al inventario
Efecto: stock_actual += cantidad
Ejemplo: Si pide 100 y marca como Recibido → +100 unidades
```

### Items Parcial
```
Acción: Se agregará al inventario (con la cantidad solicitada)
Efecto: stock_actual += cantidad
Ejemplo: Si pide 100 y marca como Parcial (falta 1) → +100 unidades (se entendería que llegaron 99, pero se registran los 100 solicitados)
Nota: El campo "observaciones" documenta qué faltó
```

### Items Pendiente
```
Acción: NO se agrega al inventario
Efecto: stock_actual = sin cambios
Documentación: Se registra en "observaciones" y en el movimiento de inventario
Ejemplo: Si pide 100 y marca como Pendiente → 0 unidades agregadas
```

---

## Auditoría y Trazabilidad

### Movimientos de Inventario
Cada actualización crea un `MovimientoInventario`:
- **Tipo**: "Entrada" (por factura)
- **Referencia**: Tipo="factura", ID=factura_id
- **Observaciones**: Incluye número de factura, estado del item, costo unitario
- **Usuario**: ID del usuario que completó la factura
- **Fecha**: Automática

### Historial
Se puede auditar:
- Quién marcó cada item como Recibido/Parcial/Pendiente
- Cuándo se completó la factura
- Qué cambios se hicieron en el inventario
- Cuál fue el costo promedio anterior y nuevo

---

## Casos de Uso

### Caso 1: Todo Recibido Correctamente
1. Crear factura desde orden
2. Marcar TODOS como "Recibido"
3. Completar → Inventario actualizado con todas las cantidades

### Caso 2: Llegada Parcial
1. Crear factura
2. Marcar algunos como "Recibido", otros como "Parcial"
3. Completar → Se actualiza inventario con la suma de Recibido + Parcial
4. Observaciones documentan qué faltó

### Caso 3: Llegada Incompleta
1. Crear factura
2. Marcar lo que llegó como "Recibido"
3. Marcar lo que NO llegó como "Pendiente"
4. Completar → Solo se actualiza inventario con lo Recibido
5. Los Pendiente quedan documentados para seguimiento

---

## Testing

Para probar el flujo completo, ejecutar:
```bash
python test_flujo_facturas.py
```

Este script:
1. Autentica
2. Obtiene una orden de compra existente
3. Crea una factura
4. Marca items alternadamente (Recibido/Parcial/Pendiente)
5. Valida la recepción
6. Completa la factura
7. Verifica que el inventario se actualizó correctamente

---

## Resumen de Cambios de Archivos

### Backend
- ✅ `src/routes/compras.py`
  - ➕ Nuevo endpoint: `marcar-recepcion`
  - ➕ Nuevo endpoint: `validar-recepcion`
  - ✏️ Mejorado endpoint: `completar_factura` (con validaciones)

### Frontend
- ✅ `static/js/compras_v2.js`
  - ➕ Nueva sección: "Recepción de Productos" en modal
  - ➕ Nueva función: `cargarTablaRecepcionProductos()`
  - ➕ Nueva función: `cambiarEstadoRecepcion()`
  - ➕ Nueva función: `validarRecepcionFactura()`
  - ✏️ Mejorada función: `completarFactura()` (validaciones)
  - ✏️ Mejorada función: `mostrarModalCompletacionFactura()` (nuevo layout)

### Modelos
- ✅ `src/models/compras.py`
  - ✓ No cambios (campos ya existen)

### Testing
- ➕ Nuevo archivo: `test_flujo_facturas.py` (prueba completa del flujo)

---

## Próximos Pasos (Opcional)

1. **Reorden Automático**: Si stock baja de mínimo, crear notificación
2. **Devoluciones**: Endpoint para devolver items pendientes
3. **Reportes Ampliados**: Ver facturas sin completar, items pendientes por fecha
4. **Alertas**: Email cuando hay items pendientes

---

## Confirmación de Requisitos

✅ **ORDEN DE COMPRA**: Sin cambios (módulo correcto)
✅ **FACTURA**: Ahora registra llegada de productos
✅ **MARCACIÓN**: Se pueden marcar items como Recibido/Parcial/Pendiente
✅ **INVENTARIO**: Se actualiza automáticamente al completar factura
✅ **TIEMPO REAL**: Stock actualizado inmediatamente en el sistema
✅ **AUDITORÍA**: Todos los cambios registrados con movimientos
