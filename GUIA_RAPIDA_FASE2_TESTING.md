# 🚀 GUÍA RÁPIDA - FASE 2: Cómo Probar la Trazabilidad FIFO

**Duración**: 5 minutos  
**Dificultad**: Muy fácil  
**Requisitos**: Aplicación ejecutándose localmente  

---

## ✅ Pre-requisitos

Asegúrese que:
1. ✅ La aplicación está ejecutándose en `http://localhost:5000`
2. ✅ Se ejecutó la migración de FASE 1 (`migrate_fifo_v2.py`)
3. ✅ Existe al menos 1 producto en el inventario con datos FIFO

---

## 🎬 Pasos para Probar

### Paso 1: Acceder a la Aplicación
1. Abrir navegador (Chrome, Firefox, Safari, Edge)
2. Ir a: `http://localhost:5000`
3. Debería ver la pantalla de login

### Paso 2: Iniciar Sesión
1. **Usuario**: `Admin` (o cualquier usuario válido)
2. **Contraseña**: `123456` (o la contraseña configurada)
3. Hacer clic en **[Iniciar Sesión]**
4. Debería ver el dashboard principal

### Paso 3: Ir al Módulo Inventario
1. En el menú izquierdo, buscar: **Inventario**
2. Hacer clic en **Inventario**
3. Debería ver tabla con todos los productos

### Paso 4: Abrir Detalles de un Producto
1. En la tabla de productos, buscar cualquier producto
2. En la columna derecha, buscar botón **[Ver]** (con ícono de ojo)
3. Hacer clic en **[Ver]**
4. Se abrirá modal con detalles del producto

### Paso 5: Ver Información Básica
```
Modal Abierto:
┌──────────────────────────────┐
│ PRODUCTO XYZ           [X]   │
├──────────────────────────────┤
│ ℹ️  INFORMACIÓN │ 🔗 TRAZ... │  ← Pestaña "INFORMACIÓN"
│                              │
│ Nombre: Producto XYZ         │
│ Código: SKU-001              │
│ Stock: 500 unid              │
│ Precio: $25.50               │
└──────────────────────────────┘
```

**Lo que está viendo**: Información básica del producto (pestaña por defecto)

### Paso 6: Abrir Pestaña Trazabilidad ⭐
1. En el modal, buscar el **texto azul**: `🔗 Trazabilidad FIFO`
2. Hacer clic en esa pestaña
3. **Esperar 1-2 segundos** mientras carga (verá "Cargando...")

```
Modal Abierto:
┌──────────────────────────────┐
│ PRODUCTO XYZ           [X]   │
├──────────────────────────────┤
│ ℹ️  INFORMACIÓN │ 🔗 TRAZ... │  ← Clickear aquí
│      (inactiva)      (activa) │
└──────────────────────────────┘
```

### Paso 7: Ver Trazabilidad FIFO
Después de cargar, debería ver:

#### A. Tarjetas de Resumen
```
┌──────────────────┐  ┌──────────────────┐
│ 📦 STOCK ACTUAL  │  │ 📋 TOTAL LOTES   │
│ ───────────────  │  │ ────────────────  │
│  500 unidades    │  │  4 lotes         │
└──────────────────┘  └──────────────────┘
```

#### B. Tabla de Lotes FIFO (Ordenados por entrada)
```
Lote #          Cantidad  Distribuida  Disponible  Fecha       Estado
─────────────────────────────────────────────────────────────────────
LOTE-PROD...    150       50           100         02/01/26    ✓
LOTE-PROD...    100       0            100         03/01/26    ✓
LOTE-PROD...    150       80           70          04/01/26    ✓
```

**Nota**: Los lotes están en orden **FIFO** (más antiguos primero)

#### C. Tabla de Últimas Entradas
```
Fecha           OC          Proveedor        Cantidad
─────────────────────────────────────────────────────
05/01/26        OC-0025     SUPPLIER INC     100
04/01/26        OC-0024     ACME CORP        150
```

#### D. Tabla de Últimas Salidas
```
Fecha           Requisición Usuario       Cantidad  Lote Usado
───────────────────────────────────────────────────────────────
05/01/26        REQ-0501    JUAN          50        LOTE-PROD...
04/01/26        REQ-0500    MARÍA         80        LOTE-PROD...
```

