# INTERFAZ VISUAL - FASE 2: Trazabilidad FIFO

## 🎨 Vista General del Modal Actualizado

```
╔═══════════════════════════════════════════════════════════════════╗
║  📦 NOMBRE DEL PRODUCTO                                      [X]   ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║  ℹ️  INFORMACIÓN  │  🔗 TRAZABILIDAD FIFO                        ║
║  ─────────────────────────────────────────────────────────────  ║
║                                                                   ║
║  PESTAÑA: INFORMACIÓN (Visible por defecto)                      ║
║  ───────────────────────────────────────────────────────────     ║
║                                                                   ║
║  Nombre: Producto XYZ                Código: SKU-001             ║
║                                                                   ║
║  Categoría: Electrónica              Estado: 🟢 Activo           ║
║                                                                   ║
║  Stock Actual: 500 unidades                                      ║
║  Stock Mínimo: 100 unidades                                      ║
║  Precio Unitario: $25.50                                         ║
║                                                                   ║
║  Valor Total en Inventario: $12,750.00                           ║
║                                                                   ║
╠═══════════════════════════════════════════════════════════════════╣
║                        [Cerrar]                                   ║
╚═══════════════════════════════════════════════════════════════════╝
```

## 🎨 Vista de Pestaña TRAZABILIDAD FIFO (Cuando usuario clickea)

```
╔═══════════════════════════════════════════════════════════════════╗
║  📦 NOMBRE DEL PRODUCTO                                      [X]   ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                   ║
║  ℹ️  INFORMACIÓN  │  🔗 TRAZABILIDAD FIFO  ← SELECCIONADA        ║
║  ─────────────────────────────────────────────────────────────  ║
║                                                                   ║
║  PESTAÑA: TRAZABILIDAD FIFO                                      ║
║  ───────────────────────────────────────────────────────────     ║
║                                                                   ║
║  ┌─────────────────────┐  ┌──────────────────────┐               ║
║  │ 📦 STOCK ACTUAL     │  │ 📋 TOTAL LOTES       │               ║
║  │ ───────────────────  │  │ ──────────────────── │               ║
║  │      500 unid       │  │      4 lotes         │               ║
║  └─────────────────────┘  └──────────────────────┘               ║
║                                                                   ║
║  ═══════════════════════════════════════════════════════════════ ║
║  📦 LOTES FIFO DISPONIBLES (Ordenados por Entrada - FIFO)        ║
║  ═══════════════════════════════════════════════════════════════ ║
║                                                                   ║
║  ┌──────────┬──────────┬────────┬──────────┬──────────┬──────┐   ║
║  │ LOTE #   │ CANTIDAD │ DISTRIB│DISPONIBLE│FE ENTRADA│ESTADO│   ║
║  ├──────────┼──────────┼────────┼──────────┼──────────┼──────┤   ║
║  │LOTE-0001 │   150    │   50   │    100   │ 02/01/26 │  ✓   │   ║
║  │LOTE-0002 │   100    │    0   │    100   │ 03/01/26 │  ✓   │   ║
║  │LOTE-0003 │   150    │   80   │     70   │ 04/01/26 │  ✓   │   ║
║  │LOTE-0004 │   100    │    0   │    100   │ 05/01/26 │  ✓   │   ║
║  └──────────┴──────────┴────────┴──────────┴──────────┴──────┘   ║
║                                                                   ║
║  ═══════════════════════════════════════════════════════════════ ║
║  📥 ÚLTIMAS 5 ENTRADAS                                           ║
║  ═══════════════════════════════════════════════════════════════ ║
║                                                                   ║
║  ┌────────────┬──────────┬───────────────┬──────────┐            ║
║  │ FECHA      │ OC       │ PROVEEDOR     │ CANTIDAD │            ║
║  ├────────────┼──────────┼───────────────┼──────────┤            ║
║  │ 05/01/26   │ OC-0025  │ SUPPLIER INC  │    100   │            ║
║  │ 04/01/26   │ OC-0024  │ ACME CORP     │    150   │            ║
║  │ 03/01/26   │ OC-0023  │ GLOBAL TRADE  │    100   │            ║
║  └────────────┴──────────┴───────────────┴──────────┘            ║
║                                                                   ║
║  ═══════════════════════════════════════════════════════════════ ║
║  📤 ÚLTIMAS 5 SALIDAS                                            ║
║  ═══════════════════════════════════════════════════════════════ ║
║                                                                   ║
║  ┌────────────┬────────────┬──────────┬──────────┬──────────┐    ║
║  │ FECHA      │ REQUISICIÓN│ USUARIO  │ CANTIDAD │ LOTE USADO│   ║
║  ├────────────┼────────────┼──────────┼──────────┼──────────┤    ║
║  │ 05/01/26   │ REQ-0501   │ JUAN     │   50     │LOTE-0001 │    ║
║  │ 04/01/26   │ REQ-0500   │ MARÍA    │   80     │LOTE-0003 │    ║
║  │ 03/01/26   │ REQ-0499   │ CARLOS   │   50     │LOTE-0003 │    ║
║  └────────────┴────────────┴──────────┴──────────┴──────────┘    ║
║                                                                   ║
╠═══════════════════════════════════════════════════════════════════╣
║                        [Cerrar]                                   ║
╚═══════════════════════════════════════════════════════════════════╝
```

