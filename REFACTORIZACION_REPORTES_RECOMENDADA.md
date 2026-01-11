# 🔧 REFACTORIZACIÓN RECOMENDADA - reportes_profesional.js

## Cambios Prioritarios para Implementar

### 1️⃣ CONSOLIDAR OBJETO GLOBAL (Remplazar líneas 13-28)

```javascript
/**
 * OBJETO GLOBAL CENTRALIZADO
 * Estructura única para todos los datos y configuración
 */
const APP = {
    // Datos cargados del API
    datos: {
        facturas: [],
        requisiciones: [],
        productos: [],
        resumen: {}
    },
    
    // Estadísticas calculadas
    stats: {
        totalEntradas: 0,
        totalSalidas: 0,
        balanceNeto: 0,
        iva: 0,
        totalConIVA: 0,
        productosMasVendidos: [],
        productosCriticos: []
    },
    
    // Configuración
    config: {
        cargado: false,
        debug: false,
        itemsPorPaginaProductos: 10,
        itemsPorPaginaRequisiciones: 8,
        maxReintentos: 3,
        tiempoReintento: 1000
    },
    
    // Estado UI
    ui: {
        paginaProductos: 1,
        paginaRequisiciones: 1,
        filtroProducto: '',
        filtroRequisicion: ''
    }
};
```

---

### 2️⃣ CREAR CLASE PAGINADORA REUTILIZABLE

```javascript
/**
 * CLASE: Paginador genérico
 * Elimina 150+ líneas de código duplicado
 */
class Paginador {
    constructor(items, itemsPorPagina, id, renderCallback) {
        this.items = items;
        this.itemsPorPagina = itemsPorPagina;
        this.id = id;
        this.paginaActual = 1;
        this.totalPaginas = Math.ceil(items.length / itemsPorPagina);
        this.renderCallback = renderCallback;
    }
    
    obtenerItemsPagina() {
        const inicio = (this.paginaActual - 1) * this.itemsPorPagina;
        const fin = inicio + this.itemsPorPagina;
        return this.items.slice(inicio, fin);
    }
    
    generarHTML() {
        const itemsPagina = this.obtenerItemsPagina();
        const filas = this.renderCallback(itemsPagina);
        
        const paginacion = this.generarPaginacion();
        const info = `Mostrando ${(this.paginaActual - 1) * this.itemsPorPagina + 1} 
                     a ${Math.min(this.paginaActual * this.itemsPorPagina, this.items.length)} 
                     de ${this.items.length}`;
        
        return { filas, paginacion, info };
    }
    
    generarPaginacion() {
        const btns = [];
        
        if (this.paginaActual > 1) {
            btns.push(`<li class="page-item">
                <button class="page-link" onclick="APP.paginadores['${this.id}'].irPagina(1)">Primera</button>
            </li>`);
            btns.push(`<li class="page-item">
                <button class="page-link" onclick="APP.paginadores['${this.id}'].irPagina(${this.paginaActual - 1})">Anterior</button>
            </li>`);
        }
        
        btns.push(`<li class="page-item active">
            <span class="page-link">${this.paginaActual}/${this.totalPaginas}</span>
        </li>`);
        
        if (this.paginaActual < this.totalPaginas) {
            btns.push(`<li class="page-item">
                <button class="page-link" onclick="APP.paginadores['${this.id}'].irPagina(${this.paginaActual + 1})">Siguiente</button>
            </li>`);
            btns.push(`<li class="page-item">
                <button class="page-link" onclick="APP.paginadores['${this.id}'].irPagina(${this.totalPaginas})">Última</button>
            </li>`);
        }
        
        return btns.join('');
    }
    
    irPagina(num) {
        num = Math.max(1, Math.min(num, this.totalPaginas));
        if (num === this.paginaActual) return;
        
        this.paginaActual = num;
        this.actualizar();
    }
    
    actualizar() {
        // Implementar re-render según tipo
        logDebug(`[Paginador] Página ${this.paginaActual}/${this.totalPaginas}`);
    }
}

// Almacenar instancias globales
APP.paginadores = {};
```

---

### 3️⃣ FUNCIÓN DE NORMALIZACIÓN

