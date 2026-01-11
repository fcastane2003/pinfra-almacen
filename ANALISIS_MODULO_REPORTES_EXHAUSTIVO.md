# ANÁLISIS EXHAUSTIVO DEL MÓDULO DE REPORTES
## "La Cara de la Moneda" del Sistema FIFO

**Fecha:** 6 de Enero 2026  
**Versión:** 1.0 - Análisis Completo

---

## 🎯 RESUMEN EJECUTIVO

El módulo de reportes es **la interfaz de visualización más crítica** del sistema. Actualmente tiene:
- ✅ Estructura HTML/JS base presente
- ❌ Botones no funcionales (EXPORTAR, IMPRIMIR, REFRESCAR, CONTRAER)
- ⚠️ Endpoints incompletos en backend
- 🔴 Falta de integración de datos desde Facturas y Órdenes de Compra

---

## 📊 ANÁLISIS COMPARATIVO: ANTERIOR vs ACTUAL

### ANTERIOR (datos_iniciales/REPORTES) - MEJOR DISEÑO ✅
```
reportes.html          → Template base con filtros y stats
reportes.js            → Lógica de gráficos y datos
reportes_mejorado.html → Versión mejorada con TABs
reportes-avanzado.js   → Análisis PEPS/FIFO, Flujos, KPIs
```

**FORTALEZAS DEL ANTERIOR:**
1. **TAB Navigation clara:** Resumen → PEPS/FIFO → Flujo Suministro → Ciclo Vida → KPIs
2. **Múltiples gráficos:** Stock por categoría, Valor, Movimientos, Tendencias
3. **KPIs gerenciales:** Productos activos, Valor inventario, Stock crítico
4. **Endpoints bien definidos:** /api/reportes/resumen, /api/reportes/movimientos, etc.
5. **Funciones de exportación:** PDF y Excel con formato corporativo

### ACTUAL (templates/modules/reportes.html) - ESTRUCTURA INCOMPLETA ⚠️
```
TABs presentes:
- Datos detallados
- Gráficos
- Timeline
- Auditoría
- Balance Financiero
- Requisiciones Entregadas
- KPIs
```

**PROBLEMAS ACTUALES:**
1. ❌ No hay integración con datos de Facturas/Órdenes de Compra
2. ❌ Botones EXPORTAR, IMPRIMIR, REFRESCAR, CONTRAER no funcionan
3. ❌ No hay JavaScript para manejar los datos
4. ❌ KPIs no se actualizan
5. ❌ No hay gráficos renderizados
6. ❌ Timeline vacío

---

## 🗂️ FUENTES DE DATOS POR SECCIÓN

### 1. **DATOS DETALLADOS** (Tabla LOTES FIFO)
```
┌─────────────────────────────────────────────────┐
│ LOTE-PRO-20251207-001  57  06/12/2025  19      │
└─────────────────────────────────────────────────┘
```

**ORIGEN DE DATOS:**
- **Tabla:** `factura` (con detalle_factura)
- **Campos necesarios:**
  - `numero_factura` → ID del lote
  - `cantidad` → Cantidad entrante
  - `fecha` → Fecha de entrada
  - `distribuido` → Cantidad salida (de movimientos FIFO)

**Consulta SQL recomendada:**
```python
SELECT 
    f.numero_factura as lote_id,
    p.nombre as producto,
    df.cantidad as cantidad_entrada,
    SUM(CASE WHEN m.tipo='SALIDA' THEN m.cantidad ELSE 0 END) as distribuido,
    f.fecha as fecha_entrada,
    df.cantidad - COALESCE(SUM(CASE WHEN m.tipo='SALIDA' THEN m.cantidad ELSE 0 END), 0) as disponible
FROM factura f
JOIN detalle_factura df ON f.id = df.factura_id
JOIN producto p ON df.producto_id = p.id
LEFT JOIN movimiento_inventario m ON m.referencia_id = f.id AND m.referencia_tipo = 'factura'
GROUP BY f.id, df.producto_id
ORDER BY f.fecha DESC
```

---

### 2. **GRÁFICOS** (Visualizaciones clave)

