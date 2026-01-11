# 🧠 MAPA MENTAL - SOLUCIÓN DEL MÓDULO REPORTES

## ESTRUCTURA GENERAL

```
MÓDULO REPORTES
│
├─ 📊 INTERFAZ (HTML)
│  ├─ 7 TABs (Datos, Gráficos, Timeline, Auditoría, Balance, Requisiciones, KPIs)
│  ├─ 4 Botones (Refrescar, Contraer, Imprimir, Exportar)
│  ├─ 4 KPI Cards (lotes, cantidad, distribuido, disponible)
│  ├─ Panel Filtros (fecha desde/hasta, producto)
│  └─ Canvas para gráficos (3 gráficos)
│
├─ 🔧 LÓGICA (JavaScript)
│  ├─ cargarDatos()
│  │  └─ Fetch paralelo a 4 endpoints
│  │
│  ├─ renderizarTablaDatos()
│  │  └─ Actualizar TAB "Datos"
│  │
│  ├─ renderizarGraficos()
│  │  ├─ Gráfico 1: Distribución (Doughnut)
│  │  ├─ Gráfico 2: Productos (Bar)
│  │  └─ Gráfico 3: Entradas/Salidas (Line)
│  │
│  ├─ renderizarTimeline()
│  │  └─ Mostrar eventos cronológicos
│  │
│  ├─ actualizarKPIs()
│  │  └─ Actualizar 4 números
│  │
│  ├─ exportarDatos()
│  │  ├─ PDF
│  │  └─ Excel
│  │
│  ├─ manejarFiltros()
│  │  └─ Validar cambios
│  │
│  └─ Listeners
│     ├─ Click "Refrescar"
│     ├─ Click "Contraer"
│     ├─ Click "Imprimir"
│     ├─ Click "Exportar"
│     └─ Change en filtros
│
├─ 🌐 API (Python Flask)
│  ├─ GET /api/reportes/lotes-fifo
│  │  └─ Retorna: Tabla lotes con cantidades
│  │
│  ├─ GET /api/reportes/movimientos-detallados
│  │  └─ Retorna: Timeline ordenado por fecha DESC
│  │
│  ├─ GET /api/reportes/balance-financiero
│  │  └─ Retorna: Entradas, Salidas, Stock
│  │
│  └─ GET /api/reportes/kpis
│     └─ Retorna: 6 métricas calculadas
│
└─ 💾 BASE DE DATOS
   ├─ facturas (entradas)
   ├─ movimiento_inventario (transacciones)
   ├─ requisiciones (salidas)
   ├─ productos (catálogo)
   └─ usuarios (auditoría)
```

---

## FLUJO DE CARGA

```
Usuario entra a /reportes
         │
         ▼
HTML carga (templates/modules/reportes.html)
         │
         ├─ Carga Chart.js <script>
         │
         ├─ Carga reportes.js <script>
         │
         └─ Ejecuta window.onload
                  │
                  ▼
            cargarDatos()
                  │
        ┌─────────┼─────────┬─────────┬─────────┐
        │         │         │         │         │
    Fetch    Fetch    Fetch    Fetch
    /lotes   /movim   /balance /kpis
        │         │         │         │
        └─────────┼─────────┼─────────┘
                  │
                  ▼
        Datos llegaron (JSON)
                  │
        ┌─────────┼─────────┬─────────┬─────────┐
        │         │         │         │         │
   Tabla    Timeline  Gráficos  KPIs
  Actualiz.  Render.  Render.  Update
        │         │         │         │
        └─────────┼─────────┼─────────┘
                  │
                  ▼
            Página completa
```

---

## MAPEO DE DATOS

### Entrada de datos

```
FACTURA (compra entrada)
├─ numero_factura: "FAC-001"
├─ fecha_factura: "2025-01-01"
├─ proveedor: "Proveedor A"
└─ detalles:
   └─ Producto "Tornillo M8", cantidad 100, precio $0.50
      │
      ▼
   MovimientoInventario (ENTRADA)
   ├─ tipo: "ENTRADA"
   ├─ producto_id: 1
   ├─ cantidad: 100
   ├─ costo_unitario: 0.50
   ├─ referencia_tipo: "Factura"
   └─ referencia_id: 1
```

### Salida de datos

```
REQUISICIÓN (solicitud salida)
├─ numero: "REQ-001"
├─ fecha_solicitud: "2025-01-05"
├─ solicitante: "Usuario A"
└─ detalles:
   └─ Producto "Tornillo M8", cantidad 45
      │
      ▼
   MovimientoInventario (SALIDA)
   ├─ tipo: "SALIDA"
   ├─ producto_id: 1
   ├─ cantidad: 45
   ├─ referencia_tipo: "Requisición"
   └─ referencia_id: 1
```

### Balance