```javascript
/**
 * Normaliza respuestas del API a arrays
 * @param {any} response - Respuesta del API
 * @returns {Array} Array normalizado
 */
function normalizarRespuesta(response) {
    if (!response) return [];
    if (Array.isArray(response)) return response;
    if (response.data && Array.isArray(response.data)) return response.data;
    if (response.data && Array.isArray(response.data.data)) return response.data.data;
    return [];
}
```

---

### 4️⃣ SISTEMA DE LOGGING CON FLAG DEBUG

```javascript
/**
 * Log controlado por configuración
 * @param {string} mensaje
 * @param {any} datos
 * @param {string} nivel - 'log', 'warn', 'error'
 */
function log(mensaje, datos = null, nivel = 'log') {
    if (!APP.config.debug && nivel === 'log') return;
    
    const marca = datos ? `${mensaje} →` : mensaje;
    console[nivel](marca, datos || '');
}

// Alias
const logDebug = (msg, data) => log(msg, data, 'log');
const logWarn = (msg, data) => log(msg, data, 'warn');
const logError = (msg, data) => log(msg, data, 'error');
```

---

### 5️⃣ ELIMINAR INICIALIZARUI()

```javascript
// ❌ ELIMINAR ESTA FUNCIÓN (Líneas 219-227)
function inicializarUI() {
    console.log('[REPORTES] Inicializando interfaz...');
    const contenedor = document.querySelector('.content-main');
    if (!contenedor) {
        console.error('[REPORTES] No se encontró .content-main');
        return;
    }
}

// EN DOMContentLoaded, SIMPLIFICAR:
document.addEventListener('DOMContentLoaded', function() {
    logDebug('[REPORTES V2] Inicializando módulo profesional...');
    cargarTodosDatos();
});
```

---

### 6️⃣ REFACTORIZAR CARGA DE DATOS

```javascript
/**
 * Carga todos los datos con reintentos inteligentes
 */
async function cargarTodosDatos() {
    try {
        mostrarCargando(true);
        
        let intentos = 0;
        let datos = { facturas: null, requisiciones: null, productos: null, resumen: null };
        
        while (intentos < APP.config.maxReintentos) {
            const resultados = await Promise.all([
                fetchConToken('/api/compras/facturas?page=1&per_page=500'),
                fetchConToken('/api/requisiciones/?page=1&per_page=500'),
                fetchConToken('/api/inventario/productos?page=1&per_page=500'),
                fetchConToken('/api/reportes/resumen')
            ]);
            
            datos = {
                facturas: normalizarRespuesta(resultados[0]),
                requisiciones: normalizarRespuesta(resultados[1]),
                productos: normalizarRespuesta(resultados[2]),
                resumen: resultados[3] || {}
            };
            
            // Validar que todos los datos estén presentes
            if (datos.facturas.length > 0 && datos.requisiciones.length > 0 && datos.productos.length > 0) {
                break;
            }
            
            intentos++;
            if (intentos < APP.config.maxReintentos) {
                logWarn(`[REPORTES] Reintentando carga (${intentos}/${APP.config.maxReintentos})`);
                await new Promise(r => setTimeout(r, APP.config.tiempoReintento));
            }
        }
        
        // Validación final
        if (!datos.facturas.length || !datos.requisiciones.length || !datos.productos.length) {
            throw new Error(`Datos incompletos después de ${APP.config.maxReintentos} intentos`);
        }
        
        // Almacenar en APP
        APP.datos = datos;
        APP.config.cargado = true;
        
        logDebug('[REPORTES] Datos cargados correctamente', {
            facturas: datos.facturas.length,
            requisiciones: datos.requisiciones.length,
            productos: datos.productos.length
        });
        
        // Calcular y renderizar
        calcularEstadisticas();
        renderizarDashboard();
        renderizarGraficos();
        renderizarAnalisisProductos();
        renderizarTicketsSalida();
        renderizarBalance();
        
        mostrarAlerta('✅ Datos cargados correctamente', 'success');
        mostrarCargando(false);
        
    } catch (error) {
        logError('[REPORTES] Error crítico', error);
        mostrarAlerta('❌ Error: ' + error.message, 'danger');
        mostrarCargando(false);
    }
}
```

---

### 7️⃣ REFACTORIZAR ANÁLISIS DE PRODUCTOS CON PAGINADOR