#### 2.1 Distribución de Stock por Lote
**Tipo:** Gráfico de Barras  
**Datos:**
```
LOTE-PRO-20251207-001: 57 unidades
  ├─ Distribuidas: 38 (66.7%)
  └─ Disponibles: 19 (33.3%)
```
**Origen:** MovimientoInventario + Factura

#### 2.2 Evolución de Inventario
**Tipo:** Gráfico de Líneas (Tendencia)  
**Datos por fecha:**
```
Semana 1: 500 unidades
Semana 2: 450 unidades
Semana 3: 380 unidades
```
**Origen:** GROUP BY DATE(fecha) en MovimientoInventario

#### 2.3 Costo de Lotes (Valor monetario)
**Tipo:** Gráfico de Pie  
**Datos:**
```
Lote A: $5,000 (25%)
Lote B: $8,000 (40%)
Lote C: $7,000 (35%)
```
**Origen:** cantidad * precio_unitario desde Factura

#### 2.4 Rotación de Productos (FIFO)
**Tipo:** Heatmap  
**Datos:** Tiempo desde entrada hasta salida
**Origen:** MAX(fecha_salida) - MIN(fecha_entrada)

---

### 3. **TIMELINE** (Historial cronológico)

**Evento típico:**
```
[06/12/2025 10:30] ENTRADA
  Factura: FAC-2025-001234
  Lote: LOTE-PRO-20251207-001
  Producto: Cemento 50kg
  Cantidad: 57 unidades
  Precio: $85.50 c/u
  
[10/12/2025 14:15] SALIDA (REQUISICIÓN)
  Requisición: REQ-2025-0045
  Lote: LOTE-PRO-20251207-001
  Producto: Cemento 50kg
  Cantidad: 19 unidades
  Destino: Obra A
```

**Origen de datos:**
- **Para ENTRADA:** Tabla `factura` + `detalle_factura`
- **Para SALIDA:** Tabla `requisicion` + `movimiento_inventario` (con referencia_id a requisición)

---

### 4. **AUDITORÍA** (Trazabilidad completa)

**Registro de auditoría:**
```
┌──────────────────────────────────────────────────────┐
│ ID: 12345                                            │
│ Timestamp: 06/12/2025 10:30:45                       │
│ Acción: CREAR_FACTURA                               │
│ Usuario: juan.gomez                                  │
│ Tabla: factura                                       │
│ Registro ID: 567                                     │
│ Cambios:                                             │
│   numero_factura: FAC-2025-001234                    │
│   proveedor_id: 45                                   │
│   fecha: 2025-12-06                                  │
│   estado: RECIBIDA                                   │
│ IP: 192.168.1.100                                    │
│ Resultado: ÉXITO                                     │
└──────────────────────────────────────────────────────┘
```

**Origen:** Tabla `audit_log` (si existe) o registros de compliance_service

---

### 5. **BALANCE FINANCIERO** (Estado Económico)

**Resumen:**
```
ENTRADAS:
  Total facturado (costo): $145,000.00
  Cantidad de órdenes: 12
  Promedio por orden: $12,083.33

SALIDAS:
  Total distribuido (costo): $98,500.00
  Cantidad de requisiciones: 45
  Promedio por requisición: $2,188.89

INVENTARIO ACTUAL:
  Valor en almacén: $46,500.00
  Unidades en stock: 234
  Costo promedio unitario: $198.72

MARGEN/VARIACIÓN:
  Diferencia: $0.00 (0%)
  Estado: ✅ Equilibrado
```

**Fórmulas:**
```
Valor Entradas = SUM(cantidad * precio_unitario) desde Factura
Valor Salidas = SUM(cantidad * costo_unitario) desde MovimientoInventario
Valor Stock = SUM(stock_actual * costo_promedio) desde Producto
Equilibrio = (Entradas - Salidas - Stock) = 0
```

---

### 6. **REQUISICIONES ENTREGADAS** (Status operativo)