```
Stock = Entradas - Salidas
100 - 45 = 55 unidades disponibles

En Reportes:
├─ Total Entradas: 100
├─ Total Salidas: 45
├─ Disponible: 55
└─ % Distribuido: 45%
```

---

## TABLA DE RELACIONES

```
┌─────────────────────────────────────────────────┐
│  ELEMENTO         │  ORIGEN        │  DESTINO  │
├─────────────────────────────────────────────────┤
│ Datos tabla FIFO  │ movimiento_inv │ TAB Datos │
│ Timeline          │ movimiento_inv │ TAB Time  │
│ Gráfico Distr.    │ movimiento_inv │ Gráf. 1  │
│ Gráfico Prod.     │ movimiento_inv │ Gráf. 2  │
│ Gráfico E/S       │ movimiento_inv │ Gráf. 3  │
│ KPI lotes         │ COUNT factura  │ Card 1   │
│ KPI cantidad      │ SUM cantidad   │ Card 2   │
│ KPI distribuido   │ SUM SALIDA     │ Card 3   │
│ KPI disponible    │ SUM ENTRADA-S. │ Card 4   │
│ Balance F.        │ movimiento_inv │ TAB Bal. │
└─────────────────────────────────────────────────┘
```

---

## ARQUITECTURA ACTUAL VS PROPUESTA

### Antes (ROTO)

```
┌──────────────────────┐
│   reportes.html      │
│ (estructura sin lógica)
└──────────────────────┘
         │
         ├─ Botones sin onclick
         ├─ TABs sin JavaScript
         ├─ Canvas sin Chart.js
         └─ Datos hard-coded (o vacíos)

❌ RESULTADO: Página estática
```

### Después (FUNCIONAL)

```
┌──────────────────────┐
│   reportes.html      │ ◄── Importa scripts y JS
└──────────────────────┘
         │
    ┌────▼────┐
    │reportes. │  ◄── Carga datos, maneja eventos
    │   js     │
    │ (700 l.) │
    └────┬────┘
         │
    ┌────▼──────────────┐
    │ API Endpoints (4) │  ◄── Retorna JSON
    │ /lotes-fifo       │
    │ /movimientos      │
    │ /balance          │
    │ /kpis             │
    └────┬──────────────┘
         │
    ┌────▼─────────────┐
    │  BD (datos reales)│  ◄── Fuente de verdad
    │  facturas        │
    │  movimientos     │
    │  requisiciones   │
    └──────────────────┘

✅ RESULTADO: Página dinámica con datos reales
```

---

## JERARQUÍA DE COMPONENTES

```
REPORTES (módulo raíz)
│
├─ PANEL SUPERIOR
│  ├─ Titulo: "Módulo Reportes - Trazabilidad FIFO"
│  └─ Botones: [Refrescar] [Contraer] [Imprimir] [Exportar]
│
├─ KPI CARDS (4 números clave)
│  ├─ Card 1: Total de lotes
│  ├─ Card 2: Cantidad total
│  ├─ Card 3: Distribuido
│  └─ Card 4: Disponible
│
├─ FILTROS
│  ├─ Desde: [date picker]
│  ├─ Hasta: [date picker]
│  ├─ Producto: [dropdown]
│  └─ Botones: [Aplicar] [Limpiar]
│
├─ TABs (7 vistas)
│  ├─ TAB 1: Datos Detallados
│  │  └─ Tabla con 5 columnas
│  │
│  ├─ TAB 2: Gráficos
│  │  └─ 3 gráficos Chart.js
│  │
│  ├─ TAB 3: Timeline
│  │  └─ Lista de eventos
│  │
│  ├─ TAB 4: Auditoría
│  │  └─ Cambios y usuarios
│  │
│  ├─ TAB 5: Balance Financiero
│  │  └─ 3 tarjetas de montos
│  │
│  ├─ TAB 6: Requisiciones
│  │  └─ Tabla de requisiciones
│  │
│  └─ TAB 7: KPIs
│     └─ 6 métricas gerenciales
│
└─ FOOTER
   └─ Última actualización
```

---

## DEPENDENCIAS Y ORDEN DE EJECUCIÓN

```
1️⃣  BACKEND (DEBE EXISTIR PRIMERO)
    └─ Endpoints en src/routes/reportes.py
       └─ Sin esto, Frontend no tiene datos

2️⃣  FRONTEND (DEPENDE DE BACKEND)
    ├─ HTML (templates/modules/reportes.html)
    │  └─ Canvas IDs, estructura
    │
    ├─ JavaScript (static/js/reportes.js)
    │  └─ Llama a endpoints
    │
    └─ Chart.js (CDN o local)
       └─ Renderiza gráficos

⚠️  ORDEN CORRECTO:
    BACKEND ✅ → FRONTEND ✅ → GRÁFICOS ✅ → TESTING ✅
```

---

## ARCHIVOS A MODIFICAR/CREAR

