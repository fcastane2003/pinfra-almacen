# CHECKLIST VISUAL - IMPLEMENTACIÓN MÓDULO REPORTES
## Puedes imprimir esto y tachar conforme avanzas

**Proyecto:** Almacén PINFRA  
**Módulo:** Reportes - Trazabilidad FIFO  
**Fecha Inicio:** _____________  
**Fecha Fin:** _____________  
**Responsable:** _____________  

---

# 📋 PREPARACIÓN PREVIA

- [ ] Verificar que Python está instalado
- [ ] Verificar que Flask corre sin errores
- [ ] Verificar que BD tiene datos en:
  - [ ] `facturas` table (> 5 registros)
  - [ ] `movimiento_inventario` table (> 10 registros)
  - [ ] `requisiciones` table (> 5 registros)
- [ ] Tener editor de código abierto (VS Code)
- [ ] Tener navegador abierto (Chrome/Firefox)

---

# 🔧 FASE 1: IMPLEMENTAR ENDPOINTS BACKEND (1 HORA)

## Paso 1.1: Verificar archivo base
- [ ] Abrir `src/routes/reportes.py`
- [ ] Verificar que existe `@reportes_bp.route("/resumen", ...)`
- [ ] Verificar que existen imports necesarios

## Paso 1.2: Agregar imports
En línea ~30 de reportes.py, agregar:
```python
from sqlalchemy import func, and_, or_
from datetime import datetime, timedelta
```
- [ ] Imports agregados ✓

## Paso 1.3: Copiar Endpoint #1 - lotes-fifo
- [ ] Copiar código de: `PLAN_IMPLEMENTACION_REPORTES_DETALLADO.md` → Sección 1.1
- [ ] Pegar en `src/routes/reportes.py` alrededor de línea 500
- [ ] Verificar que no hay errores de sintaxis

**Test:**
```bash
python -m py_compile src/routes/reportes.py
```
- [ ] Sin errores ✓

## Paso 1.4: Copiar Endpoint #2 - movimientos-detallados
- [ ] Copiar código de: `PLAN_IMPLEMENTACION_REPORTES_DETALLADO.md` → Sección 1.2
- [ ] Pegar en `src/routes/reportes.py` alrededor de línea 600
- [ ] Verificar sintaxis

## Paso 1.5: Copiar Endpoint #3 - balance-financiero
- [ ] Copiar código de: `PLAN_IMPLEMENTACION_REPORTES_DETALLADO.md` → Sección 1.3
- [ ] Pegar en `src/routes/reportes.py` alrededor de línea 700
- [ ] Verificar sintaxis

## Paso 1.6: Copiar Endpoint #4 - kpis
- [ ] Copiar código de: `PLAN_IMPLEMENTACION_REPORTES_DETALLADO.md` → Sección 1.4
- [ ] Pegar en `src/routes/reportes.py` alrededor de línea 800
- [ ] Verificar sintaxis

## Paso 1.7: Verificar que todo funciona

En PowerShell (en carpeta del proyecto):
```bash
python app.py
```

En otra terminal/navegador:
```bash
# Test endpoint 1
curl -H "Authorization: Bearer <TOKEN>" http://localhost:5000/api/reportes/lotes-fifo
```

- [ ] Endpoint /lotes-fifo retorna datos ✓
- [ ] Endpoint /movimientos-detallados retorna datos ✓
- [ ] Endpoint /balance-financiero retorna datos ✓
- [ ] Endpoint /kpis retorna datos ✓

---

# 📄 FASE 2: CREAR JAVASCRIPT FRONTEND (1 HORA)

## Paso 2.1: Crear archivo
```bash
New-Item -Path "static/js/reportes.js" -ItemType File
```
- [ ] Archivo creado ✓

## Paso 2.2: Copiar JavaScript completo
- [ ] Copiar TODO el código de: `PLAN_IMPLEMENTACION_REPORTES_DETALLADO.md` 
  → Sección "Crear archivo: static/js/reportes.js"
