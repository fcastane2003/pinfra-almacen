# GUÍA DE IMPLEMENTACIÓN PASO A PASO
## Módulo Reportes - Trazabilidad FIFO

**Versión:** 1.0  
**Tiempo Total:** ~4 horas  
**Dificultad:** Media  
**Dependencias:** Python 3.8+, Flask, SQLAlchemy, reportlab, openpyxl  

---

## REQUISITOS PREVIOS

✅ Verificar que existen estas tablas en BD:
- `facturas` - Órdenes de compra recibidas
- `detalle_factura` - Items de cada factura
- `productos` - Catálogo
- `movimiento_inventario` - Historial de cambios
- `requisiciones` - Solicitudes de salida
- `usuarios` - Personal

✅ Backend corriendo sin errores
✅ Acceso a `src/routes/reportes.py`
✅ Acceso a `templates/modules/reportes.html`

---

## FASE 1: IMPLEMENTAR ENDPOINTS BACKEND (1 HORA)

### PASO 1.1: Abrir el archivo de rutas

Ubicación: `src/routes/reportes.py`

Este archivo ya existe y tiene algunos endpoints. Necesitas agregar 4 nuevos.

### PASO 1.2: Agregar imports necesarios

Al inicio del archivo (línea ~30), verificar que estén presentes:

```python
from sqlalchemy import func, and_, or_
from datetime import datetime, timedelta
from decimal import Decimal
```

### PASO 1.3: COPIAR Endpoint #1 - lotes-fifo

**Ubicación:** Línea ~500 en `src/routes/reportes.py`

Copiar EXACTAMENTE el código de:
`PLAN_IMPLEMENTACION_REPORTES_DETALLADO.md` → "1.1 Endpoint: GET /api/reportes/lotes-fifo"

**Verificación:**
```bash
# Prueba en PowerShell:
curl -H "Authorization: Bearer <TOKEN>" http://localhost:5000/api/reportes/lotes-fifo
# Debe retornar JSON con "data", "total", "pages"
```

---

### PASO 1.4: COPIAR Endpoint #2 - movimientos-detallados

**Ubicación:** Línea ~600 en `src/routes/reportes.py`

Copiar EXACTAMENTE el código de:
`PLAN_IMPLEMENTACION_REPORTES_DETALLADO.md` → "1.2 Endpoint: GET /api/reportes/movimientos-detallados"

**Verificación:**
```bash
curl -H "Authorization: Bearer <TOKEN>" http://localhost:5000/api/reportes/movimientos-detallados
# Debe retornar timeline de movimientos
```

---

### PASO 1.5: COPIAR Endpoint #3 - balance-financiero

**Ubicación:** Línea ~700 en `src/routes/reportes.py`

Copiar EXACTAMENTE el código de:
`PLAN_IMPLEMENTACION_REPORTES_DETALLADO.md` → "1.3 Endpoint: GET /api/reportes/balance-financiero (MEJORADO)"

**Verificación:**
```bash
curl -H "Authorization: Bearer <TOKEN>" http://localhost:5000/api/reportes/balance-financiero
# Debe retornar: entradas, salidas, inventario_actual, variacion
```

---

### PASO 1.6: COPIAR Endpoint #4 - kpis

**Ubicación:** Línea ~800 en `src/routes/reportes.py`

Copiar EXACTAMENTE el código de:
`PLAN_IMPLEMENTACION_REPORTES_DETALLADO.md` → "1.4 Endpoint: GET /api/reportes/kpis"

**Verificación:**
```bash
curl -H "Authorization: Bearer <TOKEN>" http://localhost:5000/api/reportes/kpis
# Debe retornar: rotacion_inventario, dias_inventario, cumplimiento_fifo, precision_inventario, tasa_entrega, costo_promedio_unitario
```

---

### PASO 1.7: Verificar sintaxis de Python

```bash
cd c:\Users\francisco.castaneda\almacen-pinfra
python -m py_compile src/routes/reportes.py
```

Si no hay error, los endpoints están bien escritos.

---

## FASE 2: CREAR JAVASCRIPT FRONTEND (1 HORA)

### PASO 2.1: Crear archivo

**Ruta:** `static/js/reportes.js`

```bash
# En PowerShell:
New-Item -Path "c:\Users\francisco.castaneda\almacen-pinfra\static\js\reportes.js" -ItemType File
```

### PASO 2.2: COPIAR EXACTAMENTE todo el código

Fuente: `PLAN_IMPLEMENTACION_REPORTES_DETALLADO.md` → "Código para src/routes/reportes.py"

**Sección:** Copiar desde `/**` hasta el final

Todo el archivo `reportes.js` (línea 1 a ~750)

### PASO 2.3: Verificar sintaxis

```bash
# En PowerShell (si tienes Node.js):
node -c static/js/reportes.js

# Si no, simplemente carga la página y mira la consola del navegador
# (F12 → Console tab) y verifica que no haya errores rojos
```

---

## FASE 3: CONECTAR FRONTEND CON HTML (30 MINUTOS)

### PASO 3.1: Abrir template HTML