**Tabla:**
```
┌──────────────┬────────────┬──────────┬────────────┬──────────┐
│ REQ-2025-001 │ Cemento    │ 50 uds   │ 06/12/2025 │ ✅ OK    │
│ REQ-2025-002 │ Arena fina │ 100 uds  │ 07/12/2025 │ ⏳ 80%   │
│ REQ-2025-003 │ Grava      │ 75 uds   │ 08/12/2025 │ ❌ FALTA │
└──────────────┴────────────┴──────────┴────────────┴──────────┘
```

**Origen:** 
- `requisicion` table + estado
- `movimiento_inventario` WHERE tipo='SALIDA'
- Comparar cantidad solicitada vs distribuida

---

### 7. **KPIs** (Indicadores clave)

| KPI | Fórmula | Rango Óptimo | Origen |
|-----|---------|--------------|--------|
| **Rotación Inventario** | Salidas / Promedio Stock | >4x/año | MovimientoInventario |
| **Días Inventario** | 365 / Rotación | <90 días | Calculado |
| **Cumplimiento FIFO** | Salidas en orden / Total salidas | >95% | Auditoría FIFO |
| **Precisión Inventario** | Stock real / Stock sistema | >99% | Física vs Sistema |
| **Tasa Entrega** | Requisiciones completadas / Total | >90% | Requisicion |
| **Costo Promedio** | Valor stock / Cantidad | Variable | Producto |

---

## 🎨 ARQUITECTURA RECOMENDADA DE DASHBOARD

### ESTRUCTURA JERÁRQUICA

```
DASHBOARD REPORTES
├── 📊 RESUMEN EJECUTIVO (Landing)
│   ├── KPIs Principal (4 tarjetas)
│   │   ├── Total Lotes Activos
│   │   ├── Valor Total Inventario
│   │   ├── Stock Crítico
│   │   └── Eficiencia FIFO
│   ├── Gráficos Mini (3 gráficos)
│   │   ├── Tendencia últimas 30 días
│   │   ├── Distribución por categoría
│   │   └── Top 5 productos
│   └── Últimos movimientos (tabla scrollable)
│
├── 📋 DATOS DETALLADOS
│   ├── Filtros avanzados
│   │   ├── Rango de fechas
│   │   ├── Por producto/lote/usuario
│   │   ├── Por estado
│   │   └── Por categoría
│   └── Tabla interactiva (DataTables)
│       ├── Lote ID | Producto | Entrada | Distribuido | Disponible | Estado
│       ├── Búsqueda en tiempo real
│       ├── Ordenamiento
│       └── Paginación
│
├── 📈 GRÁFICOS AVANZADOS
│   ├── Distribución Stock por Lote (Bar Chart)
│   ├── Evolución Inventario (Line Chart)
│   ├── Costo de Lotes (Pie Chart)
│   ├── Rotación FIFO (Heatmap)
│   └── Comparativo Entradas vs Salidas (Area Chart)
│
├── ⏱️ TIMELINE
│   ├── Vista vertical de eventos
│   ├── Filtro por tipo (ENTRADA/SALIDA)
│   ├── Iconos por tipo de movimiento
│   └── Detalles expandibles
│
├── 🔐 AUDITORÍA
│   ├── Log de cambios
│   ├── Quién, cuándo, qué
│   ├── IP y navegador
│   └── Estados anterior/posterior
│
├── 💰 BALANCE FINANCIERO
│   ├── Resumen entradas/salidas
│   ├── Valor actual stock
│   ├── Gráfico de flujo de caja
│   └── Alertas de variación
│
├── 📦 REQUISICIONES
│   ├── Estado de entregas
│   ├── % de cumplimiento
│   ├── Requisiciones pendientes
│   └── Historial
│
└── 🎯 KPIs AVANZADOS
    ├── Rotación Inventario
    ├── Cumplimiento FIFO
    ├── Precisión Inventario
    ├── Tasa Entrega
    ├── Tendencias (sparklines)
    └── Alertas de desviación
```

---

## 🛠️ STACK TECNOLÓGICO RECOMENDADO