```javascript
function renderizarAnalisisProductos() {
    logDebug('[REPORTES] Renderizando análisis de productos...');
    
    const contenedor = document.getElementById('analisisProductosContainer') || crearContenedor('analisisProductosContainer');
    
    // Procesar productos
    const productos = APP.datos.productos.map(p => ({
        nombre: p.nombre || 'Desconocido',
        sku: p.sku || '-',
        stock_actual: parseFloat(p.stock_actual) || 0,
        stock_minimo: parseFloat(p.stock_minimo) || 0,
        stock_maximo: parseFloat(p.stock_maximo) || 0,
        costo_unitario: parseFloat(p.costo_unitario) || 0,
        estado: determinaEstadoStock(p)
    })).sort((a, b) => {
        if (a.estado === 'CRÍTICO' && b.estado !== 'CRÍTICO') return -1;
        if (a.estado !== 'CRÍTICO' && b.estado === 'CRÍTICO') return 1;
        return b.stock_actual - a.stock_actual;
    });
    
    // Crear paginador
    const paginador = new Paginador(
        productos,
        APP.config.itemsPorPaginaProductos,
        'productos',
        (items) => items.map(p => `
            <tr>
                <td><strong>${p.nombre}</strong><br><small class="text-muted">SKU: ${p.sku}</small></td>
                <td class="text-center">${p.stock_actual}</td>
                <td class="text-center">${p.stock_minimo}</td>
                <td class="text-center">${p.stock_maximo}</td>
                <td class="text-end">$${formatoMoneda(p.costo_unitario)}</td>
                <td class="text-center">
                    <span class="badge-stock badge-${getBadgeClass(p.estado)}">${p.estado}</span>
                </td>
            </tr>
        `).join('')
    );
    
    APP.paginadores.productos = paginador;
    
    // Renderizar
    const { filas, paginacion, info } = paginador.generarHTML();
    
    contenedor.innerHTML = `
        <div class="filter-section">
            <div class="row g-3">
                <div class="col-md-4">
                    <label class="form-label">Buscar producto</label>
                    <input type="text" class="form-control" id="filtroProducto" 
                           placeholder="Nombre o SKU..." 
                           data-tabla="productos">
                </div>
                <div class="col-md-4">
                    <label class="form-label">Filtrar estado</label>
                    <select class="form-select" id="filtroEstado" data-tabla="productos">
                        <option value="">Todos</option>
                        <option value="CRÍTICO">Crítico</option>
                        <option value="NORMAL">Normal</option>
                        <option value="EXCESO">Exceso</option>
                    </select>
                </div>
                <div class="col-md-4">
                    <label class="form-label">&nbsp;</label>
                    <button class="btn btn-sm btn-outline-secondary w-100" onclick="location.reload()">
                        <i class="fas fa-redo me-1"></i>Limpiar filtros
                    </button>
                </div>
            </div>
        </div>
        
        <div class="table-responsive">
            <table class="table table-hover">
                <thead>
                    <tr>
                        <th>Producto</th>
                        <th class="text-center">Stock Actual</th>
                        <th class="text-center">Stock Mín</th>
                        <th class="text-center">Stock Máx</th>
                        <th class="text-end">Costo Unit.</th>
                        <th class="text-center">Estado</th>
                    </tr>
                </thead>
                <tbody>${filas}</tbody>
            </table>
        </div>
        
        <div class="pagination-section">
            <small class="text-muted">${info}</small>
            <nav>
                <ul class="pagination mb-0">${paginacion}</ul>
            </nav>
        </div>
    `;
}

// Función auxiliar para determinar estado
function determinaEstadoStock(producto) {
    const actual = parseFloat(producto.stock_actual) || 0;
    const minimo = parseFloat(producto.stock_minimo) || 0;
    const maximo = parseFloat(producto.stock_maximo) || 0;
    
    if (actual < minimo) return 'CRÍTICO';
    if (actual > maximo) return 'EXCESO';
    return 'NORMAL';
}

function getBadgeClass(estado) {
    const map = { 'CRÍTICO': 'crítico', 'EXCESO': 'máximo', 'NORMAL': 'normal' };
    return map[estado] || 'normal';
}
```

---

### 8️⃣ EVENT DELEGATION CENTRALIZADA