---

## 🧪 Validaciones Manuales

Después de ver los datos, verifique:

### ✅ Validación 1: Orden FIFO
```
Lotes deben estar en este orden:
1. Más antiguo (fecha más antigua)
2. ...
3. Más nuevo (fecha más reciente)

Ejemplo correcto:
✓ 02/01 (más antiguo) - LOTE-001
✓ 03/01 - LOTE-002
✓ 04/01 - LOTE-003
✓ 05/01 (más reciente) - LOTE-004
```

### ✅ Validación 2: Cantidades Consistentes
```
Para cada lote, verificar:
✓ Cantidad Disponible = Cantidad - Distribuida
  Ejemplo: 150 - 50 = 100 ✓

✓ Stock Total ≈ Suma de Disponibles
  (Aproximado, pueden existir otros lotes)
```

### ✅ Validación 3: Fechas Coherentes
```
✓ Fecha de Entrada del lote ≤ Fecha de Salida
  (No puede salir antes de entrar)

✓ Últimas Salidas usan lotes que existen
  (El lote debe estar en la tabla de Lotes FIFO)
```

### ✅ Validación 4: Responsabilidad FIFO
```
Si hay múltiples lotes con disponibilidad:
✓ Las salidas más recientes deben usar
  los lotes más antiguos primero (FIFO)

Ejemplo:
- Lote A (02/01): 100 disponibles
- Lote B (03/01): 100 disponibles
- Última salida: 50 unidades
  → Debe haber usado Lote A (el más antiguo)
```

---

## 🔄 Prueba Interactiva

### Escenario de Prueba Completo

**Paso 1**: Abrir 2 productos diferentes en el inventario

**Paso 2**: Para cada producto, ver pestaña "Trazabilidad FIFO"

**Paso 3**: Verificar que cada producto muestre **datos diferentes**
- Si un producto no tiene lotes FIFO, verá mensaje "Sin lotes FIFO registrados"
- Esto es normal y correcto

**Paso 4**: Cerrar modal con **[Cerrar]** button

**Paso 5**: Abrir el MISMO producto nuevamente
- Verificar que los datos sean **iguales** (no cambian sin cambio en BD)

---

## 🐛 Solución de Problemas

### Problema 1: Pestaña "Trazabilidad FIFO" no aparece
**Solución**:
- Limpiar cache del navegador (Ctrl+Shift+Delete)
- Recargar página (F5)
- Cerrar y abrir modal nuevamente

### Problema 2: "Cargando..." no desaparece
**Solución**:
- Abrir consola (F12 → Console tab)
- Buscar errores en rojo
- Verificar que API está respondiendo
- Ejecutar: `curl http://localhost:5000/api/inventario/trazabilidad/resumen/1`

### Problema 3: Tabla aparece vacía
**Solución**:
- Verificar que el producto tiene lotes FIFO registrados
- Ejecutar migración de FASE 1 si no lo hizo
- Verificar que hay datos en BD: `python verify_production.py`

### Problema 4: Datos no se actualizan
**Solución**:
- Cerrar modal completamente
- Volver a abrir
- Es normal, los datos se cargan solo cuando abre pestaña

### Problema 5: Error en consola (F12 → Console)
**Soluciones por tipo de error**:

**Error: "productoId is undefined"**
- Refresh de página (Ctrl+R)
- Limpiar localStorage: `localStorage.clear()`
- Relogin si es necesario

**Error: "API retorna 401"**
- Token expirado
- Logout y volver a login

**Error: "API retorna 500"**
- Error en backend
- Revisar logs del servidor
- Ejecutar tests: `pytest tests/test_fifo_phase2.py -v`

---

## 📊 Ejemplo Completo de Sesión