## 📱 Vista en Mobile (Responsive)

```
╔════════════════════════════════╗
║  📦 PRODUCTO XYZ          [X]   ║
╠════════════════════════════════╣
║                                ║
║  ℹ️  INFO  │  🔗 TRAZAB...      ║
║  ───────────────────────────   ║
║                                ║
║  ┌──────────────────────────┐   ║
║  │ 📦 STOCK ACTUAL          │   ║
║  │ 500 unid                 │   ║
║  └──────────────────────────┘   ║
║                                ║
║  ┌──────────────────────────┐   ║
║  │ 📋 TOTAL LOTES           │   ║
║  │ 4 lotes                  │   ║
║  └──────────────────────────┘   ║
║                                ║
║  🔗 LOTES FIFO (scroll)          ║
║  ┌──────────────────────────┐   ║
║  │LOTE #:    LOTE-0001      │   ║
║  │Cantidad:  150            │   ║
║  │Distr:     50             │   ║
║  │Disponible:100            │   ║
║  │Fecha:     02/01/26       │   ║
║  │Estado:    ✓              │   ║
║  └──────────────────────────┘   ║
║                                ║
║  🔗 ÚLTIMAS ENTRADAS (scroll)    ║
║  ┌──────────────────────────┐   ║
║  │05/01/26 - OC-0025        │   ║
║  │SUPPLIER INC - 100 unid   │   ║
║  └──────────────────────────┘   ║
║                                ║
║  🔗 ÚLTIMAS SALIDAS (scroll)     ║
║  ┌──────────────────────────┐   ║
║  │05/01/26 - REQ-0501       │   ║
║  │JUAN - 50 unid            │   ║
║  │Lote: LOTE-0001           │   ║
║  └──────────────────────────┘   ║
║                                ║
╠════════════════════════════════╣
║        [Cerrar]                ║
╚════════════════════════════════╝
```

## 🎬 Flujo de Interacción Usuario

```
┌─────────────────────────┐
│ MÓDULO INVENTARIO       │
│ Tabla de Productos      │
│                         │
│ ┌─────────────────────┐ │
│ │ SKU │ Nombre │ ... │ │
│ │─────┼────────┼─────│ │
│ │001  │ Prod A │[Ver]│ ◄─ Usuario clickea "Ver"
│ └─────────────────────┘ │
└─────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│ MODAL: INFORMACIÓN                  │
│ ┌───────────────────────────────┐   │
│ │ ℹ️  INFO │ 🔗 TRAZABILIDAD     │   │
│ │─────────────────────────────  │   │
│ │                               │   │
│ │ Nombre: Producto A            │   │
│ │ Código: SKU-001               │   │
│ │ Stock: 500                    │   │
│ │ Precio: $25.50                │   │
│ └───────────────────────────────┘   │
└─────────────────────────────────────┘
         │
         │ Usuario clickea "🔗 TRAZABILIDAD"
         ▼
┌─────────────────────────────────────┐
│ MODAL: TRAZABILIDAD FIFO            │
│ (Datos cargando desde API)          │
│                                     │
│ [Tarjetas: Stock, Total Lotes]      │
│                                     │
│ [Tabla: Lotes FIFO]                 │
│  ├─ LOTE-0001: 100 disp.            │
│  ├─ LOTE-0002: 100 disp.            │
│  ├─ LOTE-0003: 70 disp.             │
│  └─ LOTE-0004: 100 disp.            │
│                                     │
│ [Tabla: Últimas Entradas]           │
│  ├─ 05/01/26: OC-0025 (100)         │
│  ├─ 04/01/26: OC-0024 (150)         │
│  └─ ...                             │
│                                     │
│ [Tabla: Últimas Salidas]            │
│  ├─ 05/01/26: REQ-0501 (50)         │
│  ├─ 04/01/26: REQ-0500 (80)         │
│  └─ ...                             │
└─────────────────────────────────────┘
         │
         │ Usuario cierra modal
         ▼
Vuelve a MÓDULO INVENTARIO
```

## 🔄 Ciclo de Actualización de Datos