Ubicación: `templates/modules/reportes.html`

### PASO 3.2: Agregar scripts en `<head>`

Buscar la línea donde termina `<head>` y agregar ANTES de `</head>`:

```html
<!-- Chart.js para gráficos -->
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>

<!-- Script de Reportes - Carga DESPUÉS de Chart.js -->
<script src="{{ url_for('static', filename='js/reportes.js') }}"></script>

<!-- CSS para impresión -->
<style>
    @media print {
        .btn-group, #btnExportar, #btnImprimir, #btnRefrescar, #btnHome-FIJO {
            display: none !important;
        }
        .card {
            page-break-inside: avoid;
        }
    }
</style>
```

---

### PASO 3.3: Conectar botones con onclick

Buscar en el HTML los botones y agregar `onclick`:

**Botón REFRESCAR:**
```html
<!-- Buscar: <button type="button" class="btn btn-outline-info" id="btnRefrescar" -->
<!-- Cambiar a: -->
<button type="button" class="btn btn-outline-info" id="btnRefrescar" 
        onclick="document.getElementById('btnRefrescar').disabled=true; cargarDatos().finally(()=>document.getElementById('btnRefrescar').disabled=false)" 
        title="Actualizar datos">
    <i class="fas fa-sync-alt"></i> Refrescar
</button>
```

**Botón IMPRIMIR:**
```html
<!-- Cambiar a: -->
<button type="button" class="btn btn-outline-secondary" id="btnImprimir" 
        onclick="window.print()" 
        title="Imprimir reporte">
    <i class="fas fa-print"></i> Imprimir
</button>
```

**Botón EXPORTAR:**
```html
<!-- Cambiar a: -->
<button type="button" class="btn btn-outline-primary" id="btnExportar" 
        onclick="exportarDatos()" 
        title="Exportar a Excel">
    <i class="fas fa-download"></i> Exportar
</button>
```

**Toggle CONTRAER (Filtros):**
```html
<!-- Buscar: <a href="#" id="toggleFiltros" class="text-decoration-none"> -->
<!-- Cambiar a: -->
<a href="#" id="toggleFiltros" class="text-decoration-none" onclick="event.preventDefault(); document.getElementById('panelFiltros').style.display = document.getElementById('panelFiltros').style.display === 'none' ? 'block' : 'none'; this.querySelector('i').classList.toggle('fa-chevron-up'); this.querySelector('i').classList.toggle('fa-chevron-down');">
    <i class="fas fa-chevron-up"></i> Contraer
</a>
```

---

## FASE 4: AGREGAR CHART.JS (30 MINUTOS)

### PASO 4.1: Verificar que existen los canvas

En `templates/modules/reportes.html`, buscar en el TAB de Gráficos:

```html
<canvas id="graficoDistribucion" height="300"></canvas>
<canvas id="graficoProductos" height="300"></canvas>
<canvas id="graficoEntradasSalidas" height="300"></canvas>
```

Si no existen, agregar en el TAB "GRÁFICOS".

### PASO 4.2: Chart.js está importado

Ya lo hicimos en PASO 3.2, así que debería funcionar automáticamente.

---

## FASE 5: TESTING (1 HORA)

### PASO 5.1: Iniciar servidor

```bash
# En PowerShell, en la carpeta del proyecto:
python app.py
# Debe mostrar: "Running on http://127.0.0.1:5000"
```

### PASO 5.2: Abrir página de reportes

```
http://localhost:5000/reportes
```

### PASO 5.3: CHECKLIST de Verificación

#### ✅ Backend
- [ ] Página carga sin errores
- [ ] Consola del navegador (F12) sin errores rojos
- [ ] KPIs muestran números (no "-")
- [ ] Tabla de datos tiene filas

#### ✅ Botones
- [ ] Click "Refrescar" → Spinner aparece → Datos se recargan
- [ ] Click "Contraer" → Filtros desaparecen
- [ ] Click "Imprimir" → Abre print dialog
- [ ] Click "Exportar" → Descarga archivo PDF

#### ✅ Gráficos
- [ ] TAB "Gráficos" → 3 gráficos visibles
- [ ] Gráficos tienen datos (no vacíos)
- [ ] Gráficos son interactivos (hover muestra datos)

#### ✅ Tabs
- [ ] Todos los tabs clickeables
- [ ] "Datos detallados" → Tabla visible
- [ ] "Timeline" → Eventos cronológicos
- [ ] "Auditoría" → Historial visible
- [ ] "Balance" → Números financieros
- [ ] "Requisiciones" → Lista requisiciones
- [ ] "KPIs" → Tarjetas con métricas

#### ✅ Filtros
- [ ] Cambiar "Desde" → Datos se filtran
- [ ] Cambiar "Hasta" → Datos se filtran
- [ ] Seleccionar producto → Solo ese producto
- [ ] Click "Aplicar filtros" → Se actualiza

---

## FASE 6: DIAGNOSTICAR ERRORES

### Si los datos NO cargan:

#### Error 1: 404 en endpoint
```
GET /api/reportes/lotes-fifo → 404 Not Found
```