### Frontend
```javascript
// Gráficos
- Chart.js 4.x (rápido, responsivo, FIFO optimizado)
- ApexCharts (opcional, gráficos avanzados)

// Timeline
- vis-timeline (cronología profesional)
- o horizontal scroll customizado

// Tablas
- DataTables.js (filtros, búsqueda, paginación)
- o Bootstrap Tables

// Exportación
- XLSX.js (Excel)
- jsPDF + html2canvas (PDF)
- Tabla HTML copy-paste
```

### Backend (Python Flask)
```python
# Ya en el proyecto:
- Flask
- SQLAlchemy
- JWT para autenticación
- reportlab para PDF (ya existe)
- openpyxl para Excel (ya existe)

# Agregar:
- Pandas para análisis de datos
- Caching con Redis (opcional)
```

---

## 🔴 PROBLEMAS ACTUALES Y SOLUCIONES

### 1. BOTÓN "EXPORTAR" ❌

**Problema:** No funciona
**Causa:** No hay función JavaScript `exportarReportePDF()` o similar
**Solución:**

```javascript
// Agregar a reportes.js
async function btnExportarClick() {
    const formato = confirm('¿Exportar como PDF (OK) o Excel (Cancelar)?');
    if (formato) {
        exportarPDF();
    } else {
        exportarExcel();
    }
}

async function exportarPDF() {
    try {
        const response = await fetch('/api/reportes/exportar-pdf', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            },
            body: JSON.stringify({
                filtros: obtenerFiltrosActuales(),
                tab_activo: getTabActivo()
            })
        });
        
        if (response.ok) {
            const blob = await response.blob();
            descargarArchivo(blob, 'reporte_' + new Date().toISOString() + '.pdf');
        }
    } catch (error) {
        mostrarError('Error al exportar: ' + error.message);
    }
}

async function exportarExcel() {
    // Similar a exportarPDF
}

function descargarArchivo(blob, nombre) {
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = nombre;
    a.click();
    window.URL.revokeObjectURL(url);
}
```

---

### 2. BOTÓN "IMPRIMIR" ❌

**Problema:** No funciona
**Solución:**

```javascript
function btnImprimirClick() {
    window.print();
    // CSS media print en HTML
}
```

**CSS a agregar en base.html:**
```css
@media print {
    .btn-group, #btnExportar, #btnImprimir, #btnRefrescar {
        display: none !important;
    }
    .card { page-break-inside: avoid; }
}
```

---

### 3. BOTÓN "REFRESCAR" ❌

**Problema:** No carga datos nuevos
**Solución:**

```javascript
function btnRefrescarClick() {
    document.getElementById('spinner').style.display = 'block';
    cargarDatos()
        .then(() => {
            mostrarNotificacion('Datos actualizados', 'success');
        })
        .catch(err => mostrarNotificacion('Error al actualizar', 'danger'))
        .finally(() => {
            document.getElementById('spinner').style.display = 'none';
        });
}

async function cargarDatos() {
    const tabActivo = getTabActivo();
    switch(tabActivo) {
        case 'tabDatos': return cargarDatosDetallados();
        case 'tabGraficos': return cargarGraficos();
        case 'tabTimeline': return cargarTimeline();
        // etc.
    }
}
```

---

### 4. BOTÓN "CONTRAER" / TOGGLE FILTROS ⚠️

**Problema:** Toggle de panel filtros no funciona
**Solución:**

```javascript
document.getElementById('toggleFiltros').addEventListener('click', function(e) {
    e.preventDefault();
    const panel = document.getElementById('panelFiltros');
    const icon = this.querySelector('i');
    
    if (panel.style.display === 'none') {
        panel.style.display = 'block';
        icon.classList.remove('fa-chevron-down');
        icon.classList.add('fa-chevron-up');
    } else {
        panel.style.display = 'none';
        icon.classList.remove('fa-chevron-up');
        icon.classList.add('fa-chevron-down');
    }
});
```

---

## 📡 ENDPOINTS BACKEND REQUERIDOS

### Endpoints que DEBEN existir

