# GUÍA FINAL - MÓDULO DE REPORTES AVANZADOS

## 📖 Tabla de Contenidos

1. [Arquitectura y Diseño](#arquitectura)
2. [Estructura de Archivos](#estructura)
3. [API REST - Endpoints Documentados](#api)
4. [Referencia de Funciones JavaScript](#funciones-js)
5. [Guía de Troubleshooting](#troubleshooting)
6. [Cómo Agregar Nuevos Reportes](#nuevos-reportes)
7. [Deployment a Producción](#deployment)
8. [Mantenimiento y Monitoreo](#mantenimiento)
9. [Preguntas Frecuentes](#faq)

---

## 🏗️ Arquitectura y Diseño {#arquitectura}

### Visión General

El módulo de Reportes Avanzados proporciona análisis detallado del inventario mediante 4 endpoints REST que alimentan una interfaz visual interactiva con gráficos Chart.js, tablas dinámicas y filtros avanzados.

```
┌─────────────────────────────────────────────────────────┐
│                    CAPA DE PRESENTACIÓN                  │
│  reportes.html (715 líneas) + reportes.js (1,960 líneas) │
│  ├─ 3 Gráficos Chart.js (Doughnut, Bar, Line)           │
│  ├─ 4 Tabs de Contenido (Gráficos, Lotes, Movimientos)  │
│  ├─ Botones de Acción (Exportar, Imprimir, Refrescar)   │
│  └─ Panel de Filtros (Fecha, Rango, Estado)             │
└──────────────────┬──────────────────────────────────────┘
                   │ HTTP Requests (JSON)
┌──────────────────▼──────────────────────────────────────┐
│              CAPA DE API REST                            │
│    src/routes/reportes.py (3,607 líneas, 4 endpoints)    │
│  ├─ GET /api/reportes/lotes-fifo                         │
│  ├─ GET /api/reportes/movimientos-detallados             │
│  ├─ GET /api/reportes/balance-financiero                 │
│  └─ GET /api/reportes/kpis                               │
└──────────────────┬──────────────────────────────────────┘
                   │ SQLAlchemy ORM
┌──────────────────▼──────────────────────────────────────┐
│          CAPA DE ACCESO A DATOS                          │
│   ├─ Modelos SQLAlchemy (Lote, Movimiento, etc.)        │
│   ├─ Queries optimizadas con índices                     │
│   └─ Manejo de transacciones                             │
└──────────────────┬──────────────────────────────────────┘
                   │ SQL Queries
┌──────────────────▼──────────────────────────────────────┐
│          CAPA DE BASE DE DATOS                           │
│        SQLite (Desarrollo) / PostgreSQL (Producción)     │
└─────────────────────────────────────────────────────────┘
```

### Flujo de Datos

```
Usuario abre /reportes
    ↓
HTML carga reportes.js (1,960 líneas)
    ↓
JavaScript ejecuta cargarTodoNuevosEndpoints()
    ↓
Promise.all() hace 4 requests paralelos a:
    • /api/reportes/lotes-fifo
    • /api/reportes/movimientos-detallados
    • /api/reportes/balance-financiero
    • /api/reportes/kpis
    ↓
Backend procesa queries SQL optimizadas
    ↓
JavaScript renderiza resultados:
    • 3 Gráficos Chart.js se actualizan
    • Tablas se rellenan con datos
    • KPIs se calculan y muestran
    • Indicadores de estado se actualizan
    ↓
Usuario ve reportes completos en ~2-3 segundos
```

---

## 📁 Estructura de Archivos {#estructura}

### Archivos Principales

```
c:\Users\francisco.castaneda\almacen-pinfra\
├── src/
│   ├── routes/
│   │   └── reportes.py                  (3,607 líneas) ⭐ 4 ENDPOINTS
│   │
│   ├── models/
│   │   ├── inventario.py                (Modelos Lote, Movimiento, etc.)
│   │   └── base.py                      (BaseModel con campos id, timestamps)
│   │
│   └── utils/
│       ├── auth_decorators.py           (@jwt_required_flexible)
│       └── validators.py                (Validación de entrada)
│
├── static/
│   └── js/
│       └── reportes.js                  (1,960 líneas) ⭐ 9 FUNCIONES
│
├── templates/
│   └── modules/
│       └── reportes.html                (715 líneas) ⭐ UI + GRÁFICOS
│
├── tests/
│   └── test_reportes_endpoints.py       (158 líneas) ⭐ 11 TESTS
│
└── docs/ (Documentación)
    ├── FASE1_FIFO_COMPLETADA.md
    ├── FASE2_INTEGRACION_COMPLETA.md
    ├── FASE3_INTERFAZ_VISUAL.md
    ├── FASE4_RESUMEN_COMPLETO.md
    ├── FASE5_RESUMEN_EJECUTIVO.md
    ├── FASE6_INTEGRACION_BD_COMPLETADA.md
    └── GUIA_FINAL_REPORTES.md           (Este archivo)
```

### Archivos de Configuración

```
config.py                               (Configuración Flask)
app.py                                  (Punto de entrada)
docker-compose.yml                      (Entorno Docker)
pytest.ini                              (Configuración pytest)
```

---

## 🔌 API REST - Endpoints Documentados {#api}

### 1. GET /api/reportes/lotes-fifo
Retorna distribución FIFO de lotes en inventario con análisis de rotación.

#### Petición
```bash
curl -H "Authorization: Bearer <token>" \
  "http://localhost:5000/api/reportes/lotes-fifo?page=1&per_page=10&estado=activo"
```

#### Parámetros Query
| Parámetro | Tipo | Default | Descripción |
|-----------|------|---------|-------------|
| `page` | int | 1 | Página de resultados |
| `per_page` | int | 10 | Registros por página |
| `estado` | string | - | Filtrar por estado (activo/inactivo) |
| `fecha_desde` | date | - | Filtro de fecha inicio |
| `fecha_hasta` | date | - | Filtro de fecha fin |

#### Respuesta Exitosa (200 OK)
```json
{
  "success": true,
  "data": {
    "lotes": [
      {
        "id": 1,
        "codigo_lote": "LOT-001-2025",
        "producto_id": 5,
        "producto_nombre": "Acero Inoxidable 316L",
        "cantidad_inicial": 1000,
        "cantidad_actual": 850,
        "fecha_entrada": "2025-01-01T10:30:00",
        "fecha_vencimiento": "2026-01-01T23:59:59",
        "edad_dias": 5,
        "rotacion_fifo": "ACTIVO",
        "porcentaje_consumo": 15,
        "dias_para_vencer": 360,
        "ubicacion": "A-01-01"
      }
    ],
    "total": 45,
    "page": 1,
    "pages": 5
  },
  "timestamp": "2026-01-06T16:15:30.123456"
}
```

#### Respuesta Error (401 Unauthorized)
```json
{
  "error": "Acceso denegado",
  "message": "Token inválido o expirado",
  "status": 401
}
```

---

### 2. GET /api/reportes/movimientos-detallados
Retorna historial detallado de movimientos de inventario con trazabilidad.

#### Petición
```bash
curl -H "Authorization: Bearer <token>" \
  "http://localhost:5000/api/reportes/movimientos-detallados?page=1&per_page=20&tipo=entrada"
```

#### Parámetros Query
| Parámetro | Tipo | Default | Descripción |
|-----------|------|---------|-------------|
| `page` | int | 1 | Página de resultados |
| `per_page` | int | 20 | Registros por página |
| `tipo` | string | - | Tipo (entrada/salida/ajuste) |
| `usuario_id` | int | - | Filtrar por usuario |
| `fecha_desde` | date | - | Fecha inicio |
| `fecha_hasta` | date | - | Fecha fin |

#### Respuesta Exitosa (200 OK)
```json
{
  "success": true,
  "data": {
    "movimientos": [
      {
        "id": 1,
        "tipo": "entrada",
        "producto_nombre": "Acero Inoxidable 316L",
        "cantidad": 100,
        "unidad": "kg",
        "ubicacion": "A-01-01",
        "usuario": "juan.perez",
        "fecha": "2026-01-06T14:30:00",
        "referencia": "OC-2025-001",
        "observaciones": "Recibido de proveedor ABC",
        "lote_id": 1
      }
    ],
    "total": 234,
    "page": 1,
    "pages": 12
  },
  "timestamp": "2026-01-06T16:15:30.123456"
}
```

---

### 3. GET /api/reportes/balance-financiero
Retorna análisis financiero del inventario con valorización.

#### Petición
```bash
curl -H "Authorization: Bearer <token>" \
  "http://localhost:5000/api/reportes/balance-financiero"
```

#### Respuesta Exitosa (200 OK)
```json
{
  "success": true,
  "data": {
    "resumen_general": {
      "valor_total_inventario": 250000.50,
      "cantidad_total_unidades": 5000,
      "cantidad_lotes_activos": 45,
      "precio_promedio_unitario": 50.00
    },
    "distribucion_por_categoria": [
      {
        "categoria": "Aceros",
        "cantidad": 2500,
        "valor": 125000.00,
        "porcentaje_valor": 50
      },
      {
        "categoria": "Aluminio",
        "cantidad": 1500,
        "valor": 75000.00,
        "porcentaje_valor": 30
      }
    ],
    "productos_top_5": [
      {
        "nombre": "Acero Inoxidable 316L",
        "valor": 80000.00,
        "cantidad": 1600,
        "margen": 15.5
      }
    ],
    "indicadores_financieros": {
      "rotacion_promedio": 4.2,
      "dias_promedio_stock": 87,
      "costo_almacenamiento_diario": 250.00
    }
  },
  "timestamp": "2026-01-06T16:15:30.123456"
}
```

---

### 4. GET /api/reportes/kpis
Retorna 6 KPIs clave del sistema de inventario.

#### Petición
```bash
curl -H "Authorization: Bearer <token>" \
  "http://localhost:5000/api/reportes/kpis"
```

#### Respuesta Exitosa (200 OK)
```json
{
  "success": true,
  "data": {
    "kpi_rotacion_inventario": {
      "valor": 4.2,
      "unidad": "rotaciones/año",
      "meta": 4.0,
      "estado": "ok",
      "tendencia": "arriba",
      "descripcion": "Velocidad de rotación del inventario"
    },
    "kpi_eficiencia_almacen": {
      "valor": 94.5,
      "unidad": "%",
      "meta": 90,
      "estado": "ok",
      "tendencia": "estable",
      "descripcion": "Utilización del espacio disponible"
    },
    "kpi_precision_inventario": {
      "valor": 99.8,
      "unidad": "%",
      "meta": 99.5,
      "estado": "ok",
      "tendencia": "estable",
      "descripcion": "Exactitud de registros vs. conteo físico"
    },
    "kpi_cumplimiento_requisiciones": {
      "valor": 98.5,
      "unidad": "%",
      "meta": 95,
      "estado": "ok",
      "tendencia": "arriba",
      "descripcion": "Requisiciones completadas a tiempo"
    },
    "kpi_costo_promedio_unitario": {
      "valor": 50.00,
      "unidad": "$/unidad",
      "meta": 52.00,
      "estado": "ok",
      "tendencia": "abajo",
      "descripcion": "Costo promedio ponderado por unidad"
    },
    "kpi_productos_alto_valor": {
      "valor": 8,
      "unidad": "productos",
      "meta": 10,
      "estado": "warning",
      "tendencia": "arriba",
      "descripcion": "Productos con valor > $5000 en stock"
    }
  },
  "timestamp": "2026-01-06T16:15:30.123456"
}
```

### Códigos de Respuesta HTTP

| Código | Significado | Acción |
|--------|-----------|--------|
| 200 | OK | Solicitud exitosa, datos retornados |
| 400 | Bad Request | Parámetros inválidos, revisar query |
| 401 | Unauthorized | Token JWT ausente/inválido |
| 403 | Forbidden | Usuario sin permiso para endpoint |
| 404 | Not Found | Endpoint no existe |
| 500 | Server Error | Error interno, revisar logs |

---

## 📝 Referencia de Funciones JavaScript {#funciones-js}

Ubicación: `static/js/reportes.js` (1,960 líneas)

### 1. cargarTodoNuevosEndpoints()
**Propósito:** Función principal que orquesta la carga de todos los datos.

```javascript
// Llamada automática al cargar la página
cargarTodoNuevosEndpoints()

// Hace 4 requests paralelos con Promise.all()
// Renderiza resultados en UI
```

**Detalles:**
- Llama a `cargarDatosNuevosEndpoints()`
- Renderiza todos los componentes
- Maneja errores con try/catch
- Muestra spinner de carga

---

### 2. cargarDatosNuevosEndpoints()
**Propósito:** Ejecuta 4 requests paralelos a los endpoints.

```javascript
// Retorna Promise con datos de todos los endpoints
const datos = await cargarDatosNuevosEndpoints()

// Estructura retornada:
{
  lotes_fifo: {...},
  movimientos: {...},
  balance: {...},
  kpis: {...}
}
```

**Detalles:**
- Usa `Promise.all()` para paralelismo
- Timeout de 30 segundos por request
- Incluye JWT token en headers
- Maneja JSON parsing

---

### 3. renderizarTablaLotesFIFO(datos)
**Propósito:** Renderiza tabla HTML con lotes FIFO.

```javascript
renderizarTablaLotesFIFO(datos.lotes_fifo)

// Genera:
// - Tabla HTML con 45+ registros
// - Barras de progreso para consumo
// - Colores indicadores (rojo/amarillo/verde)
// - Paginación si hay > 10 lotes
```

**Columnas de la Tabla:**
| Columna | Descripción |
|---------|-------------|
| Código Lote | Identificador único |
| Producto | Nombre del producto |
| Stock | Cantidad disponible |
| Consumo | % consumido (barra) |
| Vencimiento | Días para expirar |
| Estado | ACTIVO/CRÍTICO/PRÓXIMO_VENCER |
| Ubicación | Posición en almacén |

---

### 4. renderizarTablaMoveimientosDetallados(datos)
**Propósito:** Renderiza tabla con historial de movimientos.

```javascript
renderizarTablaMoveimientosDetallados(datos.movimientos)

// Genera:
// - Tabla HTML con historial completo
// - Colores según tipo (entrada/salida)
// - Paginación con 20 registros/página
// - Búsqueda en tiempo real
```

**Filtros Disponibles:**
- Por tipo (Entrada/Salida/Ajuste)
- Por fecha (rango)
- Por usuario
- Por producto

---

### 5. renderizarKPIs(datos)
**Propósito:** Renderiza 6 KPI cards.

```javascript
renderizarKPIs(datos.kpis)

// Genera 6 tarjetas con:
// - Valor actual
// - Meta esperada
// - Indicador de estado (ok/warning/error)
// - Tendencia (arriba/abajo/estable)
// - Descripción
// - Gráfico mini (sparkline)
```

**KPIs Mostrados:**
1. Rotación de Inventario
2. Eficiencia de Almacén
3. Precisión de Inventario
4. Cumplimiento de Requisiciones
5. Costo Promedio Unitario
6. Productos de Alto Valor

---

### 6. renderizarBalance(datos)
**Propósito:** Renderiza análisis financiero.

```javascript
renderizarBalance(datos.balance)

// Genera:
// - Resumen de valor total
// - Distribución por categoría
// - Productos TOP 5
// - Indicadores financieros
// - Gráfico de distribución
```

---

### 7. exportarPDF()
**Propósito:** Exporta reporte actual a PDF.

```javascript
// Click en botón "Exportar PDF"
exportarPDF()

// Usa html2pdf.js (CDN)
// Incluye: tablas, gráficos, estilos
// Nombre: reportes_YYYY-MM-DD_HH-MM.pdf
```

**Detalles:**
- Captura HTML visible
- Aplica estilos CSS
- Añade márgenes
- Configurable (A4, orientación)

---

### 8. exportarExcel()
**Propósito:** Exporta datos a archivo Excel.

```javascript
// Click en botón "Exportar Excel"
exportarExcel()

// Usa xlsx.js (CDN)
// Crea 4 hojas:
// - Lotes FIFO
// - Movimientos
// - Balance
// - KPIs
// Nombre: reportes_YYYY-MM-DD_HH-MM.xlsx
```

**Características:**
- Múltiples hojas (tabs)
- Formateo automático
- Estilos de celda
- Fórmulas automáticas

---

### 9. imprimirReporte()
**Propósito:** Abre diálogo de impresión del navegador.

```javascript
// Click en botón "Imprimir"
imprimirReporte()

// Usa window.print()
// CSS @media print optimizado
// Saltos de página automáticos
```

**Estilos de Impresión:**
- Oculta botones y filtros
- Adapta gráficos a página
- Añade encabezados/pies
- Colores optimizados para B/N

---

## 🐛 Guía de Troubleshooting {#troubleshooting}

### Problema: "Acceso denegado" (401 Unauthorized)

**Causa:** Token JWT inválido o expirado

**Solución:**
```javascript
// 1. Verificar que el usuario está autenticado
if (!localStorage.getItem('access_token')) {
  // Redirigir a /login
  window.location.href = '/login'
}

// 2. Token expirado - hacer login nuevamente
// 3. Verificar header Authorization:
headers: {
  'Authorization': 'Bearer ' + token  // ✓ Formato correcto
}
```

---

### Problema: "Gráficos no se renderizan"

**Causa 1:** Chart.js CDN no cargó

**Solución:**
```html
<!-- Verificar en consola (F12) -->
console.log(typeof Chart)  // Debe ser 'function'

<!-- En reportes.html, verificar: -->
<script src="https://cdn.jsdelivr.net/npm/chart.js@3.9.1/dist/chart.min.js"></script>

<!-- Si falla, usar alternativa: -->
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/3.9.1/chart.min.js"></script>
```

**Causa 2:** Canvas con ID incorrecto

**Solución:**
```javascript
// Verificar que existen los canvas en HTML
document.getElementById('graficoFlujo')        // ✓ Doughnut
document.getElementById('graficoDistribucion')  // ✓ Bar
document.getElementById('graficoEntradas')      // ✓ Line

// Si no existen, crear en reportes.html:
<div class="chart-container">
  <canvas id="graficoFlujo"></canvas>
</div>
```

---

### Problema: "Error en consola: 'datos is undefined'"

**Causa:** Los endpoints retornan datos vacíos

**Solución:**
```javascript
// En cargarDatosNuevosEndpoints(), añadir debug:
console.log('Response lotes:', response_lotes)
console.log('Response movimientos:', response_movimientos)

// Verificar que los endpoints retornan JSON válido:
curl -H "Authorization: Bearer <token>" \
  http://localhost:5000/api/reportes/lotes-fifo

// Si retorna error 404, verificar que endpoint existe en:
// src/routes/reportes.py línea ~3205+
```

---

### Problema: "Tabla no se carga, tabla vacía"

**Causa:** Parámetros de paginación incorrectos

**Solución:**
```javascript
// Verificar parámetros en URL:
// Correcto: /api/reportes/lotes-fifo?page=1&per_page=10
// Incorrecto: /api/reportes/lotes-fifo?page=0  (page debe ser >= 1)

// En backend, verifi car:
page = request.args.get('page', 1, type=int)
if page < 1:
    page = 1  # Validación
```

---

### Problema: "Exportar PDF/Excel no funciona"

**Causa:** CDN de html2pdf/xlsx no cargó

**Solución:**
```html
<!-- Verificar presencia en reportes.html: -->
<script src="https://cdnjs.cloudflare.com/ajax/libs/html2pdf.js/0.10.1/html2pdf.bundle.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/xlsx/0.18.5/xlsx.min.js"></script>

<!-- Si CDN falla, usar alternativa: -->
<script src="https://unpkg.com/html2pdf@0.10.1/dist/html2pdf.bundle.min.js"></script>
<script src="https://unpkg.com/xlsx@0.18.5/dist/xlsx.full.min.js"></script>
```

---

### Problema: "Tiempo de carga muy lento (> 5 segundos)"

**Causa 1:** Muchos registros en BD

**Solución:**
```python
# En src/routes/reportes.py, reducir per_page:
per_page = request.args.get('per_page', 10, type=int)
if per_page > 100:
    per_page = 100  # Límite máximo

# Añadir índices en BD:
class Lote(BaseModel):
    __tablename__ = 'lotes'
    # Índices:
    # CREATE INDEX idx_lote_estado ON lotes(estado)
    # CREATE INDEX idx_lote_fecha ON lotes(fecha_entrada)
```

**Causa 2:** Queries complejas sin optimizar

**Solución:**
```python
# Usar SELECT solo de campos necesarios:
from sqlalchemy import text

# ❌ Incorrecto: traer todos los campos
lotes = Lote.query.all()

# ✅ Correcto: solo campos necesarios
lotes = db.session.query(
    Lote.id,
    Lote.codigo,
    Lote.cantidad_actual,
    Producto.nombre
).join(Producto).limit(per_page).offset((page-1)*per_page).all()
```

---

### Problema: "Error de CORS - cross-origin request blocked"

**Causa:** Servidor no permite requests desde otra origen

**Solución:**
```python
# En app.py, verificar CORS configurado:
from flask_cors import CORS
CORS(app, resources={
    r"/api/*": {
        "origins": ["http://localhost:5000", "https://tudominio.com"],
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})
```

---

## ➕ Cómo Agregar Nuevos Reportes {#nuevos-reportes}

### Paso 1: Crear Endpoint Backend

**Ubicación:** `src/routes/reportes.py`

```python
@reportes_bp.route('/api/reportes/mi-nuevo-reporte', methods=['GET'])
@jwt_required_flexible()
def mi_nuevo_reporte():
    """
    Endpoint para nuevo reporte.
    
    Query Params:
    - page: número de página (default: 1)
    - per_page: registros por página (default: 10)
    - filtro_estado: filtrar por estado
    """
    try:
        # Validación de parámetros
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        filtro = request.args.get('filtro_estado', None)
        
        if page < 1 or per_page < 1 or per_page > 100:
            return {
                'error': 'Parámetros inválidos',
                'message': 'page y per_page deben ser > 0'
            }, 400
        
        # Construir query
        query = MiModelo.query
        
        if filtro:
            query = query.filter_by(estado=filtro)
        
        # Paginación
        paginated = query.paginate(page=page, per_page=per_page)
        
        # Formatear respuesta
        datos = [item.to_dict() for item in paginated.items]
        
        return {
            'success': True,
            'data': {
                'registros': datos,
                'total': paginated.total,
                'page': page,
                'pages': paginated.pages
            },
            'timestamp': datetime.now().isoformat()
        }, 200
        
    except Exception as e:
        app.logger.error(f'Error en mi_nuevo_reporte: {str(e)}')
        return {'error': 'Error interno', 'message': str(e)}, 500
```

### Paso 2: Crear Función JavaScript para Renderizar

**Ubicación:** `static/js/reportes.js`

```javascript
function renderizarMiNuevoReporte(datos) {
    """
    Renderiza HTML para nuevo reporte
    """
    const container = document.getElementById('nuevo-reporte-container');
    
    if (!datos || !datos.registros || datos.registros.length === 0) {
        container.innerHTML = '<p>No hay datos disponibles</p>';
        return;
    }
    
    let html = '<table class="tabla-reporte">';
    html += '<thead><tr>';
    html += '<th>Columna 1</th>';
    html += '<th>Columna 2</th>';
    html += '<th>Columna 3</th>';
    html += '</tr></thead>';
    html += '<tbody>';
    
    datos.registros.forEach(item => {
        html += '<tr>';
        html += `<td>${item.campo1}</td>`;
        html += `<td>${item.campo2}</td>`;
        html += `<td>${item.campo3}</td>`;
        html += '</tr>';
    });
    
    html += '</tbody></table>';
    container.innerHTML = html;
}
```

### Paso 3: Actualizar cargarTodoNuevosEndpoints()

```javascript
async function cargarTodoNuevosEndpoints() {
    try {
        showSpinner();
        
        // Incluir nuevo endpoint
        const response_nuevo = fetch('/api/reportes/mi-nuevo-reporte?page=1', {
            headers: { 'Authorization': 'Bearer ' + token }
        });
        
        const [resp1, resp2, resp3, resp4, respNuevo] = await Promise.all([
            fetch('/api/reportes/lotes-fifo', headers),
            fetch('/api/reportes/movimientos-detallados', headers),
            fetch('/api/reportes/balance-financiero', headers),
            fetch('/api/reportes/kpis', headers),
            response_nuevo  // ← NUEVO
        ]);
        
        const datos = {
            lotes_fifo: await resp1.json(),
            movimientos: await resp2.json(),
            balance: await resp3.json(),
            kpis: await resp4.json(),
            nuevo_reporte: await respNuevo.json()  // ← NUEVO
        };
        
        // Renderizar
        renderizarMiNuevoReporte(datos.nuevo_reporte);
        
        hideSpinner();
    } catch (error) {
        console.error('Error:', error);
        showError('No se pudieron cargar los datos');
    }
}
```

### Paso 4: Actualizar Template HTML

**Ubicación:** `templates/modules/reportes.html`

```html
<!-- Agregar tab para nuevo reporte -->
<div class="tab-pane" id="nuevo-reporte-tab">
    <h3>Mi Nuevo Reporte</h3>
    <div id="nuevo-reporte-container">
        <!-- Se carga dinámicamente con JavaScript -->
    </div>
</div>

<!-- Agregar botón en navegación tabs -->
<button onclick="mostrarTab('nuevo-reporte-tab')">Mi Nuevo Reporte</button>
```

### Paso 5: Crear Test para Validar

**Ubicación:** `tests/test_reportes_endpoints.py`

```python
class TestMiNuevoReporte:
    
    def test_mi_nuevo_reporte_endpoint_exists(self, client):
        """Verifica que endpoint existe"""
        response = client.get('/api/reportes/mi-nuevo-reporte')
        assert response.status_code in [200, 401]  # 401 = auth required
    
    def test_mi_nuevo_reporte_with_auth(self, client):
        """Verifica que retorna datos con auth"""
        token = login(client)
        headers = {'Authorization': f'Bearer {token}'}
        
        response = client.get('/api/reportes/mi-nuevo-reporte', 
                            headers=headers)
        assert response.status_code == 200
        
        data = response.get_json()
        assert 'success' in data
        assert data['success'] == True
        assert 'data' in data
```

---

## 🚀 Deployment a Producción {#deployment}

### Pre-requisitos
- Servidor Linux/Ubuntu 20.04 LTS
- Python 3.9+
- PostgreSQL 13+
- Nginx
- Gunicorn

### Paso 1: Preparar Código para Producción

```bash
# 1. Crear archivo .env con configuración producción
cat > .env << 'EOF'
FLASK_ENV=production
DATABASE_URL=postgresql://user:pass@localhost:5432/almacen_pinfra
JWT_SECRET_KEY=<generar-clave-aleatoria-segura>
SECRET_KEY=<otra-clave-aleatoria-segura>
DEBUG=False
EOF

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Ejecutar migrations de BD
flask db upgrade

# 4. Compilar assets (si aplica)
npm run build  # Si hay assets frontend
```

### Paso 2: Configurar Gunicorn

```bash
# Crear archivo gunicorn_config.py
cat > gunicorn_config.py << 'EOF'
import multiprocessing

bind = "0.0.0.0:8000"
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"
max_requests = 1000
max_requests_jitter = 100
timeout = 60
keepalive = 2
EOF

# Iniciar servidor
gunicorn --config gunicorn_config.py app:app
```

### Paso 3: Configurar Nginx

```nginx
# /etc/nginx/sites-available/almacen-pinfra

upstream almacen_app {
    server 127.0.0.1:8000;
    keepalive 32;
}

server {
    listen 80;
    server_name tu-dominio.com www.tu-dominio.com;
    
    # Redirigir HTTP → HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name tu-dominio.com www.tu-dominio.com;
    
    # SSL Certificates
    ssl_certificate /etc/letsencrypt/live/tu-dominio.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/tu-dominio.com/privkey.pem;
    
    # Optimizaciones SSL
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    
    # Limits
    client_max_body_size 10M;
    
    # Proxy a Gunicorn
    location / {
        proxy_pass http://almacen_app;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_buffering off;
    }
    
    # Compresión
    gzip on;
    gzip_types text/plain text/css text/javascript application/json;
    gzip_min_length 1000;
}
```

### Paso 4: Configurar Systemd Service

```ini
# /etc/systemd/system/almacen-pinfra.service

[Unit]
Description=Almacén PINFRA Flask Application
After=network.target

[Service]
Type=notify
User=www-data
WorkingDirectory=/home/www-data/almacen-pinfra
ExecStart=/home/www-data/almacen-pinfra/venv/bin/gunicorn \
    --config gunicorn_config.py app:app
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
# Activar servicio
sudo systemctl daemon-reload
sudo systemctl enable almacen-pinfra
sudo systemctl start almacen-pinfra

# Ver estado
sudo systemctl status almacen-pinfra
```

### Paso 5: Configurar Logging y Monitoreo

```python
# src/config.py

import logging
from logging.handlers import RotatingFileHandler

# Logging a archivo
if not app.debug:
    file_handler = RotatingFileHandler(
        '/var/log/almacen-pinfra/app.log',
        maxBytes=10485760,  # 10MB
        backupCount=10
    )
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [%(pathname)s:%(lineno)d]'
    ))
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)
```

### Paso 6: Monitoreo de Aplicación

```bash
# Instalar monitoreo
pip install prometheus-flask-exporter

# En app.py
from prometheus_flask_exporter import PrometheusMetrics
metrics = PrometheusMetrics(app)

# Acceder a métricas en /metrics
# Configurar Prometheus para scrape: http://localhost:8000/metrics
```

---

## 🔧 Mantenimiento y Monitoreo {#mantenimiento}

### Checklists Diarios

**Cada Mañana:**
```bash
# 1. Verificar que app está arriba
curl -H "Authorization: Bearer $(curl -s -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin"}' | jq '.access_token')" \
  http://localhost:5000/api/reportes/lotes-fifo

# 2. Revisar logs
tail -f /var/log/almacen-pinfra/app.log

# 3. Verificar espacio en disco
df -h | grep /var
```

### Checklists Semanales

**Cada Lunes:**
```bash
# 1. Backup de BD
pg_dump almacen_pinfra > backup-$(date +%Y%m%d).sql
gzip backup-*.sql

# 2. Análisis de rendimiento
# Ver queries más lentas
SELECT query, mean_exec_time 
FROM pg_stat_statements 
ORDER BY mean_exec_time DESC LIMIT 10;

# 3. Limpiar logs antiguos
find /var/log/almacen-pinfra -name "*.log.*" -mtime +30 -delete
```

### Checklists Mensuales

**Primer Viernes del Mes:**
```bash
# 1. Actualizar dependencias
pip list --outdated
pip install --upgrade -r requirements.txt

# 2. Ejecutar tests completos
pytest --cov=src/ tests/

# 3. Análisis de seguridad
bandit -r src/  # Detectar vulnerabilidades
safety check    # Verificar dependencias vulnerables

# 4. Optimizar índices BD
VACUUM ANALYZE;
REINDEX DATABASE almacen_pinfra;
```

### Alertas a Configurar

```yaml
# prometheus-alerts.yml

groups:
  - name: almacen_pinfra
    rules:
      
      # Alerta 1: Tasa de error alta
      - alert: HighErrorRate
        expr: rate(flask_http_request_total{status=~"5.."}[5m]) > 0.05
        for: 5m
        annotations:
          summary: "Alta tasa de errores"
          description: "{{ $value }}% de requests retornando 5xx"
      
      # Alerta 2: Latencia alta
      - alert: HighLatency
        expr: histogram_quantile(0.95, flask_http_request_duration_seconds) > 1
        for: 5m
        annotations:
          summary: "Latencia alta (p95 > 1s)"
      
      # Alerta 3: Memoria baja
      - alert: LowDiskSpace
        expr: node_filesystem_avail_bytes / node_filesystem_size_bytes < 0.1
        annotations:
          summary: "Espacio en disco bajo"
```

---

## ❓ Preguntas Frecuentes {#faq}

### P: ¿Cuántos registros pueden almacenarse?
**R:** SQLite soporta hasta 2GB por default. PostgreSQL (producción) puede almacenar terabytes. Para >1M registros, usar PostgreSQL.

### P: ¿Cuál es el tiempo de respuesta esperado?
**R:** Con 10,000 registros y WiFi normal:
- Lotes FIFO: 100-300ms
- Movimientos: 200-400ms
- Balance: 150-300ms
- KPIs: 100-200ms
- **Total con 3 gráficos: 2-3 segundos**

### P: ¿Cómo hago backup de los datos?
**R:**
```bash
# Backup SQL
pg_dump almacen_pinfra -U postgres > backup.sql

# Backup con compresión
pg_dump almacen_pinfra -U postgres | gzip > backup-$(date +%Y%m%d).sql.gz

# Programar en cron (cada día a las 2 AM)
0 2 * * * pg_dump almacen_pinfra -U postgres | gzip > /backups/db-$(date +\%Y\%m\%d).sql.gz
```

### P: ¿Cómo veo los errores?
**R:**
```bash
# En producción
tail -f /var/log/almacen-pinfra/app.log | grep ERROR

# En desarrollo
python app.py  # Ve errores en consola directamente
```

### P: ¿Puedo cambiar el diseño de los gráficos?
**R:** Sí, edita `static/js/reportes.js` línea ~1200:
```javascript
const ctx = document.getElementById('graficoFlujo').getContext('2d');
new Chart(ctx, {
    type: 'doughnut',  // ← Cambiar a 'pie', 'line', 'bar'
    data: {...},
    options: {...}
});
```

### P: ¿Cómo agrego un nuevo usuario?
**R:**
```bash
# En aplicación (desde admin)
python
>>> from app import app, db
>>> from src.models import Usuario
>>> with app.app_context():
...     user = Usuario(codigo='USR002', username='nuevo', nombre='Nuevo User')
...     user.set_password('temp123')
...     db.session.add(user)
...     db.session.commit()
```

### P: ¿Dónde guardé mi token JWT?
**R:** Se almacena en `localStorage` del navegador:
```javascript
// Acceder desde consola
localStorage.getItem('access_token')

// Limpiar
localStorage.removeItem('access_token')
```

---

## 📞 Soporte y Contacto

**Para reportar bugs:**
```
1. Reproducir el error
2. Guardar logs (app.log)
3. Captura de pantalla
4. Crear issue en repositorio
```

**Contacto del Equipo:**
- Tech Lead: francisco@empresa.com
- DevOps: devops@empresa.com
- QA: qa@empresa.com

---

**Documentación Actualizada:** 6 de Enero, 2026  
**Versión:** 1.0  
**Status:** ✅ PRODUCCIÓN