```
MODIFICAR:
├─ src/routes/reportes.py
│  └─ Agregar 4 funciones de endpoint
│
└─ templates/modules/reportes.html
   └─ Agregar imports y onclick

CREAR:
└─ static/js/reportes.js (NUEVO)
   └─ 700+ líneas de lógica
```

---

## GRÁFICOS - ESTRUCTURA CHART.JS

```
Gráfico 1: Distribución por Lote
├─ Type: doughnut
├─ Data: Array de cantidades por lote
├─ Labels: Array de nombres de lotes
├─ Colors: Automáticos (Chart.js default)
└─ Canvas ID: graficoDistribucion

Gráfico 2: Cantidad por Producto
├─ Type: bar
├─ Data: Array de cantidades por producto
├─ Labels: Array de nombres de productos
├─ XAxis: Productos
└─ Canvas ID: graficoProductos

Gráfico 3: Entradas vs Salidas (por mes)
├─ Type: line
├─ Dataset 1: Entradas (línea azul)
├─ Dataset 2: Salidas (línea roja)
├─ XAxis: Meses (últimos 12 meses)
└─ Canvas ID: graficoEntradasSalidas
```

---

## VALIDACIONES EN FRONTEND

```
Al hacer click en "Aplicar filtros":
├─ ¿Fecha desde ≤ fecha hasta? → Si no, error
├─ ¿Existe producto? → Si no, solo desde/hasta
├─ ¿Datos vacíos? → Mostrar mensaje "Sin datos"
└─ Hacer fetch con parámetros query (?desde=&hasta=&producto=)

Al hacer click en "Refrescar":
├─ Mostrar spinner
├─ Fetch a 4 endpoints
├─ Si error 500 → Mostrar alerta
├─ Si 200 OK → Renderizar datos
└─ Esconder spinner

Al hacer click en "Exportar":
├─ Preguntar formato (PDF o Excel)
├─ POST a /api/reportes/exportar-{formato}
├─ Mostrar spinner
└─ Descargar archivo
```

---

## FÓRMULAS USADAS

```
Stock disponible = Total entradas - Total salidas

Porcentaje distribuido = (Total salidas / Total entradas) × 100

Valor inventario = SUM(cantidad_disponible × precio_unitario)

KPI tasa de turnover = (Total salidas / Stock promedio) / períodos

KPI lotes activos = COUNT(DISTINCT factura_id) en último mes

KPI requisiciones pendientes = COUNT(Requisición where estado="Pendiente")
```

---

## HERRAMIENTAS UTILIZADAS

```
BACKEND:
├─ Flask (web framework)
├─ SQLAlchemy (ORM)
└─ reportlab + openpyxl (exportación)

FRONTEND:
├─ Bootstrap 5 (CSS)
├─ Font Awesome (iconos)
├─ Chart.js 4.x (gráficos)
├─ Vanilla JavaScript (sin jQuery)
└─ Fetch API (HTTP)

NAVEGADOR:
└─ F12 Console (debugging)
```

---

## CHECKLIST DE IMPLEMENTACIÓN

```
FASE 1: Backend
☐ Abrir src/routes/reportes.py
☐ Agregar imports (func, and_, or_, datetime)
☐ Copiar 4 funciones de endpoint
☐ Verificar sintaxis (python -m py_compile)
☐ Test con curl

FASE 2: JavaScript
☐ Crear static/js/reportes.js
☐ Copiar 700+ líneas
☐ Verificar no hay errores de sintaxis

FASE 3: HTML
☐ Abrir templates/modules/reportes.html
☐ Agregar <script> imports
☐ Agregar onclick en 4 botones
☐ Verificar IDs en canvas

FASE 4: Gráficos
☐ Verificar Chart.js se carga
☐ Hacer click en TAB "Gráficos"
☐ Ver 3 gráficos aparecer

FASE 5: Testing
☐ Botón Refrescar funciona
☐ Datos se cargan en tabla
☐ KPIs muestran números
☐ Gráficos tienen colores
☐ Botón Imprimir abre print
☐ Botón Exportar descarga archivo
☐ Botón Contraer oculta filtros
☐ Sin errores en F12 console
```

---

## SALIDA ESPERADA (DESPUÉS DE IMPLEMENTACIÓN)

```
✅ 7 TABs con datos dinámicos
✅ 4 KPI cards con números en tiempo real
✅ 3 gráficos Chart.js coloridos
✅ Tabla con 5+ filas de datos FIFO
✅ Timeline mostrando movimientos
✅ Balance financiero calculado
✅ Botones funcionales
✅ Filtros aplicables
✅ Exportación a PDF/Excel
✅ Impresión sin botones
✅ Responsive en mobile
✅ Sin errores JavaScript
✅ BD sincronizada en tiempo real
```

---

**Este mapa mental te guía por toda la solución. ¡A implementar!** 🚀