```
SESIÓN DE PRUEBA EXITOSA:
═════════════════════════════════════════════

1. ✅ Login como Admin
   Resultado: Acceso concedido

2. ✅ Navegar a Inventario
   Resultado: Tabla con 5 productos cargada

3. ✅ Clickear "Ver" en Producto ID=3
   Resultado: Modal abierto, pestaña Información visible

4. ✅ Clickear "Trazabilidad FIFO"
   Resultado: Cargando por 1-2 segundos...

5. ✅ Datos cargados correctamente:
   - Stock Actual: 500 unidades
   - Total Lotes: 4 lotes
   - Tabla de lotes con 4 filas
   - Últimas entradas: 2 registros
   - Últimas salidas: 3 registros

6. ✅ Datos verificados:
   - Lotes en orden FIFO ✓
   - Cantidades consistentes ✓
   - Fechas coherentes ✓

7. ✅ Cerrar modal
   Resultado: Modal cerrado, volvió a tabla

8. ✅ Prueba finalizada EXITOSAMENTE
```

---

## 🎯 Checklist de Validación

Después de completar la prueba, marque los items que funcionan:

```
FASE 2: TRAZABILIDAD FIFO - CHECKLIST

Funcionalidad:
- [ ] Pestaña "Trazabilidad FIFO" visible en modal
- [ ] Datos cargan al hacer click en pestaña
- [ ] Tarjetas de resumen muestran stock y lotes
- [ ] Tabla de lotes FIFO carga correctamente
- [ ] Tabla de últimas entradas carga correctamente
- [ ] Tabla de últimas salidas carga correctamente
- [ ] Lotes en orden FIFO (más antiguos primero)

Datos:
- [ ] Stock actual es un número > 0
- [ ] Total lotes es un número ≥ 0
- [ ] Cantidades disponibles = cantidad - distribuida
- [ ] Fechas están en formato DD/MM/YYYY HH:MM
- [ ] Lotes usados en salidas existen en tabla

Rendimiento:
- [ ] Carga en menos de 3 segundos
- [ ] No hay lag al hacer scroll
- [ ] Tablas se renderizan correctamente

Responsividad:
- [ ] Se ve bien en desktop (1920x1080)
- [ ] Se ve bien en tablet (768x1024)
- [ ] Se ve bien en mobile (320x568)

Errores:
- [ ] No hay errores en consola (F12 → Console)
- [ ] No hay mensajes de error en UI
- [ ] No hay warnings en red (F12 → Network)

TOTAL: ____ / 16 items

RESULTADO:
- 16/16 ✅ PERFECTO - Sistema funcionando 100%
- 14-15/16 ⚠️  BUENO - Revisar los items faltantes
- 10-13/16 🔧 NECESITA AJUSTES
- <10/16  ❌ REVISAR INSTALACIÓN
```

---

## 📞 Próximos Pasos

### Si todo funcionó perfectamente ✅
Felicitaciones! FASE 2 está completada.

**Próximos pasos**:
1. Revisar documentación en `FASE2_FRONTEND_INVENTARIO_COMPLETADO.md`
2. Esperar FASE 3 (Frontend Reportes)
3. Proporcionar feedback si es necesario

### Si encontró problemas ⚠️
1. Revisar sección "Solución de Problemas" arriba
2. Ejecutar script de diagnóstico: `python verify_production.py`
3. Revisar logs en `logs/`
4. Contactar al equipo técnico si es necesario

---

## 📱 Vista en Diferentes Dispositivos

### Desktop (1920x1080)
```
Modal ocupa 50% del ancho de la pantalla
Tablas completamente visibles
Scroll horizontal NO necesario
```

### Tablet (768x1024)
```
Modal ocupa 80% del ancho de la pantalla
Puede ser necesario scroll vertical
Tabla responsive, columnas se ajustan
```

### Mobile (320x568)
```
Modal ocupa 95% del ancho de la pantalla
Scroll vertical necesario
Tabla horizontal scrollable
Columnas se reorganizan si es necesario
```

---

## ⏱️ Tiempos Esperados

| Operación | Tiempo Esperado |
|-----------|-----------------|
| Cargar página Inventario | 1-2 segundos |
| Abrir modal de producto | <500ms |
| Cambiar a pestaña Trazabilidad | <500ms |
| Cargar datos FIFO | 1-2 segundos |
| Renderizar tablas | <500ms |
| **Total prueba completa** | **5-10 minutos** |

---

**Documento generado**: Enero 6, 2026  
**Versión**: 1.0  
**Estado**: LISTO PARA QA  

¡Gracias por probar FASE 2! 🎉
