/**
 * M dulo Reportes - Gr ficos y Exportaci n
 */

/**
 * Formatear n meros como moneda
 */
function formatearMoneda(valor) {
    return valor.toLocaleString('es-MX', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

let chartStockCategoria = null;
let chartValorCategoria = null;
let chartMovimientos = null;
let chartRequisiciones = null;
let reporteActual = 'inventario';

/**
 * Helper para parsear fechas en formato "dd/mm/yyyy HH:MM"
 */
function formatearFecha(fechaString) {
    if (!fechaString) return 'N/A';
    try {
        // Si ya es un string en formato dd/mm/yyyy HH:MM, devolverlo
        if (fechaString.includes('/')) {
            return fechaString; // Ya est  formateado
        }
        // Si es una Date, formatearla
        if (fechaString instanceof Date || !isNaN(Date.parse(fechaString))) {
            return new Date(fechaString).toLocaleDateString('es-ES');
        }
        return 'Invalid Date';
    } catch (e) {
        return 'Invalid Date';
    }
}

document.addEventListener('DOMContentLoaded', async () => {
    // Establecer fechas por defecto ( ltimos 365 d as)
    const hoy = new Date();
    const hace365dias = new Date(hoy.getTime() - (365 * 24 * 60 * 60 * 1000));
    
    document.getElementById('filtroFechaFin').value = hoy.toISOString().split('T')[0];
    document.getElementById('filtroFechaInicio').value = hace365dias.toISOString().split('T')[0];
    
    await cargarEstadisticas();
    await cargarGraficos();
    await cargarDatos();
});

/**
 * Cargar estad sticas generales
 */
async function cargarEstadisticas() {
    try {
        // Productos activos
        const productos = await Inventario.getProductos(1, 1000);
        const totalProductos = productos.data ? productos.data.length : 0;
        document.getElementById('estadProductos').textContent = totalProductos;
        
        // Valor total almac n
        let valorTotal = 0;
        if (productos.data) {
            valorTotal = productos.data.reduce((sum, p) => {
                const valor = (p.stock_actual || 0) * (p.costo_unitario || p.precio_unitario || 0);
                return sum + valor;
            }, 0);
        }
        document.getElementById('estadValor').textContent = `$${formatearMoneda(valorTotal)}`;
        
        // Stock cr tico
        const stockBajo = productos.data ? productos.data.filter(p => 
            (p.stock_actual || 0) < (p.stock_minimo || 0)
        ).length : 0;
        document.getElementById('estadStockBajo').textContent = stockBajo;
        
        // Movimientos hoy
        const hoy = new Date().toISOString().split('T')[0];
        try {
            const movimientosResp = await fetch(`/api/reportes/movimientos?page=1&per_page=1000`, {
                headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
            });
            const movimientosData = await movimientosResp.json();
            const movimientosHoy = movimientosData.data ? movimientosData.data.filter(m => 
                m.fecha.split(' ')[0] === hoy
            ).length : 0;
            document.getElementById('estadMovimientos').textContent = movimientosHoy;
        } catch (e) {
            document.getElementById('estadMovimientos').textContent = 0;
        }
        
    } catch (error) {
        console.error('Error en estad sticas:', error);
    }
}

/**
 * Cargar gr ficos
 */
async function cargarGraficos() {
    try {
        // Obtener datos de productos
        const productos = await Inventario.getProductos(1, 1000);
        if (!productos.data) return;
        
        // Agrupar por categor a
        const porCategoria = {};
        productos.data.forEach(p => {
            const cat = p.categoria || 'Sin Categor a';
            if (!porCategoria[cat]) {
                porCategoria[cat] = { stock: 0, valor: 0, cantidad: 0 };
            }
            porCategoria[cat].stock += p.stock_actual || 0;
            porCategoria[cat].valor += (p.stock_actual || 0) * (p.costo_unitario || p.precio_unitario || 0);
            porCategoria[cat].cantidad += 1;
        });
        
        const categorias = Object.keys(porCategoria);
        const stocks = categorias.map(c => porCategoria[c].stock);
        const valores = categorias.map(c => porCategoria[c].valor);
        
        // Gr fico de Stock por Categor a
        const ctxStock = document.getElementById('chartStockPorCategoria').getContext('2d');
        if (chartStockCategoria) chartStockCategoria.destroy();
        chartStockCategoria = new Chart(ctxStock, {
            type: 'bar',
            data: {
                labels: categorias,
                datasets: [{
                    label: 'Stock (unidades)',
                    data: stocks,
                    backgroundColor: '#007BFF',
                    borderColor: '#0056b3',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: true }
                },
                scales: {
                    y: { beginAtZero: true }
                }
            }
        });
        
        // Gr fico de Valor por Categor a
        const ctxValor = document.getElementById('chartValorPorCategoria').getContext('2d');
        if (chartValorCategoria) chartValorCategoria.destroy();
        chartValorCategoria = new Chart(ctxValor, {
            type: 'doughnut',
            data: {
                labels: categorias,
                datasets: [{
                    label: 'Valor ($)',
                    data: valores,
                    backgroundColor: [
                        '#007BFF', '#28A745', '#FFC107', '#DC3545', '#17A2B8',
                        '#6C757D', '#E83E8C', '#FD7E14', '#20C997', '#0D6EFD'
                    ],
                    borderColor: '#fff',
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'right' }
                }
            }
        });
        
        // Gr fico de Movimientos
        const fechaInicio = document.getElementById('filtroFechaInicio').value;
        const fechaFin = document.getElementById('filtroFechaFin').value;
        try {
            const movimientosResp = await fetch(`/api/reportes/movimientos?page=1&per_page=1000`, {
                headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
            });
            const movimientosData = await movimientosResp.json();
            const movimientos = movimientosData.data ? movimientosData.data.filter(m => {
                // Parsear fecha de formato "dd/mm/yyyy HH:MM" a formato YYYY-MM-DD
                const partes = m.fecha.split(' ')[0].split('/');
                const fecha = partes[2] + '-' + String(partes[1]).padStart(2, '0') + '-' + String(partes[0]).padStart(2, '0');
                return fecha >= fechaInicio && fecha <= fechaFin;
            }) : [];
        
        if (movimientos && movimientos.length > 0) {
            const porDia = {};
            movimientos.forEach(m => {
                // Parsear fecha correctamente
                const partes = m.fecha.split(' ')[0].split('/');
                const fecha = partes[2] + '-' + String(partes[1]).padStart(2, '0') + '-' + String(partes[0]).padStart(2, '0');
                porDia[fecha] = (porDia[fecha] || 0) + 1;
            });
            
            const dias = Object.keys(porDia).sort();
            const cantidades = dias.map(d => porDia[d]);
            
            const ctxMov = document.getElementById('chartMovimientos').getContext('2d');
            if (chartMovimientos) chartMovimientos.destroy();
            chartMovimientos = new Chart(ctxMov, {
                type: 'line',
                data: {
                    labels: dias,
                    datasets: [{
                        label: 'Movimientos por d a',
                        data: cantidades,
                        borderColor: '#28A745',
                        backgroundColor: 'rgba(40, 167, 69, 0.1)',
                        borderWidth: 2,
                        fill: true,
                        tension: 0.4
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: true } },
                    scales: { y: { beginAtZero: true } }
                }
            });
        }
        } catch (e) {
            console.error('Error cargando movimientos:', e);
        }
        
        // Gr fico de Requisiciones
        const requisiciones = await Requisiciones.getRequisiciones(1, 1000);
        if (requisiciones.data) {
            const porEstado = {
                'Pendiente': 0,
                'Aprobado': 0,
                'Rechazado': 0
            };
            
            requisiciones.data.forEach(r => {
                porEstado[r.estado] = (porEstado[r.estado] || 0) + 1;
            });
            
            const ctxReq = document.getElementById('chartRequisiciones').getContext('2d');
            if (chartRequisiciones) chartRequisiciones.destroy();
            chartRequisiciones = new Chart(ctxReq, {
                type: 'pie',
                data: {
                    labels: Object.keys(porEstado),
                    datasets: [{
                        data: Object.values(porEstado),
                        backgroundColor: ['#FFC107', '#28A745', '#DC3545'],
                        borderColor: '#fff',
                        borderWidth: 2
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { position: 'bottom' } }
                }
            });
        }
        
    } catch (error) {
        console.error('Error en gr ficos:', error);
    }
}

/**
 * Cambiar tipo de reporte
 */
function cambiarTipoReporte() {
    const tipo = document.getElementById('filtroTipo').value;
    reporteActual = tipo;
    
    let titulo = '';
    let encabezado = '';
    
    switch(tipo) {
        case 'inventario':
            titulo = 'Movimientos de Inventario';
            encabezado = `
                <th>ID</th>
                <th>Fecha</th>
                <th>SKU</th>
                <th>Producto</th>
                <th>Tipo</th>
                <th>Cantidad</th>
                <th>Usuario</th>
                <th>Observaciones</th>
            `;
            break;
        case 'ordenes':
            titulo = 'Órdenes de Compra';
            encabezado = `
                <th>ID</th>
                <th>Nº Orden</th>
                <th>Fecha</th>
                <th>Proveedor</th>
                <th>Total</th>
                <th>Estado</th>
                <th>Acciones</th>
            `;
            break;
        case 'requisiciones':
            titulo = 'Requisiciones';
            encabezado = `
                <th>ID</th>
                <th>Nº Requisición</th>
                <th>Fecha</th>
                <th>Solicitante</th>
                <th>Items</th>
                <th>Estado</th>
                <th>Acciones</th>
            `;
            break;
        case 'resumen':
            titulo = 'Resumen General';
            encabezado = `
                <th>#</th>
                <th>Concepto</th>
                <th>Cantidad</th>
                <th>Valor</th>
                <th>Detalle</th>
            `;
            break;
        case 'peps':
            titulo = 'Análisis PEPS/FIFO';
            encabezado = `
                <th>ID</th>
                <th>SKU</th>
                <th>Producto</th>
                <th>Lote</th>
                <th>Fecha Entrada</th>
                <th>Stock</th>
                <th>Costo Unit.</th>
                <th>Valor Total</th>
            `;
            break;
        case 'flujo':
            titulo = 'Flujo Cadena de Suministro';
            encabezado = `
                <th>Etapa</th>
                <th>Documento</th>
                <th>Fecha</th>
                <th>Origen</th>
                <th>Destino</th>
                <th>Cantidad</th>
                <th>Estado</th>
            `;
            break;
        case 'balance':
            titulo = 'Balance Financiero';
            encabezado = `
                <th>Concepto</th>
                <th>Tipo</th>
                <th>Monto</th>
                <th>Fecha</th>
                <th>Detalle</th>
            `;
            break;
    }
    
    document.getElementById('tablaDetalleTitulo').textContent = titulo;
    document.getElementById('encabezadoTabla').innerHTML = encabezado;
    aplicarFiltros();
}

/**
 * Aplicar filtros y cargar datos seg n tipo de reporte
 */
async function aplicarFiltros() {
    const tipoReporte = document.getElementById('filtroTipo').value;
    
    if (tipoReporte === 'balance') {
        mostrarSeccionBalance();
        await cargarBalanceFinanciero();
    } else {
        ocultarSeccionBalance();
        await cargarDatos();
        await cargarGraficos();
    }
}

/**
 * Cargar datos seg n tipo de reporte
 */
async function cargarDatos() {
    try {
        const fechaInicio = document.getElementById('filtroFechaInicio').value;
        const fechaFin = document.getElementById('filtroFechaFin').value;
        const tbody = document.querySelector('#tablaDetalles tbody');
        
        let datos = [];
        
        // =====================================================
        // 1. MOVIMIENTOS DE INVENTARIO
        // =====================================================
        if (reporteActual === 'inventario') {
            try {
                const movimientosResp = await fetch(`/api/reportes/movimientos?page=1&per_page=1000`, {
                    headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
                });
                const movimientosData = await movimientosResp.json();
                const movimientos = movimientosData.data ? movimientosData.data.filter(m => {
                    if (!m.fecha) return true;
                    const partes = m.fecha.split(' ')[0].split('/');
                    const fecha = partes[2] + '-' + String(partes[1]).padStart(2, '0') + '-' + String(partes[0]).padStart(2, '0');
                    return fecha >= fechaInicio && fecha <= fechaFin;
                }) : [];
                datos = movimientos || [];
            } catch (e) {
                console.error('Error cargando movimientos:', e);
                datos = [];
            }
            
            tbody.innerHTML = datos.length > 0 ? datos.map(m => {
                const tipoBadge = m.tipo === 'ENTRADA' ? 'bg-success' : 
                                  m.tipo === 'SALIDA' ? 'bg-danger' : 'bg-warning';
                return `
                <tr>
                    <td><strong>${m.id}</strong></td>
                    <td>${m.fecha || 'N/A'}</td>
                    <td><code>${m.producto_sku || '-'}</code></td>
                    <td>${m.producto || 'N/A'}</td>
                    <td><span class="badge ${tipoBadge}">${m.tipo || 'N/A'}</span></td>
                    <td class="text-end">${m.cantidad ? parseFloat(m.cantidad).toFixed(2) : '-'}</td>
                    <td>${m.usuario || 'Sistema'}</td>
                    <td><small class="text-muted">${m.observaciones || '-'}</small></td>
                </tr>
            `}).join('') : '<tr><td colspan="8" class="text-center text-muted">Sin movimientos en el per odo</td></tr>';
            
        // =====================================================
        // 2. ÓRDENES DE COMPRA
        // =====================================================
        } else if (reporteActual === 'ordenes') {
            try {
                const ordenesResp = await fetch(`/api/compras/ordenes?page=1&per_page=1000`, {
                    headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
                });
                const ordenesData = await ordenesResp.json();
                datos = ordenesData.data || [];
            } catch (e) {
                console.error('Error cargando órdenes:', e);
                datos = [];
            }
            
            tbody.innerHTML = datos.length > 0 ? datos.map(o => {
                const estadoBadge = o.estado === 'Completada' ? 'bg-success' : 
                                    o.estado === 'Pendiente Facturación' ? 'bg-warning' : 'bg-info';
                return `
                <tr>
                    <td><strong>${o.id}</strong></td>
                    <td><code>${o.numero || 'N/A'}</code></td>
                    <td>${o.fecha || 'N/A'}</td>
                    <td>${o.proveedor || 'N/A'}</td>
                    <td class="text-end">$${formatearMoneda(o.total || 0)}</td>
                    <td><span class="badge ${estadoBadge}">${o.estado}</span></td>
                    <td>
                        <button class="btn btn-sm btn-outline-primary" onclick="verEvidenciaOrden(${o.id})" title="Ver Evidencias">
                            <i class="fas fa-image"></i>
                        </button>
                    </td>
                </tr>
            `}).join('') : '<tr><td colspan="7" class="text-center text-muted">Sin Órdenes de compra</td></tr>';
            
        // =====================================================
        // 3. REQUISICIONES
        // =====================================================
        } else if (reporteActual === 'requisiciones') {
            try {
                const reqResp = await fetch(`/api/requisiciones/requisiciones?page=1&per_page=1000`, {
                    headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
                });
                const reqData = await reqResp.json();
                datos = reqData.data || [];
            } catch (e) {
                console.error('Error cargando requisiciones:', e);
                datos = [];
            }
            
            tbody.innerHTML = datos.length > 0 ? datos.map(r => {
                const estadoBadge = r.estado === 'Entregada' ? 'bg-success' : 
                                    r.estado === 'Aprobada' ? 'bg-info' :
                                    r.estado === 'Pendiente' ? 'bg-warning' : 'bg-secondary';
                return `
                <tr>
                    <td><strong>${r.id}</strong></td>
                    <td><code>${r.numero_requisicion || r.folio || 'REQ-' + r.id}</code></td>
                    <td>${r.fecha_solicitud || r.fecha || 'N/A'}</td>
                    <td>${r.solicitante || r.usuario || 'N/A'}</td>
                    <td class="text-center">${r.total_items || 0}</td>
                    <td><span class="badge ${estadoBadge}">${r.estado}</span></td>
                    <td>
                        <button class="btn btn-sm btn-outline-danger" onclick="verPDFRequisicion(${r.id})" title="Ver PDF">
                            <i class="fas fa-file-pdf"></i>
                        </button>
                    </td>
                </tr>
            `}).join('') : '<tr><td colspan="7" class="text-center text-muted">Sin requisiciones</td></tr>';
            
        // =====================================================
        // 4. RESUMEN GENERAL
        // =====================================================
        } else if (reporteActual === 'resumen') {
            // Cargar todos los datos para el resumen
            let productos = [], ordenes = [], requisiciones = [], facturas = [];
            let valorInventario = 0, totalCompras = 0, stockBajo = 0;
            
            try {
                const prodResp = await fetch(`/api/inventario/productos?page=1&per_page=1000`, {
                    headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
                });
                const prodData = await prodResp.json();
                productos = prodData.data || [];
                console.log('  Productos cargados:', productos.length);
                
                valorInventario = productos.reduce((sum, p) => {
                    return sum + ((p.stock_actual || 0) * (p.costo_unitario || p.precio_unitario || 0));
                }, 0);
                
                stockBajo = productos.filter(p => (p.stock_actual || 0) < (p.stock_minimo || 0)).length;
            } catch (e) { console.error('  Error cargando productos:', e); }
            
            try {
                const ordResp = await fetch(`/api/compras/ordenes?page=1&per_page=1000`, {
                    headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
                });
                const ordData = await ordResp.json();
                ordenes = ordData.data || [];
                console.log('  Órdenes cargadas:', ordenes.length);
            } catch (e) { console.error('  Error cargando órdenes:', e); }
            
            try {
                const reqResp = await fetch(`/api/requisiciones/requisiciones?page=1&per_page=1000`, {
                    headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
                });
                const reqData = await reqResp.json();
                requisiciones = reqData.data || [];
                
                // DEBUG: Ver estados reales
                console.log('=== REQUISICIONES DEBUG ===');
                console.log('Total cargadas:', requisiciones.length);
                const estadosCount = {};
                requisiciones.forEach(r => {
                    estadosCount[r.estado] = (estadosCount[r.estado] || 0) + 1;
                });
                console.log('Conteo por estado:', estadosCount);
                console.log('Buscando Recibida:', requisiciones.filter(r => r.estado === 'Recibida').length);
                console.log('Buscando Entregada:', requisiciones.filter(r => r.estado === 'Entregada').length);
                console.log('============================');
                
            } catch (e) { console.error('Error cargando requisiciones:', e); }
            
            try {
                const facResp = await fetch(`/api/compras/facturas?page=1&per_page=1000`, {
                    headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
                });
                const facData = await facResp.json();
                facturas = facData.data || [];
                totalCompras = facturas.reduce((sum, f) => sum + (parseFloat(f.total_con_iva) || parseFloat(f.total) * 1.16 || 0), 0);
                console.log('  Facturas cargadas:', facturas.length, '- Total IVA:', totalCompras);
            } catch (e) { console.error('  Error cargando facturas:', e); }
            
            // Calcular valores adicionales para mostrar en el resumen
            const valorStockBajo = productos
                .filter(p => (p.stock_actual || 0) < (p.stock_minimo || 0))
                .reduce((sum, p) => sum + ((p.stock_actual || 0) * (p.costo_unitario || p.precio_unitario || 0)), 0);
            
            const totalOrdenes = ordenes.reduce((sum, o) => sum + (parseFloat(o.total) || 0), 0);
            // Calcular el total de órdenes con IVA usando el mismo patrón que facturas
            const totalOrdenesIVA = ordenes.reduce((sum, o) => sum + (parseFloat(o.total_con_iva) || parseFloat(o.total) * 1.16 || 0), 0);
            
            // Requisiciones finalizadas (entregadas y recibidas por solicitante)
            const requisicionesEntregadas = requisiciones.filter(r => r.estado === 'Recibida');
            
            // Requisiciones a n en proceso (no han sido entregadas/recibidas)
            const requisicionesPendientes = requisiciones.filter(r => 
                r.estado === 'Pendiente' || 
                r.estado === 'Validada' || 
                r.estado === 'Aprobada' || 
                r.estado === 'Entregada'
            );
            
            const valorTotalRequisiciones = requisiciones.reduce((sum, r) => sum + (parseFloat(r.total) || 0), 0);
            const valorRequisicionesEntregadas = requisicionesEntregadas.reduce((sum, r) => sum + (parseFloat(r.total) || 0), 0);
            const valorRequisicionesPendientes = requisicionesPendientes.reduce((sum, r) => sum + (parseFloat(r.total) || 0), 0);
            
            tbody.innerHTML = `
                <tr class="table-primary">
                    <td colspan="5"><strong><i class="fas fa-chart-bar me-2"></i>RESUMEN GENERAL DEL SISTEMA</strong></td>
                </tr>
                <tr>
                    <td>1</td>
                    <td><i class="fas fa-cube text-success me-2"></i>Productos Activos en Catálogo</td>
                    <td class="text-center"><strong>${productos.length}</strong></td>
                    <td class="text-end"><strong>$${formatearMoneda(valorInventario)}</strong></td>
                    <td>productos registrados</td>
                </tr>
                <tr>
                    <td>2</td>
                    <td><i class="fas fa-dollar-sign text-primary me-2"></i>Valor Total del Inventario</td>
                    <td class="text-center"><strong>${productos.length}</strong></td>
                    <td class="text-end"><strong>$${formatearMoneda(valorInventario)}</strong></td>
                    <td>valor en almacén</td>
                </tr>
                <tr>
                    <td>3</td>
                    <td><i class="fas fa-exclamation-triangle text-warning me-2"></i>Productos con Stock Bajo</td>
                    <td class="text-center"><strong class="text-danger">${stockBajo}</strong></td>
                    <td class="text-end"><strong class="text-danger">$${formatearMoneda(valorStockBajo)}</strong></td>
                    <td>requieren reabastecimiento</td>
                </tr>
                <tr class="table-secondary">
                    <td colspan="5"><strong>Compras</strong></td>
                </tr>
                <tr>
                    <td>4</td>
                    <td><i class="fas fa-shopping-cart text-info me-2"></i>Órdenes de Compra</td>
                    <td class="text-center"><strong>${ordenes.length}</strong></td>
                    <td class="text-end"><strong>$${formatearMoneda(totalOrdenesIVA)}</strong></td>
                    <td>órdenes generadas (con IVA)</td>
                </tr>
                <tr>
                    <td>5</td>
                    <td><i class="fas fa-file-invoice text-success me-2"></i>Facturas Registradas</td>
                    <td class="text-center"><strong>${facturas.length}</strong></td>
                    <td class="text-end"><strong>$${formatearMoneda(totalCompras)}</strong></td>
                    <td>facturas con IVA</td>
                </tr>
                <tr class="table-secondary">
                    <td colspan="5"><strong>Requisiciones</strong></td>
                </tr>
                <tr>
                    <td>6</td>
                    <td><i class="fas fa-clipboard-list text-warning me-2"></i>Total Requisiciones</td>
                    <td class="text-center"><strong>${requisiciones.length}</strong></td>
                    <td class="text-end"><strong>$${formatearMoneda(valorTotalRequisiciones)}</strong></td>
                    <td>solicitudes de material</td>
                </tr>
                <tr>
                    <td>7</td>
                    <td><i class="fas fa-check-circle text-success me-2"></i>Requisiciones Entregadas</td>
                    <td class="text-center"><strong>${requisicionesEntregadas.length}</strong></td>
                    <td class="text-end"><strong class="text-success">$${formatearMoneda(valorRequisicionesEntregadas)}</strong></td>
                    <td>completadas</td>
                </tr>
                <tr>
                    <td>8</td>
                    <td><i class="fas fa-clock text-warning me-2"></i>Requisiciones Pendientes</td>
                    <td class="text-center"><strong>${requisicionesPendientes.length}</strong></td>
                    <td class="text-end"><strong class="text-warning">$${formatearMoneda(valorRequisicionesPendientes)}</strong></td>
                    <td>en proceso</td>
                </tr>
            `;
            
        // =====================================================
        // 5. ANÁLISIS PEPS/FIFO
        // =====================================================
        } else if (reporteActual === 'peps') {
            try {
                // Cargar datos del API endpoint /analisis-peps-fifo
                const resp = await fetch(`/api/reportes/analisis-peps-fifo`, {
                    headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
                });
                const result = await resp.json();
                
                console.log('📊 Respuesta PEPS/FIFO:', result);
                console.log('📊 Success:', result.success, 'Data length:', result.data ? result.data.length : 'null');
                
                if (result.success && result.data && result.data.length > 0) {
                    // Mostrar cada producto con sus lotes
                    let filas = [];
                    
                    result.data.forEach((producto, prodIndex) => {
                        // Mostrar cada lote del producto
                        if (producto.lotes && producto.lotes.length > 0) {
                            producto.lotes.forEach((lote, loteIndex) => {
                                filas.push(`
                                <tr>
                                    <td>${filas.length + 1}</td>
                                    <td><code>${producto.sku || 'N/A'}</code></td>
                                    <td>${producto.nombre}</td>
                                    <td><small>${lote.codigo_lote || 'N/A'}</small></td>
                                    <td>${lote.fecha_entrada ? new Date(lote.fecha_entrada).toLocaleDateString('es-MX') : 'N/A'}</td>
                                    <td class="text-center"><strong>${lote.cantidad.toFixed(2)}</strong></td>
                                    <td class="text-end">$${formatearMoneda(lote.costo_unitario)}</td>
                                    <td class="text-end"><strong>$${formatearMoneda(lote.valor_lote)}</strong></td>
                                </tr>
                                `);
                            });
                        }
                    });
                    
                    if (filas.length > 0) {
                        tbody.innerHTML = filas.join('');
                    } else {
                        tbody.innerHTML = '<tr><td colspan="8" class="text-center text-muted">No hay lotes disponibles</td></tr>';
                    }
                } else {
                    tbody.innerHTML = '<tr><td colspan="8" class="text-center text-muted">No hay productos con stock para análisis PEPS</td></tr>';
                }
            } catch (e) {
                console.error('Error cargando PEPS/FIFO:', e);
                tbody.innerHTML = '<tr><td colspan="8" class="text-center text-danger">Error al cargar datos PEPS/FIFO</td></tr>';
            }
            
        // =====================================================
        // 6. FLUJO CADENA DE SUMINISTRO
        // =====================================================
        } else if (reporteActual === 'flujo') {
            // Cargar movimientos recientes para mostrar el flujo
            let movimientos = [], ordenes = [], requisiciones = [];
            
            try {
                const movResp = await fetch(`/api/reportes/movimientos?page=1&per_page=100`, {
                    headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
                });
                const movData = await movResp.json();
                movimientos = movData.data || [];
            } catch (e) { console.error(e); }
            
            try {
                const ordResp = await fetch(`/api/compras/ordenes?page=1&per_page=50`, {
                    headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
                });
                const ordData = await ordResp.json();
                ordenes = ordData.data || [];
            } catch (e) { console.error(e); }
            
            try {
                const reqResp = await fetch(`/api/requisiciones/requisiciones?page=1&per_page=50`, {
                    headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
                });
                const reqData = await reqResp.json();
                requisiciones = reqData.data || [];
            } catch (e) { console.error(e); }
            
            // Construir flujo combinando datos
            let flujo = [];
            
            // Agregar órdenes de compra como entrada
            ordenes.forEach(o => {
                flujo.push({
                    etapa: '1. Compra',
                    documento: `OC-${o.numero || o.id}`,
                    fecha: o.fecha || 'N/A',
                    origen: o.proveedor || 'Proveedor',
                    destino: 'Almacén',
                    cantidad: o.cantidad_detalles || '-',
                    estado: o.estado,
                    tipo: 'compra'
                });
            });
            
            // Agregar movimientos de entrada
            movimientos.filter(m => m.tipo === 'ENTRADA').forEach(m => {
                flujo.push({
                    etapa: '2. Recepción',
                    documento: `MOV-${m.id}`,
                    fecha: m.fecha || 'N/A',
                    origen: 'Proveedor',
                    destino: 'Inventario',
                    cantidad: m.cantidad || 0,
                    estado: 'Completado',
                    tipo: 'entrada'
                });
            });
            
            // Agregar requisiciones como salida
            requisiciones.forEach(r => {
                flujo.push({
                    etapa: '3. Requisición',
                    documento: `REQ-${r.numero_requisicion || r.id}`,
                    fecha: r.fecha_solicitud || r.fecha || 'N/A',
                    origen: 'Almacén',
                    destino: r.solicitante || 'Solicitante',
                    cantidad: r.total_items || '-',
                    estado: r.estado,
                    tipo: 'requisicion'
                });
            });
            
            // Agregar movimientos de salida
            movimientos.filter(m => m.tipo === 'SALIDA').forEach(m => {
                flujo.push({
                    etapa: '4. Despacho',
                    documento: `MOV-${m.id}`,
                    fecha: m.fecha || 'N/A',
                    origen: 'Inventario',
                    destino: 'Usuario',
                    cantidad: m.cantidad || 0,
                    estado: 'Completado',
                    tipo: 'salida'
                });
            });
            
            // Ordenar por fecha (más recientes primero)
            flujo.sort((a, b) => {
                const fechaA = a.fecha ? new Date(a.fecha.split('/').reverse().join('-')) : new Date(0);
                const fechaB = b.fecha ? new Date(b.fecha.split('/').reverse().join('-')) : new Date(0);
                return fechaB - fechaA;
            });
            
            if (flujo.length > 0) {
                tbody.innerHTML = flujo.slice(0, 50).map(f => {
                    const etapaBadge = f.tipo === 'compra' ? 'bg-primary' :
                                       f.tipo === 'entrada' ? 'bg-success' :
                                       f.tipo === 'requisicion' ? 'bg-warning' : 'bg-danger';
                    const estadoBadge = f.estado === 'Completado' || f.estado === 'Completada' || f.estado === 'Entregada' ? 'bg-success' :
                                        f.estado === 'Pendiente' || f.estado === 'Pendiente Facturación' ? 'bg-warning' : 'bg-info';
                    return `
                    <tr>
                        <td><span class="badge ${etapaBadge}">${f.etapa}</span></td>
                        <td><code>${f.documento}</code></td>
                        <td>${f.fecha}</td>
                        <td>${f.origen}</td>
                        <td>${f.destino}</td>
                        <td class="text-center">${f.cantidad}</td>
                        <td><span class="badge ${estadoBadge}">${f.estado}</span></td>
                    </tr>
                `}).join('');
            } else {
                tbody.innerHTML = '<tr><td colspan="7" class="text-center text-muted">Sin datos de flujo disponibles</td></tr>';
            }
        }
        
    } catch (error) {
        console.error('Error cargando datos:', error);
        mostrarError('Error al cargar datos del reporte');
    }
}

/**
 * Ver evidencias de una orden de compra
 */
async function verEvidenciaOrden(ordenId) {
    try {
        const response = await fetch(`/api/compras/ordenes/${ordenId}/evidencias`, {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error('Error al cargar evidencias');
        
        const data = await response.json();
        
        if (!data.evidencias || data.evidencias.length === 0) {
            mostrarError('Esta orden no tiene evidencias adjuntas');
            return;
        }
        
        // Mostrar la primera evidencia (o galer a si hay varias)
        const evidencia = data.evidencias[0];
        const isPdf = evidencia.nombre.toLowerCase().endsWith('.pdf');
        
        document.getElementById('tituloEvidencia').textContent = `Evidencia Orden #${ordenId} - ${evidencia.nombre}`;
        document.getElementById('btnDescargarEvidencia').href = evidencia.url;
        document.getElementById('btnDescargarEvidencia').download = evidencia.nombre;
        
        if (isPdf) {
            document.getElementById('contenidoEvidencia').innerHTML = `
                <iframe src="${evidencia.url}" style="width: 100%; height: 70vh; border: none;"></iframe>
            `;
        } else {
            document.getElementById('contenidoEvidencia').innerHTML = `
                <img src="${evidencia.url}" class="img-fluid" style="max-height: 70vh;">
            `;
        }
        
        new bootstrap.Modal(document.getElementById('modalVerEvidencia')).show();
        
    } catch (error) {
        console.error('Error:', error);
        mostrarError('Error al cargar evidencias de la orden');
    }
}

/**
 * Ver PDF de requisici n
 */
async function verPDFRequisicion(requisicionId) {
    try {
        const token = localStorage.getItem('token');
        const url = `/api/requisiciones/requisiciones/${requisicionId}/exportar-pdf`;
        
        // Fetch con token en header
        const response = await fetch(url, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (!response.ok) {
            throw new Error('Error al cargar PDF');
        }
        
        // Convertir a blob
        const blob = await response.blob();
        const blobUrl = window.URL.createObjectURL(blob);
        
        document.getElementById('tituloEvidencia').textContent = `PDF Requisici n #${requisicionId}`;
        document.getElementById('btnDescargarEvidencia').href = blobUrl;
        document.getElementById('btnDescargarEvidencia').download = `requisicion_${requisicionId}.pdf`;
        
        // Usar objeto embed en lugar de iframe para mejor compatibilidad con PDFs
        document.getElementById('contenidoEvidencia').innerHTML = `
            <object data="${blobUrl}" type="application/pdf" style="width: 100%; height: 70vh;"></object>
        `;
        
        new bootstrap.Modal(document.getElementById('modalVerEvidencia')).show();
        
    } catch (error) {
        console.error('Error:', error);
        mostrarError('Error al cargar PDF de requisici n');
    }
}

/**
 * Exportar reporte a PDF
 */
function exportarReportePDF() {
    try {
        if (reporteActual === 'inventario') {
            Reportes.exportarInventarioPDF();
            mostrarExito('Descargando PDF...');
        } else {
            mostrarError('Exportaci n PDF no disponible para este reporte');
        }
    } catch (error) {
        console.error('Error en PDF:', error);
        mostrarError('Error al exportar PDF');
    }
}

/**
 * Exportar reporte a Excel
 */
async function exportarReporteExcel() {
    try {
        if (reporteActual === 'inventario') {
            Reportes.exportarInventarioExcel();
            mostrarExito('Descargando Excel...');
        } else {
            mostrarError('Exportaci n Excel no disponible para este reporte');
        }
    } catch (error) {
        console.error('Error en Excel:', error);
        mostrarError('Error al exportar Excel');
    }
}

/**
 * Mostrar mensaje de  xito
 */
function mostrarExito(mensaje) {
    const toastContainer = document.getElementById('toastContainer');
    const toastEl = document.createElement('div');
    toastEl.className = 'toast show';
    toastEl.setAttribute('role', 'alert');
    toastEl.innerHTML = `
        <div class="toast-header bg-success text-white">
            <i class="fas fa-check-circle me-2"></i>
            <strong class="me-auto"> xito</strong>
            <button type="button" class="btn-close btn-close-white" data-bs-dismiss="toast"></button>
        </div>
        <div class="toast-body">
            ${mensaje}
        </div>
    `;
    toastContainer.appendChild(toastEl);
    setTimeout(() => toastEl.remove(), 4000);
}

/**
 * Mostrar mensaje de error
 */
function mostrarError(mensaje) {
    const toastContainer = document.getElementById('toastContainer');
    const toastEl = document.createElement('div');
    toastEl.className = 'toast show';
    toastEl.setAttribute('role', 'alert');
    toastEl.innerHTML = `
        <div class="toast-header bg-danger text-white">
            <i class="fas fa-exclamation-circle me-2"></i>
            <strong class="me-auto">Error</strong>
            <button type="button" class="btn-close btn-close-white" data-bs-dismiss="toast"></button>
        </div>
        <div class="toast-body">
            ${mensaje}
        </div>
    `;
    toastContainer.appendChild(toastEl);
    setTimeout(() => toastEl.remove(), 4000);
}

/**
 * Cargar y mostrar productos en bajo stock
 */
async function cargarProductosBajoStock() {
    try {
        const resultado = await Reportes.getProductosBajoStock();
        
        if (resultado.error) {
            mostrarError(resultado.error);
            return;
        }
        
        const tbody = document.querySelector('#bajoStockTable tbody');
        if (!tbody) return;
        
        tbody.innerHTML = '';
        
        if (resultado.data.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="text-center text-muted">Sin productos en bajo stock</td></tr>';
            return;
        }
        
        resultado.data.forEach(producto => {
            const fila = `
                <tr>
                    <td>${producto.nombre}</td>
                    <td class="text-center">${parseFloat(producto.stock_actual).toFixed(2)}</td>
                    <td class="text-center">${parseFloat(producto.stock_minimo).toFixed(2)}</td>
                    <td class="text-center"><span class="badge bg-danger">${parseFloat(producto.stock_minimo - producto.stock_actual).toFixed(2)} unidades faltantes</span></td>
                    <td>$${formatearMoneda(parseFloat(producto.costo_unitario || producto.precio_unitario || 0))}</td>
                    <td class="text-center"><span class="badge bg-warning">Requiere reorden</span></td>
                </tr>
            `;
            tbody.innerHTML += fila;
        });
    } catch (error) {
        console.error('Error al cargar productos bajo stock:', error);
        mostrarError('Error al cargar datos de bajo stock');
    }
}
/**
 * Descargar reportes en PDF
 */
function descargarReportePDF(tipo) {
    try {
        const token = localStorage.getItem('token');
        let url = '';
        
        if (tipo === 'inventario') {
            url = '/api/reportes/descargar-pdf/resumen-inventario';
        } else if (tipo === 'movimientos') {
            url = '/api/reportes/descargar-pdf/movimientos';
        }
        
        if (url && token) {
            window.location.href = `${url}?token=${token}`;
        } else if (url) {
            window.location.href = url;
        }
    } catch (error) {
        console.error('Error:', error);
        mostrarError('Error al descargar PDF');
    }
}

/**
 * Descargar reportes en Excel
 */
function descargarReporteExcel(tipo) {
    try {
        const token = localStorage.getItem('token');
        let url = '';
        
        if (tipo === 'inventario') {
            url = '/api/reportes/descargar-excel/resumen-inventario';
        } else if (tipo === 'movimientos') {
            url = '/api/reportes/descargar-excel/movimientos';
        }
        
        if (url && token) {
            window.location.href = `${url}?token=${token}`;
        } else if (url) {
            window.location.href = url;
        }
    } catch (error) {
        console.error('Error:', error);
        mostrarError('Error al descargar Excel');
    }
}

/**
 * Descargar Respaldo Completo del Sistema en Excel
 * Incluye: requisiciones con flujo, detalles, entregas, resúmenes y catálogos
 */
function descargarRespaldoCompleto() {
    try {
        const token = localStorage.getItem('token');
        const url = '/api/reportes/descargar-excel/respaldo-completo';
        
        // Mostrar indicador de carga
        const btnRespaldo = document.getElementById('btnRespaldoCompleto');
        if (btnRespaldo) {
            btnRespaldo.disabled = true;
            btnRespaldo.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Generando...';
        }
        
        if (url && token) {
            // Crear un link temporal para la descarga
            const link = document.createElement('a');
            link.href = `${url}?token=${token}`;
            link.click();
            
            // Restaurar botón después de unos segundos
            setTimeout(() => {
                if (btnRespaldo) {
                    btnRespaldo.disabled = false;
                    btnRespaldo.innerHTML = '<i class="fas fa-database me-2"></i>Respaldo Completo';
                }
                mostrarExito('Respaldo generado exitosamente');
            }, 3000);
        } else if (url) {
            window.location.href = url;
        }
    } catch (error) {
        console.error('Error:', error);
        mostrarError('Error al generar respaldo completo');
        
        // Restaurar botón en caso de error
        const btnRespaldo = document.getElementById('btnRespaldoCompleto');
        if (btnRespaldo) {
            btnRespaldo.disabled = false;
            btnRespaldo.innerHTML = '<i class="fas fa-database me-2"></i>Respaldo Completo';
        }
    }
}


// ============================================================
// FUNCIONES PARA BALANCE FINANCIERO
// ============================================================

/**
 * Mostrar secci n de balance financiero
 */
function mostrarSeccionBalance() {
    const seccionBalance = document.getElementById('seccionBalanceFinanciero');
    const cardDetalles = document.getElementById('cardTablaDetalles');
    const estadisticas = document.getElementById('estadisticasContainer');
    
    if (seccionBalance) seccionBalance.style.display = 'block';
    if (cardDetalles) cardDetalles.style.display = 'none';
    if (estadisticas) estadisticas.style.display = 'none';
    
    // Ocultar gr ficos normales
    const graficosRow = document.querySelector('.row.mb-4:has(#chartInventario)');
    if (graficosRow) graficosRow.style.display = 'none';
}

/**
 * Ocultar secci n de balance financiero
 */
function ocultarSeccionBalance() {
    const seccionBalance = document.getElementById('seccionBalanceFinanciero');
    const cardDetalles = document.getElementById('cardTablaDetalles');
    const estadisticas = document.getElementById('estadisticasContainer');
    
    if (seccionBalance) seccionBalance.style.display = 'none';
    if (cardDetalles) cardDetalles.style.display = 'block';
    if (estadisticas) estadisticas.style.display = 'flex';
    
    // Mostrar gr ficos normales
    const graficosRow = document.querySelector('.row.mb-4:has(#chartInventario)');
    if (graficosRow) graficosRow.style.display = 'flex';
}

/**
 * Cargar balance financiero concentrado
 */
async function cargarBalanceFinanciero() {
    try {
        const token = localStorage.getItem('token');
        console.log('Token disponible:', !!token);
        
        const fechaInicio = document.getElementById('filtroFechaInicio')?.value || '';
        const fechaFin = document.getElementById('filtroFechaFin')?.value || '';
        
        let url = '/api/reportes/balance-financiero';
        const params = [];
        if (fechaInicio) params.push(`fecha_inicio=${fechaInicio}`);
        if (fechaFin) params.push(`fecha_fin=${fechaFin}`);
        if (params.length) url += '?' + params.join('&');
        
        console.log('Llamando API:', url);
        
        const response = await fetch(url, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        console.log('Respuesta status:', response.status);
        
        const data = await response.json();
        console.log('Datos del API:', data);
        
        if (data.success || (data.entradas && data.salidas)) {
            // Actualizar tarjetas
            const entradas = data.entradas.monto_total || 0;
            const cantFacturas = data.entradas.cantidad || 0;
            const salidas = data.salidas.monto_total || 0;
            const cantReq = data.salidas.cantidad || 0;
            const balance = data.balance?.monto || 0;
            
            console.log('Mostrando datos:', {entradas, cantFacturas, salidas, cantReq, balance});
            
            document.getElementById('balanceEntradas').textContent = 
                `$${formatearMoneda(entradas)}`;
            document.getElementById('balanceCantFacturas').textContent = 
                `${cantFacturas} facturas`;
            
            document.getElementById('balanceSalidas').textContent = 
                `$${formatearMoneda(salidas)}`;
            document.getElementById('balanceCantReq').textContent = 
                `${cantReq} requisiciones`;
            
            const balanceEl = document.getElementById('balanceTotal');
            balanceEl.textContent = `$${formatearMoneda(balance)}`;
            balanceEl.className = data.balance?.tipo === 'positivo' ? 'text-success' : 'text-danger';
            
            document.getElementById('balanceDescripcion').textContent = data.balance?.descripcion || 'Balance';
            
            // Cargar desglose
            await cargarDesgloseRequisiciones();
        } else {
            console.error('Respuesta sin éxito:', data);
            mostrarError('Error al cargar balance financiero');
        }
    } catch (error) {
        console.error('Error cargando balance:', error);
        mostrarError('Error al cargar balance financiero: ' + error.message);
    }
}

/**
 * Cargar desglose de requisiciones
 */
async function cargarDesgloseRequisiciones() {
    try {
        const token = localStorage.getItem('token');
        console.log('Token disponible para desglose:', !!token);
        
        const fechaInicio = document.getElementById('filtroFechaInicio')?.value || '';
        const fechaFin = document.getElementById('filtroFechaFin')?.value || '';
        
        let url = '/api/reportes/requisiciones-desglosadas';
        const params = [];
        if (fechaInicio) params.push(`fecha_inicio=${fechaInicio}`);
        if (fechaFin) params.push(`fecha_fin=${fechaFin}`);
        if (params.length) url += '?' + params.join('&');
        
        console.log('Llamando API desglose:', url);
        
        const response = await fetch(url, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        console.log('Respuesta desglose status:', response.status);
        
        const data = await response.json();
        console.log('Datos desglose del API:', data);
        
        if (data.success || (data.tickets && Array.isArray(data.tickets))) {
            const tbody = document.getElementById('tbodyDesglose');
            const tickets = data.tickets || [];
            
            console.log('Procesando', tickets.length, 'tickets');
            
            if (tickets.length === 0) {
                tbody.innerHTML = `
                    <tr>
                        <td colspan="7" class="text-center text-muted py-4">
                            <i class="fas fa-inbox fa-2x mb-2 d-block"></i>
                            No hay requisiciones entregadas en el período seleccionado
                        </td>
                    </tr>
                `;
                document.getElementById('totalDesgloseGeneral').textContent = 'Total: $0.00';
                return;
            }
            
            tbody.innerHTML = tickets.map(ticket => {
                const cantItems = ticket.cantidad_items || ticket.items?.length || 0;
                const subtotal = ticket.subtotal || 0;
                console.log(`Ticket ${ticket.numero}: ${cantItems} items, subtotal: $${subtotal}`);
                return `
                <tr>
                    <td><strong>${ticket.numero}</strong></td>
                    <td>${ticket.fecha_entrega || '-'}</td>
                    <td>${ticket.solicitante}</td>
                    <td>${ticket.destino}</td>
                    <td><span class="badge bg-secondary">${cantItems}</span></td>
                    <td class="text-end"><strong>$${formatearMoneda(subtotal)}</strong></td>
                    <td>
                        <button class="btn btn-sm btn-outline-primary" onclick="verTicket(${ticket.id})" title="Ver ticket">
                            <i class="fas fa-receipt"></i>
                        </button>
                    </td>
                </tr>
            `}).join('');
            
            const totalGeneral = data.total_general || 0;
            console.log('Total general:', totalGeneral);
            
            document.getElementById('totalDesgloseGeneral').textContent = 
                `Total: $${formatearMoneda(totalGeneral)}`;
        } else {
            console.error('Respuesta desglose sin éxito:', data);
        }
    } catch (error) {
        console.error('Error cargando desglose:', error);
    }
}

/**
 * Ver ticket de una requisici n espec fica
 */
async function verTicket(requisicionId) {
    try {
        const response = await fetch(`/api/reportes/ticket-requisicion/${requisicionId}`, {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        const data = await response.json();
        
        if (data.success) {
            const ticket = data.ticket;
            
            const itemsHtml = ticket.items.map(item => `
                <tr>
                    <td>${item.sku || '-'}</td>
                    <td>${item.producto_nombre}</td>
                    <td class="text-center">${item.cantidad} ${item.unidad}</td>
                    <td class="text-end">$${formatearMoneda(item.costo_unitario)}</td>
                    <td class="text-end"><strong>$${formatearMoneda(item.importe)}</strong></td>
                </tr>
            `).join('');
            
            document.getElementById('ticketContent').innerHTML = `
                <div class="ticket-container" style="font-family: monospace; background: #f8f9fa; padding: 20px; border-radius: 8px;">
                    <div class="text-center mb-3">
                        <h4 class="mb-1"><i class="fas fa-warehouse me-2"></i>ALMAC N PINFRA</h4>
                        <p class="text-muted mb-0">Ticket de Requisici n</p>
                    </div>
                    
                    <hr style="border-style: dashed;">
                    
                    <div class="row mb-3">
                        <div class="col-6">
                            <small class="text-muted">No. Requisici n:</small><br>
                            <strong>${ticket.numero}</strong>
                        </div>
                        <div class="col-6 text-end">
                            <small class="text-muted">Estado:</small><br>
                            <span class="badge bg-success">${ticket.estado}</span>
                        </div>
                    </div>
                    
                    <div class="row mb-3">
                        <div class="col-6">
                            <small class="text-muted">Solicitante:</small><br>
                            ${ticket.solicitante}
                        </div>
                        <div class="col-6 text-end">
                            <small class="text-muted">Destino:</small><br>
                            ${ticket.destino}
                        </div>
                    </div>
                    
                    <div class="row mb-3">
                        <div class="col-6">
                            <small class="text-muted">Fecha Solicitud:</small><br>
                            ${ticket.fecha_solicitud || '-'}
                        </div>
                        <div class="col-6 text-end">
                            <small class="text-muted">Fecha Entrega:</small><br>
                            ${ticket.fecha_entrega || '-'}
                        </div>
                    </div>
                    
                    <hr style="border-style: dashed;">
                    
                    <h6 class="mb-2"><i class="fas fa-list me-2"></i>Detalle de Art culos</h6>
                    <table class="table table-sm table-bordered mb-3">
                        <thead class="table-light">
                            <tr>
                                <th>SKU</th>
                                <th>Producto</th>
                                <th class="text-center">Cant.</th>
                                <th class="text-end">P.Unit</th>
                                <th class="text-end">Importe</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${itemsHtml}
                        </tbody>
                        <tfoot class="table-dark">
                            <tr>
                                <td colspan="4" class="text-end"><strong>TOTAL:</strong></td>
                                <td class="text-end"><strong>$${formatearMoneda(ticket.subtotal)}</strong></td>
                            </tr>
                        </tfoot>
                    </table>
                    
                    ${ticket.observaciones ? `
                        <div class="alert alert-info small mb-0">
                            <i class="fas fa-info-circle me-2"></i><strong>Observaciones:</strong> ${ticket.observaciones}
                        </div>
                    ` : ''}
                    
                    <hr style="border-style: dashed;">
                    
                    <div class="text-center">
                        <small class="text-muted">
                            Generado: ${new Date().toLocaleString('es-MX')}<br>
                            Almac n PINFRA - Sistema de Gesti n
                        </small>
                    </div>
                </div>
            `;
            
            new bootstrap.Modal(document.getElementById('modalTicket')).show();
        }
    } catch (error) {
        console.error('Error cargando ticket:', error);
        mostrarError('Error al cargar ticket');
    }
}

/**
 * Imprimir ticket
 */
function imprimirTicket() {
    const contenido = document.getElementById('ticketContent').innerHTML;
    const ventana = window.open('', '_blank');
    ventana.document.write(`
        <html>
        <head>
            <title>Ticket de Requisici n</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
            <style>
                body { font-family: monospace; padding: 20px; }
                @media print { .no-print { display: none; } }
            </style>
        </head>
        <body>
            ${contenido}
            <div class="text-center mt-3 no-print">
                <button onclick="window.print()" class="btn btn-primary">Imprimir</button>
            </div>
        </body>
        </html>
    `);
    ventana.document.close();
}

/**
 * Ver desglose de requisiciones
 */
function verDesglose() {
    document.getElementById('cardDesglose').scrollIntoView({ behavior: 'smooth' });
}

/**
 * Exportar balance a PDF
 */
function exportarBalancePDF() {
    const fechaInicio = document.getElementById('filtroFechaInicio').value;
    const fechaFin = document.getElementById('filtroFechaFin').value;
    const token = localStorage.getItem('token');
    
    let url = `/api/reportes/exportar-balance-pdf?token=${token}`;
    if (fechaInicio) url += `&fecha_inicio=${fechaInicio}`;
    if (fechaFin) url += `&fecha_fin=${fechaFin}`;
    
    window.location.href = url;
}

/**
 * Exportar balance a Excel
 */
function exportarBalanceExcel() {
    const fechaInicio = document.getElementById('filtroFechaInicio').value;
    const fechaFin = document.getElementById('filtroFechaFin').value;
    const token = localStorage.getItem('token');
    
    let url = `/api/reportes/exportar-balance-excel?token=${token}`;
    if (fechaInicio) url += `&fecha_inicio=${fechaInicio}`;
    if (fechaFin) url += `&fecha_fin=${fechaFin}`;
    
    window.location.href = url;
}