- [ ] Desde línea `/**` hasta el final (~750 líneas)
- [ ] Pegar en `static/js/reportes.js`

## Paso 2.3: Verificar sintaxis (opcional)
Si tienes Node.js:
```bash
node -c static/js/reportes.js
```
- [ ] Sin errores de sintaxis ✓

---

# 🌐 FASE 3: CONECTAR FRONTEND CON HTML (30 MINUTOS)

## Paso 3.1: Abrir template HTML
- [ ] Abrir `templates/modules/reportes.html`

## Paso 3.2: Agregar scripts en `<head>`

Buscar `</head>` y agregar ANTES:
```html
<!-- Chart.js para gráficos -->
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>

<!-- Script de Reportes -->
<script src="{{ url_for('static', filename='js/reportes.js') }}"></script>

<!-- CSS para impresión -->
<style>
    @media print {
        .btn-group, #btnExportar, #btnImprimir, #btnRefrescar, #btnHome-FIJO {
            display: none !important;
        }
    }
</style>
```
- [ ] Scripts agregados ✓

## Paso 3.3: Agregar onclick en botones

**BOTÓN REFRESCAR:**
Buscar: `<button type="button" class="btn btn-outline-info" id="btnRefrescar"`

Cambiar:
```html
<button type="button" class="btn btn-outline-info" id="btnRefrescar" 
        onclick="cargarDatos()" title="Actualizar datos">
    <i class="fas fa-sync-alt"></i> Refrescar
</button>
```
- [ ] Botón Refrescar actualizado ✓

**BOTÓN IMPRIMIR:**
Buscar: `<button type="button" class="btn btn-outline-secondary" id="btnImprimir"`

Cambiar:
```html
<button type="button" class="btn btn-outline-secondary" id="btnImprimir" 
        onclick="window.print()" title="Imprimir reporte">
    <i class="fas fa-print"></i> Imprimir
</button>
```
- [ ] Botón Imprimir actualizado ✓

**BOTÓN EXPORTAR:**
Buscar: `<button type="button" class="btn btn-outline-primary" id="btnExportar"`

Cambiar:
```html
<button type="button" class="btn btn-outline-primary" id="btnExportar" 
        onclick="exportarDatos()" title="Exportar a Excel">
    <i class="fas fa-download"></i> Exportar
</button>
```
- [ ] Botón Exportar actualizado ✓

**TOGGLE CONTRAER:**
Buscar: `<a href="#" id="toggleFiltros" class="text-decoration-none">`

Cambiar:
```html
<a href="#" id="toggleFiltros" class="text-decoration-none" 
   onclick="event.preventDefault(); const p = document.getElementById('panelFiltros'); p.style.display = p.style.display === 'none' ? 'block' : 'none'; this.querySelector('i').classList.toggle('fa-chevron-up'); this.querySelector('i').classList.toggle('fa-chevron-down');">
    <i class="fas fa-chevron-up"></i> Contraer
</a>
```
- [ ] Toggle Contraer actualizado ✓

---

# 📊 FASE 4: VERIFICAR GRÁFICOS (30 MINUTOS)

## Paso 4.1: Verificar Canvas en HTML
En `templates/modules/reportes.html`, TAB "Gráficos", debe haber:

```html
<canvas id="graficoDistribucion" height="300"></canvas>
<canvas id="graficoProductos" height="300"></canvas>
<canvas id="graficoEntradasSalidas" height="300"></canvas>
```

- [ ] Canvas para Distribución existe ✓
- [ ] Canvas para Productos existe ✓
- [ ] Canvas para Entradas/Salidas existe ✓

Si faltan, agregarlos en el TAB "Gráficos"

## Paso 4.2: Verificar IDs en JavaScript