```python
# Resumen general
GET /api/reportes/resumen
  Retorna: {
    "total_lotes": 45,
    "cantidad_total": 5230,
    "distribuido": 3450,
    "disponible": 1780,
    "valor_inventario": 245000.00,
    "stock_critico": 12,
    "fecha_actualizacion": "2025-12-06T14:30:00"
  }

# Datos detallados (LOTES FIFO)
GET /api/reportes/lotes-fifo?fecha_desde=X&fecha_hasta=Y&producto_id=Z
  Retorna: {
    "data": [
      {
        "id": "LOTE-PRO-20251207-001",
        "producto": "Cemento 50kg",
        "producto_id": 5,
        "cantidad_entrada": 57,
        "fecha_entrada": "2025-12-06",
        "distribuido": 38,
        "disponible": 19,
        "estado": "parcial",
        "precio_unitario": 85.50,
        "valor_total": 4873.50,
        "factura_id": 123,
        "proveedor": "Cementos México"
      },
      ...
    ]
  }

# Movimientos con trazabilidad
GET /api/reportes/movimientos?tipo=ENTRADA|SALIDA&filtros...
  Retorna: [
    {
      "id": 5432,
      "tipo": "ENTRADA",
      "fecha": "2025-12-06T10:30:00",
      "producto": "Cemento",
      "cantidad": 57,
      "lote": "LOTE-PRO-20251207-001",
      "referencia": "FAC-2025-001234",
      "usuario": "juan.gomez",
      "costo_unitario": 85.50
    },
    {
      "id": 5433,
      "tipo": "SALIDA",
      "fecha": "2025-12-10T14:15:00",
      "producto": "Cemento",
      "cantidad": 19,
      "lote": "LOTE-PRO-20251207-001",
      "referencia": "REQ-2025-0045",
      "usuario": "maria.lopez",
      "destino": "Obra A"
    }
  ]

# Gráficos
GET /api/reportes/graficos/stock-por-lote
GET /api/reportes/graficos/evolucion-inventario
GET /api/reportes/graficos/costo-lotes
GET /api/reportes/graficos/rotacion-fifo

# Balance financiero
GET /api/reportes/balance-financiero?periodo=30d
  Retorna: {
    "entradas": {
      "total_facturado": 145000.00,
      "cantidad_ordenes": 12,
      "promedio": 12083.33
    },
    "salidas": {
      "total_distribuido": 98500.00,
      "cantidad_requisiciones": 45,
      "promedio": 2188.89
    },
    "inventario": {
      "valor_actual": 46500.00,
      "unidades": 234,
      "costo_promedio": 198.72
    },
    "equilibrio": 0.00
  }

# Requisiciones
GET /api/reportes/requisiciones-estado
  Retorna: [
    {
      "numero": "REQ-2025-001",
      "producto": "Cemento",
      "cantidad": 50,
      "fecha": "2025-12-06",
      "estado": "ENTREGADA",
      "% completado": 100,
      "lote_usado": "LOTE-PRO-20251207-001"
    }
  ]

# KPIs
GET /api/reportes/kpis
  Retorna: {
    "rotacion_inventario": 4.2,
    "dias_inventario": 86,
    "cumplimiento_fifo": 97.5,
    "precision_inventario": 99.8,
    "tasa_entrega": 92.3,
    "costo_promedio": 198.72
  }

# Auditoría
GET /api/reportes/auditoria?limite=100
  Retorna: [
    {
      "id": 12345,
      "timestamp": "2025-12-06T10:30:45",
      "accion": "CREAR_FACTURA",
      "usuario": "juan.gomez",
      "tabla": "factura",
      "registro_id": 567,
      "ip": "192.168.1.100",
      "resultado": "ÉXITO"
    }
  ]

# Exportar
POST /api/reportes/exportar-pdf
  Body: { "filtros": {...}, "tab_activo": "..." }
  Retorna: PDF binario

POST /api/reportes/exportar-excel
  Body: { "filtros": {...}, "tab_activo": "..." }
  Retorna: Excel binario
```

---

## 📋 CHECKLIST DE IMPLEMENTACIÓN

