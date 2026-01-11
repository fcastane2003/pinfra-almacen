# 🚀 CÓMO VERIFICAR QUE TODO FUNCIONA

## Opción 1: Prueba Automática (Recomendada) - 2 minutos ⚡

### Paso 1: Asegurate que el servidor está corriendo
```powershell
# En PowerShell, dentro del directorio del proyecto:
python app.py
```

### Paso 2: En otra terminal, ejecuta el test
```powershell
python test_flujo_facturas.py
```

### Resultado Esperado
```
╔════════════════════════════════════════════════════════════════════╗
║            PRUEBA: FLUJO COMPLETO DE FACTURAS                      ║
╚════════════════════════════════════════════════════════════════════╝

======================================================================
PASO 1: AUTENTICACIÓN
======================================================================
✓ Token obtenido: eyJhbGciOiJIUzI1N...

======================================================================
PASO 2: OBTENER ORDEN DE COMPRA
======================================================================
✓ Orden obtenida: ORD-2024-001
  - ID: 5
  - Proveedor: Proveedor X
  - Total: $5000.00

[... más pasos ...]

======================================================================
✓ FLUJO COMPLETADO EXITOSAMENTE
======================================================================
✓ La factura ha sido completada y el inventario se actualizó correctamente
✓ Los items marcados como Recibido/Parcial se agregaron al stock
✓ Los items marcados como Pendiente NO se agregaron al stock
```

---

## Opción 2: Prueba Manual en la Interface Web - 10 minutos 👤

### Paso 1: Accede a la Aplicación
```
URL: http://localhost:5000
Usuario: admin
Contraseña: admin123
```

### Paso 2: Ve al Módulo de Compras
```
Sidebar → COMPRAS → Pestaña FACTURAS
```

### Paso 3: Abre una Factura Existente
```
En la tabla de facturas, haz clic en:
[VER DETALLES]
```

### Paso 4: Deberías Ver la Nueva Sección
```
┌─────────────────────────────────────────────────┐
│ 📦 RECEPCIÓN DE PRODUCTOS                       │
├─────────────────────────────────────────────────┤
│                                                 │
│ Tabla con productos:                            │
│ ┌────────────┬───────┬──────────┬────────────┐ │
│ │ Producto   │ Cant. │ Estado   │ Obs.       │ │
│ ├────────────┼───────┼──────────┼────────────┤ │
│ │ Tornillo   │ 100   │ ▼ Select │ [campo]    │ │
│ │ Tuerca     │ 50    │ ▼ Select │ [campo]    │ │
│ │ Arandela   │ 200   │ ▼ Select │ [campo]    │ │
│ └────────────┴───────┴──────────┴────────────┘ │
│                                                 │
│ [Validar Recepción] [Completar Factura]       │
│                                                 │
└─────────────────────────────────────────────────┘
```

### Paso 5: Marca Cada Producto
```
Para cada producto:
  1. Haz clic en el dropdown (▼ Select)
  2. Selecciona UNA opción:
     ✓ Recibido    (Llegó completo)
     ⚠ Parcial     (Llegó incompleto)
     ✗ Pendiente   (No llegó)
  3. Opcional: Agrega observaciones
```

### Paso 6: Valida (Opcional)
```
Haz clic en: [Validar Recepción]

Deberías ver:
- Si todo está bien → Verde ✓ "Todos los items marcados"
- Si falta algo → Rojo ✗ "X items sin marcar"
```

### Paso 7: Completa la Factura
```
Haz clic en: [Completar Factura]

Se abrirá una modal mostrando:
- ✓ Factura completada exitosamente
- Lista de productos PROCESADOS (con nuevo stock)
- Lista de productos PENDIENTES (si los hay)
- Cambios realizados
```

### Paso 8: Verifica Inventario
```
Ve a Módulo → INVENTARIO
Busca los productos que marcaste como RECIBIDO/PARCIAL
Deberían tener MAYOR cantidad en "Stock Disponible"

Ejemplo:
- Antes: Tornillo Stock: 50
- Después: Tornillo Stock: 150 (50 + 100)
```

---

## Verificación de Cambios en Código

### Backend - Nuevos Endpoints

#### 1. Verificar que marcar-recepcion existe
```powershell
# En PowerShell, usa Invoke-RestMethod para probar:
$token = "TU_TOKEN_AQUI"
$headers = @{
    "Authorization" = "Bearer $token"
    "Content-Type" = "application/json"
}

# Prueba el endpoint
Invoke-RestMethod -Uri "http://localhost:5000/api/compras/facturas/1/detalles/1/marcar-recepcion" `
    -Method POST `
    -Headers $headers `
    -Body '{"estado":"Recibido","observaciones":"Test"}' `
    -ContentType "application/json"
```

#### 2. Verificar que validar-recepcion existe
```powershell
Invoke-RestMethod -Uri "http://localhost:5000/api/compras/facturas/1/validar-recepcion" `
    -Headers $headers