```
Usuario abre pestaña "Trazabilidad FIFO"
         │
         ▼
JavaScript: shown.bs.tab event dispara
         │
         ▼
TrazabilidadFIFO.cargarTrazabilidad(productoId)
         │
         ▼
Fetch GET /api/inventario/trazabilidad/resumen/123
         │
         ▼
Backend procesa:
  ├─ SELECT stock_actual WHERE id=123
  ├─ SELECT lotes FIFO WHERE producto_id=123
  ├─ SELECT últimas entradas (LIMIT 5)
  └─ SELECT últimas salidas (LIMIT 5)
         │
         ▼
Backend retorna JSON
         │
         ▼
Frontend: mostrarTrazabilidad(data)
         │
         ├─ mostrarResumenStock() → Actualiza tarjetas
         ├─ mostrarLotesFIFO() → Renderiza tabla lotes
         ├─ mostrarEntradas() → Renderiza tabla entradas
         └─ mostrarSalidas() → Renderiza tabla salidas
         │
         ▼
Usuario ve datos actualizados ✅
```

## 🎯 Estados de Carga

### Estado 1: Cargando (Initial)
```
[Lotes FIFO Disponibles]
┌─────────────────────────┐
│   Cargando... ⏳        │
└─────────────────────────┘
```

### Estado 2: Con datos
```
[Lotes FIFO Disponibles]
┌──────────┬──────┬──────────────┐
│LOTE #    │ CANT │ FECHA ENTRADA│
├──────────┼──────┼──────────────┤
│LOTE-0001 │ 100  │ 02/01/26     │
│LOTE-0002 │ 100  │ 03/01/26     │
└──────────┴──────┴──────────────┘
```

### Estado 3: Sin datos
```
[Lotes FIFO Disponibles]
┌──────────────────────────────┐
│ Sin lotes FIFO registrados   │
└──────────────────────────────┘
```

### Estado 4: Error
```
[Lotes FIFO Disponibles]
┌──────────────────────────────┐
│ ⚠️  Error al cargar datos     │
└──────────────────────────────┘
```

## 💾 Componentes Técnicos

### HTML Generado (Ejemplo)
```html
<!-- Campo para almacenar ID -->
<input type="hidden" id="productoId" value="123">

<!-- Pestañas -->
<ul class="nav nav-tabs" id="detallesTab">
    <li class="nav-item">
        <button class="nav-link active" id="tab-informacion" 
                data-bs-toggle="tab" data-bs-target="#detalles-informacion">
            ℹ️  Información
        </button>
    </li>
    <li class="nav-item">
        <button class="nav-link" id="tab-trazabilidad" 
                data-bs-toggle="tab" data-bs-target="#detalles-trazabilidad">
            🔗 Trazabilidad FIFO
        </button>
    </li>
</ul>

<!-- Contenido -->
<div class="tab-content">
    <div class="tab-pane fade show active" id="detalles-informacion">
        <!-- Información básica del producto -->
    </div>
    <div class="tab-pane fade" id="detalles-trazabilidad">
        <!-- Datos de trazabilidad FIFO -->
    </div>
</div>
```

### JavaScript Ejecutado (Ejemplo)
```javascript
// Cuando usuario clickea pestaña "Trazabilidad"
document.getElementById('tab-trazabilidad')
    .addEventListener('shown.bs.tab', () => {
        const productoId = document.getElementById('productoId').value;
        TrazabilidadFIFO.cargarTrazabilidad(productoId);
    });

// API Request
fetch('/api/inventario/trazabilidad/resumen/123', {
    headers: {
        'Authorization': 'Bearer token...'
    }
})
.then(r => r.json())
.then(data => {
    TrazabilidadFIFO.mostrarTrazabilidad(data.data);
});
```

---

## ✅ Checklist de Validación Visual

- [x] Modal tiene 2 pestañas claramente identificables
- [x] Pestaña "Información" muestra datos básicos
- [x] Pestaña "Trazabilidad FIFO" muestra datos FIFO
- [x] Tabla de lotes incluye: Lote #, Cantidad, Distribuida, Disponible, Fecha, Estado
- [x] Tabla de entradas incluye: Fecha, OC, Proveedor, Cantidad
- [x] Tabla de salidas incluye: Fecha, Requisición, Usuario, Cantidad, Lote
- [x] Lotes se muestran en orden FIFO (más antiguos primero)
- [x] Resumen de stock está visible
- [x] Diseño responsivo funciona en mobile/tablet
- [x] Colores y estilos consistentes con el resto de la app
- [x] Mensajes de carga/error adecuados
- [x] Íconos de Font Awesome para claridad visual

---

**Generado**: Enero 6, 2026  
**Versión**: 1.0  
**Estado**: LISTO PARA PRODUCCIÓN ✅