### Fase 1: Datos (Backend)
- [ ] Verificar que Factura → MovimientoInventario crea registros correctamente
- [ ] Crear endpoint `/api/reportes/lotes-fifo`
- [ ] Crear endpoint `/api/reportes/movimientos-trazabilidad`
- [ ] Crear endpoint `/api/reportes/balance-financiero`
- [ ] Crear endpoint `/api/reportes/requisiciones-estado`
- [ ] Crear endpoint `/api/reportes/kpis`
- [ ] Implementar auditoría (audit_log table)

### Fase 2: Frontend Básico
- [ ] Agregar Chart.js a base.html
- [ ] Crear reportes.js con funciones base
- [ ] Implementar cargarDatos() y DATAiniciales
- [ ] Hacer funcional el TAB switching
- [ ] Agregar filtros básicos

### Fase 3: Botones
- [ ] [ ] Botón REFRESCAR → cargarDatos()
- [ ] Botón CONTRAER → toggle panelFiltros
- [ ] Botón IMPRIMIR → window.print()
- [ ] Botón EXPORTAR → exportarPDF/Excel

### Fase 4: Gráficos
- [ ] Stock por lote (Bar)
- [ ] Evolución inventario (Line)
- [ ] Costo de lotes (Pie)
- [ ] Rotación FIFO (Heatmap)

### Fase 5: Timeline y Auditoría
- [ ] Timeline con vis-timeline
- [ ] Tabla de auditoría con filtros

### Fase 6: Polish
- [ ] Validación de filtros
- [ ] Manejo de errores
- [ ] Notificaciones toast
- [ ] Loading spinners
- [ ] Responsive design

---

## 🎨 PROPUESTA VISUAL

### Colores por elemento:

```
ENTRADAS       → Verde (#28A745)
SALIDAS        → Rojo (#DC3545)
DISPONIBLE     → Azul (#007BFF)
CRÍTICO        → Amarillo (#FFC107)
SINCRONIZADO   → Gris (#6C757D)
```

### Iconografía:

```
Lotes          → 📦 fas-boxes
Movimientos    → 🔄 fas-exchange-alt
Gráficos       → 📊 fas-chart-bar
Timeline       → ⏱️  fas-timeline
Auditoría      → 🔐 fas-shield-alt
Balance        → 💰 fas-dollar-sign
KPIs           → 🎯 fas-tachometer-alt
```

---

## 🔗 RELACIÓN DE DATOS

```
FACTURA (entrada de lote)
    ├─ DETALLE_FACTURA (cantidad por producto)
    │   └─ PRODUCTO (información de artículo)
    │       └─ MOVIMIENTO_INVENTARIO (cambios de stock)
    │           └─ REQUISICIÓN (destino de salida)
    │               └─ USUARIO (quién solicitó)
    │
    └─ PROVEEDOR (origen del lote)
        └─ USUARIO (quien capturó factura)
        
MOVIMIENTO_INVENTARIO (traza de cambio)
    ├─ TIPO: ENTRADA | SALIDA
    ├─ REFERENCIA: factura_id | requisicion_id
    └─ AUDIT_LOG (registro de quién hizo qué)
```

---

## 📞 RECOMENDACIÓN FINAL

### Estructura Propuesta (MEJOR DISEÑO):

**HTML Template (reportes.html):**
```html
<!-- Mantener la estructura actual pero mejorar -->
<!-- TABs que funcionan: Resumen → Datos → Gráficos → Timeline → Auditoría → Balance → Requisiciones → KPIs -->
```

**JavaScript (reportes.js):**
```javascript
// Modular, 4 funciones principales:
1. cargarDatos() - fetch desde endpoints
2. renderGraficos() - Chart.js
3. renderTabla() - DataTables
4. actualizarKPIs() - cambiar números
```

**Backend (reportes.py):**
```python
# 8 endpoints principales:
1. GET /api/reportes/resumen
2. GET /api/reportes/lotes-fifo
3. GET /api/reportes/movimientos
4. GET /api/reportes/graficos/*
5. GET /api/reportes/balance-financiero
6. GET /api/reportes/requisiciones-estado
7. GET /api/reportes/kpis
8. POST /api/reportes/exportar-*
```

---

**Este módulo es tu "vitrina" del sistema. Merece la máxima atención visual y funcional.** 🎪