En `static/js/reportes.js`, buscar:
- [ ] `document.getElementById('graficoDistribucion')` - existe ✓
- [ ] `document.getElementById('graficoProductos')` - existe ✓
- [ ] `document.getElementById('graficoEntradasSalidas')` - existe ✓

---

# ✅ FASE 5: TESTING COMPLETO (1 HORA)

## Paso 5.1: Iniciar servidor

En PowerShell:
```bash
python app.py
```

Debe mostrar:
```
Running on http://127.0.0.1:5000
```
- [ ] Servidor corriendo ✓

## Paso 5.2: Abrir página de reportes

En navegador:
```
http://localhost:5000/reportes
```

Debe cargar sin errores (F12 → Console debe estar limpia)
- [ ] Página carga ✓
- [ ] Sin errores en consola ✓

## Paso 5.3: CHECKLIST DE DATOS

### Tab "Datos Detallados"
- [ ] Se ven datos en la tabla
- [ ] Hay al menos 1 fila
- [ ] Muestra: Lote, Producto, Cantidad, Distribuido, Disponible
- [ ] Los números no son "-" (eso significa error)

### Indicadores KPI (arriba)
- [ ] "Total de lotes" muestra número > 0
- [ ] "Cantidad total" muestra número > 0
- [ ] "Distribuido" muestra número > 0
- [ ] "Disponible" muestra número > 0

### Tab "Gráficos"
- [ ] Se ven 3 gráficos
- [ ] Gráfico 1: Distribución (Donut/Pie) - tiene colores
- [ ] Gráfico 2: Productos (Barras) - tiene barras
- [ ] Gráfico 3: Entradas vs Salidas (Líneas) - tiene 2 líneas

### Tab "Timeline"
- [ ] Se ven eventos listados
- [ ] Cada evento tiene: Tipo, Fecha, Producto, Cantidad
- [ ] Están en orden descendente por fecha

### Tab "Balance Financiero"
- [ ] Se muestran 3 tarjetas: Entradas, Salidas, Inventario
- [ ] Cada tarjeta tiene número con $
- [ ] Los números son > 0

## Paso 5.4: CHECKLIST DE BOTONES

### Botón "Refrescar"
- [ ] Click en botón → Spinner aparece
- [ ] Datos se recargan
- [ ] Spinner desaparece
- [ ] KPIs se actualizan

### Botón "Contraer"
- [ ] Click → Filtros desaparecen
- [ ] Click nuevamente → Filtros reaparecen
- [ ] Icono cambia (chevron up/down)

### Botón "Imprimir"
- [ ] Click → Abre print dialog (Ctrl+P)
- [ ] Preview muestra datos correctamente
- [ ] Botones NO aparecen en preview
- [ ] Presionar Esc para cerrar

### Botón "Exportar"
- [ ] Click → Pregunta: "PDF o xlsx?"
- [ ] Si "pdf": Descarga archivo .pdf
- [ ] Si "xlsx": Descarga archivo .xlsx
- [ ] Archivo se puede abrir

## Paso 5.5: CHECKLIST DE FILTROS

### Cambiar "Desde"
- [ ] Click en campo
- [ ] Seleccionar fecha hace 30 días
- [ ] Click "Aplicar filtros"
- [ ] Tabla se actualiza (menos datos)
- [ ] KPIs se actualizan

### Cambiar "Hasta"
- [ ] Click en campo
- [ ] Seleccionar una fecha anterior
- [ ] Click "Aplicar filtros"
- [ ] Tabla se actualiza

### Seleccionar "Producto"
- [ ] Dropdown tiene opciones
- [ ] Seleccionar un producto
- [ ] Click "Aplicar filtros"
- [ ] Tabla muestra solo ese producto

### Click "Limpiar filtros"
- [ ] Todos los filtros se resetean
- [ ] Tabla vuelve a mostrar todos los datos

## Paso 5.6: CHECKLIST DE TABS