**Solución:**
- Verificar que el endpoint está en `src/routes/reportes.py`
- Verificar que se registró el blueprint en `src/routes/__init__.py`
- Reiniciar servidor

#### Error 2: 500 en endpoint
```
GET /api/reportes/lotes-fifo → 500 Internal Server Error
```

**Solución:**
- Ver log de servidor (línea con "Error")
- Verificar sintaxis de SQL en el endpoint
- Verificar que las tablas existen en BD

#### Error 3: Los datos son vacíos
```
{ "data": [], "total": 0 }
```

**Solución:**
- Verificar que hay datos en `facturas` table
  ```bash
  # En Python:
  python
  from app import app, db
  from src.models.compras import Factura
  ctx = app.app_context()
  ctx.push()
  print(Factura.query.count())  # Debe ser > 0
  ```

#### Error 4: Gráficos no se cargan
```
Canvas element is not a function
```

**Solución:**
- Verificar que Chart.js está importado en HTML
- Verificar que `reportes.js` carga DESPUÉS de Chart.js
- Verificar que IDs de canvas coinciden (graficoDistribucion, graficoProductos, etc)

### Si hay error de JavaScript:

```
Uncaught ReferenceError: cargarDatos is not defined
```

**Solución:**
- Verificar que `reportes.js` está cargado
- En F12 → Network tab → Buscar "reportes.js" → Status debe ser 200
- Si status es 404, el archivo no existe → Crear en `static/js/reportes.js`

---

## FASE 7: OPTIMIZACIONES OPCIONALES (30 MINUTOS)

### Agregar Loading Spinner

Si `#spinnerDatos` no existe, agregarlo en TAB "Datos detallados":

```html
<div id="spinnerDatos" class="text-center py-5" style="display: none;">
    <div class="spinner-border text-primary" role="status">
        <span class="visually-hidden">Cargando...</span>
    </div>
    <p class="text-muted mt-2">Cargando datos...</p>
</div>
```

### Agregar Notificaciones Toast

En `base.html`, agregar después del `<body>`:

```html
<div id="toastContainer" style="position: fixed; top: 20px; right: 20px; z-index: 9999;">
    <!-- Los toasts se agregan aquí dinámicamente -->
</div>
```

Modificar `mostrarNotificacion()` en `reportes.js` para usar el contenedor.

---

## ✅ CHECKLIST FINAL

```
BACKEND:
  ☐ 4 endpoints creados en src/routes/reportes.py
  ☐ Sintaxis correcta (python -m py_compile)
  ☐ Cada endpoint testeable con curl

FRONTEND:
  ☐ reportes.js creado en static/js/reportes.js
  ☐ Chart.js importado en templates base
  ☐ Botones tienen onclick handlers
  ☐ Canvas elements tienen IDs correctos
  ☐ CSS de impresión (@media print) agregado

TESTING:
  ☐ Página carga sin errores
  ☐ Datos se cargan (tabla visible)
  ☐ Botones funcionan (Refrescar, Imprimir, Exportar)
  ☐ Gráficos se renderizan
  ☐ Filtros funcionan
  ☐ Todos los TABs clickeables

USUARIOS:
  ☐ Ven tabla de Lotes FIFO con datos reales
  ☐ Pueden filtrar por fecha, producto
  ☐ Pueden ver gráficos
  ☐ Pueden exportar a PDF/Excel
  ☐ Pueden imprimir
```

---

## 📞 TROUBLESHOOTING RÁPIDO

| Problema | Causa | Solución |
|----------|-------|----------|
| Botones no funcionan | onclick no está en HTML | Agregar `onclick="..."` |
| Datos no cargan | Endpoint retorna 404 | Verificar ruta en URL |
| Gráficos no se ven | Chart.js no importado | Agregar `<script>` en head |
| Errores en consola | reportes.js no cargado | Verificar ruta en `url_for` |
| Tabla vacía | No hay datos en BD | Agregar datos de prueba |
| 500 error en servidor | Error en SQL del endpoint | Ver log de servidor |

---

## 📚 REFERENCIAS

Todos los códigos están en:
- `PLAN_IMPLEMENTACION_REPORTES_DETALLADO.md`

Documentación de referencia:
- `ANALISIS_MODULO_REPORTES_EXHAUSTIVO.md`
- `VISUALIZACION_FLUJO_DATOS_REPORTES.md`
- `RESUMEN_EJECUTIVO_REPORTES.md`

---

## ⏱️ TIMELINE

| Fase | Tarea | Tiempo |
|------|-------|--------|
| 1 | Endpoints backend | 1 hora |
| 2 | JavaScript frontend | 1 hora |
| 3 | HTML + scripts | 30 min |
| 4 | Chart.js | 30 min |
| 5 | Testing | 1 hora |
| **TOTAL** | | **4 horas** |

---

**¡Listo! Ahora tienes toda la información y código para implementar el módulo de reportes.**

Comienza con FASE 1 (endpoints) y ve testeable cada uno antes de pasar a FASE 2.