```

### Frontend - Nuevas Funciones

#### En la consola del navegador (F12):
```javascript
// Verificar que las funciones existen
typeof cargarTablaRecepcionProductos     // "function"
typeof cambiarEstadoRecepcion             // "function"
typeof validarRecepcionFactura            // "function"

// Deberían retornar "function"
```

---

## Checklist de Verificación

### ✅ Backend
- [ ] Endpoint POST `.../marcar-recepcion` existe
- [ ] Endpoint GET `.../validar-recepcion` existe
- [ ] Endpoint POST `.../completar` valida items marcados
- [ ] Items PENDIENTE no actualizan inventario
- [ ] Items RECIBIDO/PARCIAL sí actualizan inventario
- [ ] Se crean movimientos de auditoría

### ✅ Frontend
- [ ] Nueva sección "Recepción de Productos" visible
- [ ] Dropdown de estados funciona
- [ ] Campo de observaciones editable
- [ ] Botón "Validar Recepción" funciona
- [ ] Botón "Completar Factura" funciona
- [ ] Modal de éxito muestra resumen correcto

### ✅ Funcionalidad
- [ ] Se puede marcar items como Recibido
- [ ] Se puede marcar items como Parcial
- [ ] Se puede marcar items como Pendiente
- [ ] Validación impide completar sin marcar todos
- [ ] Inventario se actualiza solo con Recibido/Parcial
- [ ] Inventario NO se actualiza con Pendiente

---

## Solución de Problemas

### Problema: No veo la sección de Recepción
```
Causa: La factura no está en estado BORRADOR
Solución:
  1. Verifica que sea una factura nueva (estado BORRADOR)
  2. Si está COMPLETADA, ya fue procesada
  3. Recarga la página (F5) si aún no ves la sección
```

### Problema: No puedo seleccionar el estado
```
Causa: JavaScript no cargó correctamente
Solución:
  1. Abre F12 → Consola
  2. Verifica que NO hay errores en rojo
  3. Ejecuta: typeof cambiarEstadoRecepcion
  4. Si dice "undefined", recarga la página
```

### Problema: Aparece error "Items sin marcar" al completar
```
Causa: Hay items sin estado seleccionado
Solución:
  1. Regresa a la tabla de recepción
  2. Busca los que dicen "-- Seleccionar --"
  3. Selecciona un estado para CADA uno
  4. Intenta completar nuevamente
```

### Problema: El inventario no se actualizó
```
Causa: Los items podrían estar marcados como PENDIENTE
Solución:
  1. Abre la factura completada
  2. Mira qué items dicen "Pendiente" en la respuesta
  3. Esos NO actualizan inventario (es correcto)
  4. Solo RECIBIDO/PARCIAL actualizan stock
```

---

## Consultas SQL para Verificar Cambios (Opcional)

Si tienes acceso a la base de datos:

```sql
-- Ver una factura y sus detalles
SELECT f.id, f.numero_factura, f.estado, d.estado as detalle_estado
FROM facturas f
LEFT JOIN facturas_detalle d ON f.id = d.factura_id
ORDER BY f.id DESC
LIMIT 10;

-- Ver los últimos movimientos de inventario
SELECT * FROM movimientos_inventario
WHERE referencia_tipo = 'factura'
ORDER BY fecha_creacion DESC
LIMIT 10;

-- Ver si el stock cambió
SELECT id, nombre, stock_actual
FROM productos
WHERE id IN (SELECT producto_id FROM facturas_detalle)
ORDER BY id;
```

---

## Comparación: Antes vs Después

### ANTES ❌
```
1. Crear factura
2. Completar factura (sin verificar llegada)
3. TODOS los productos se agregan al inventario
4. No se documenta qué llegó y qué no
```

### DESPUÉS ✅
```
1. Crear factura
2. Marcar cada producto: Recibido / Parcial / Pendiente
3. Solo Recibido/Parcial se agregan al inventario
4. Pendientes quedan documentados
5. Se registra quién, cuándo y qué pasó
```

---

## Resumen Rápido

**El flujo completo toma menos de 5 minutos:**
1. Abre factura (30 segundos)
2. Marca items (2 minutos)
3. Completa factura (30 segundos)
4. Verifica inventario (1 minuto)

**Para probar automáticamente:**
```bash
python test_flujo_facturas.py
```

**Resultado:** 
- ✅ Sistema registra llegada de productos
- ✅ Inventario se actualiza automáticamente
- ✅ Items pendientes quedan documentados
- ✅ Todo es trazable y auditable

---

## Preguntas?

Consulta:
- 📖 `FLUJO_FACTURAS_CORREGIDO.md` - Documentación técnica
- 👤 `GUIA_RAPIDA_FACTURAS.md` - Guía de usuario
- 📊 `DIAGRAMA_FLUJO_FACTURAS.md` - Diagramas visuales
- 🧪 `test_flujo_facturas.py` - Script de prueba

---

✅ **LISTO PARA USAR**