- [ ] "Datos detallados" clickeable → Tabla visible
- [ ] "Gráficos" clickeable → Gráficos visibles
- [ ] "Timeline" clickeable → Timeline visible
- [ ] "Auditoría" clickeable → Datos visibles
- [ ] "Balance Financiero" clickeable → Tarjetas visibles
- [ ] "Requisiciones" clickeable → Tabla visible
- [ ] "KPIs" clickeable → Métricas visibles

---

# 🐛 DIAGNOSTICAR ERRORES

Si algo NO funciona, sigue esto:

## Error: "Página no carga"
- [ ] Verificar que servidor corre: `python app.py`
- [ ] Verificar que está en: `http://localhost:5000/reportes` (no /reportes.html)
- [ ] Limpiar caché del navegador (Ctrl+Shift+Del)

## Error: "Datos no cargan"
1. Abrir F12 → Network tab
2. Ver si request a `/api/reportes/lotes-fifo` es:
   - [ ] 404 (endpoint no existe) → Verificar que lo agregaste a reportes.py
   - [ ] 500 (error en servidor) → Ver error en consola del servidor
   - [ ] 200 pero data vacía → Verificar que hay datos en BD

## Error: "Gráficos no se ven"
- [ ] F12 → Console → Ver si hay error sobre Chart.js
- [ ] Verificar que Chart.js CDN está en HTML: `<script src="https://cdn.jsdelivr.net/npm/chart.js..."`
- [ ] Verificar que `reportes.js` carga DESPUÉS de Chart.js

## Error: "Botones no funcionan"
- [ ] Verificar que tienen `onclick="..."` atribuido
- [ ] F12 → Console → Ver si hay error JavaScript
- [ ] Si dice "cargarDatos is not defined" → reportes.js no se cargó

## Error: "Botón Exportar no descarga archivo"
- [ ] Verificar que existen endpoints `/exportar-pdf` y `/exportar-excel`
- [ ] Si no existen → Implementar en FASE 5 (opcional)
- [ ] Si existen pero no funcionan → Ver error en Network tab (F12)

---

# 📈 MÉTRICAS DE ÉXITO

Cuando TODO está funcionando:

✅ **Backend**
- [ ] 4 endpoints retornan datos (200 OK)
- [ ] Sin errores 500 en servidor
- [ ] Datos son realistas (números > 0)

✅ **Frontend**
- [ ] reportes.js carga sin errores
- [ ] Datos se muestran en tabla
- [ ] Gráficos se renderizan correctamente

✅ **Interfaz**
- [ ] Todos los botones funcionan
- [ ] Todos los TABs clickeables
- [ ] Filtros actualizan datos

✅ **Datos**
- [ ] KPIs tienen valores numéricos
- [ ] Tabla tiene al menos 5 filas
- [ ] Gráficos muestran colores y datos

---

# 🎯 RESUMEN FINAL

| Fase | Tarea | Estado | Tiempo |
|------|-------|--------|--------|
| 1 | Endpoints backend | ☐ | 1h |
| 2 | JavaScript | ☐ | 1h |
| 3 | HTML + botones | ☐ | 30m |
| 4 | Gráficos | ☐ | 30m |
| 5 | Testing | ☐ | 1h |
| **TOTAL** | | | **~4h** |

---

# 📞 RECURSOS

Documentos de referencia:
1. `RESUMEN_EJECUTIVO_REPORTES.md` - Estado actual
2. `ANALISIS_MODULO_REPORTES_EXHAUSTIVO.md` - Análisis profundo
3. `PLAN_IMPLEMENTACION_REPORTES_DETALLADO.md` - Código
4. `GUIA_IMPLEMENTACION_PASO_A_PASO.md` - Pasos detallados
5. `INDICE_ANALISIS_REPORTES.md` - Índice de documentos

---

**¡Buena suerte con la implementación!** 🚀

Imprime este checklist y ve tachando conforme avanzas.