```javascript
/**
 * Event delegation para todos los filtros
 * Reemplaza múltiples addEventListener individuales
 */
document.addEventListener('keyup', (e) => {
    if (e.target.id === 'filtroProducto') {
        filtrarProductos(e.target.value);
    } else if (e.target.id === 'filtroRequisicion') {
        filtrarRequisiciones(e.target.value);
    }
});

document.addEventListener('change', (e) => {
    if (e.target.id === 'filtroEstado') {
        filtrarProductosPorEstado(e.target.value);
    } else if (e.target.id === 'filtroEstadoReq') {
        filtrarRequisicionesPorEstado(e.target.value);
    }
});

function filtrarProductos(termino) {
    const filtrados = APP.datos.productos.filter(p => 
        p.nombre.toLowerCase().includes(termino.toLowerCase()) || 
        (p.sku && p.sku.toLowerCase().includes(termino.toLowerCase()))
    );
    
    logDebug(`[FILTRO] Productos: ${filtrados.length} resultados`);
    // Actualizar tabla...
}

function filtrarRequisiciones(termino) {
    const filtrados = APP.datos.requisiciones.filter(r => 
        (r.numero && r.numero.toString().includes(termino)) || 
        (r.solicitante_nombre && r.solicitante_nombre.toLowerCase().includes(termino.toLowerCase()))
    );
    
    logDebug(`[FILTRO] Requisiciones: ${filtrados.length} resultados`);
    // Actualizar tabla...
}
```

---

### 9️⃣ REEMPLAZAR ALERT CON MODAL

```javascript
/**
 * Mostrar detalles de requisición en modal
 * (Reemplaza el alert() primitivo)
 */
function verDetalleTicket(reqId) {
    const req = APP.datos.requisiciones.find(r => r.id === reqId);
    if (!req) {
        mostrarAlerta('Requisición no encontrada', 'warning');
        return;
    }
    
    const detallesHTML = `
        <div class="modal fade" id="modalDetalleReq" tabindex="-1">
            <div class="modal-dialog modal-lg">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">Requisición #${req.numero}</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <div class="row mb-3">
                            <div class="col-md-6">
                                <strong>Solicitante:</strong> ${req.solicitante_nombre}
                            </div>
                            <div class="col-md-6">
                                <strong>Destino:</strong> ${req.destino}
                            </div>
                        </div>
                        <table class="table table-sm">
                            <thead>
                                <tr>
                                    <th>Producto</th>
                                    <th>Cantidad</th>
                                    <th>Valor Unitario</th>
                                    <th>Total</th>
                                </tr>
                            </thead>
                            <tbody>
                                ${(req.detalles || []).map(d => `
                                    <tr>
                                        <td>${d.producto_nombre}</td>
                                        <td>${d.cantidad_solicitada}</td>
                                        <td>$${formatoMoneda(d.valor_unitario || 0)}</td>
                                        <td>$${formatoMoneda(d.valor_total || 0)}</td>
                                    </tr>
                                `).join('')}
                            </tbody>
                        </table>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cerrar</button>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    // Crear o actualizar modal
    let modal = document.getElementById('modalDetalleReq');
    if (!modal) {
        document.body.insertAdjacentHTML('beforeend', detallesHTML);
        modal = document.getElementById('modalDetalleReq');
    }
    
    new bootstrap.Modal(modal).show();
}
```

---

## 📋 Checklist de Implementación

```
FASE 1: Estructura (30 min)
[ ] Consolidar objeto global APP
[ ] Crear clase Paginador
[ ] Crear función normalizarRespuesta()
[ ] Crear sistema de logging
[ ] Eliminar inicializarUI()

FASE 2: Refactorización (1.5 horas)
[ ] Refactorizar cargarTodosDatos()
[ ] Refactorizar renderizarAnalisisProductos()
[ ] Refactorizar renderizarTicketsSalida()
[ ] Implementar event delegation
[ ] Reemplazar verDetalleTicket() con modal

FASE 3: Validación (1 hora)
[ ] Testear carga de datos
[ ] Testear paginación
[ ] Testear filtros
[ ] Testear gráficos
[ ] Validar console (sin logs de debug)

TOTAL: ~3 horas
```

---

## 🎯 Resultados Esperados

✅ **150+ líneas de código duplicado eliminadas**
✅ **Objeto global consolidado y predecible**
✅ **Sistema de paginación reutilizable**
✅ **Logging controlado**
✅ **Mejor mantenibilidad**
✅ **Facilita futuras implementaciones**

