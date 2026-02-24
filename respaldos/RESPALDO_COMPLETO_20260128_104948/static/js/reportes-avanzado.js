/**
 * Módulo Reportes Avanzado
 * Análisis PEPS/FIFO, Flujos, Ciclo de Vida y KPIs Gerenciales
 */

let charts = {
    stockCategoria: null,
    valorCategoria: null,
    movimientosTipo: null,
    tendencias: null,
    flujo: null,
    eficiencia: null
};

document.addEventListener('DOMContentLoaded', async () => {
    // Establecer fechas por defecto
    const hoy = new Date();
    const hace30dias = new Date(hoy.getTime() - (30 * 24 * 60 * 60 * 1000));
    
    document.getElementById('filtroFechaFin').value = hoy.toISOString().split('T')[0];
    document.getElementById('filtroFechaInicio').value = hace30dias.toISOString().split('T')[0];
    
    // Cargar todos los datos
    await actualizarTodos();
});

async function actualizarTodos() {
    showNotification('Actualizando datos...', 'info');
    try {
        await Promise.all([
            actualizarResumen(),
            actualizarAnalisisPEPS(),
            // actualizarFlujoSuministro(), // Endpoint no disponible (404)
            actualizarCicloVida(),
            actualizarKPIs()
        ]);
        showNotification('Datos actualizados correctamente', 'success');
    } catch (error) {
        console.error('Error actualizando datos:', error);
        showNotification('Error al actualizar datos', 'danger');
    }
}

// ========== RESUMEN GENERAL ==========
async function actualizarResumen() {
    try {
        // Obtener resumen general
        const resumenResp = await fetch('/api/reportes/resumen', {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        const resumen = await resumenResp.json();
        
        // Actualizar KPIs principales
        document.getElementById('kpiProductosActivos').textContent = resumen.total_productos;
        document.getElementById('kpiValorInventario').textContent = '$' + resumen.valor_inventario.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2});
        document.getElementById('kpiStockCritico').textContent = resumen.stock_bajo;
        document.getElementById('kpiMovimientos').textContent = resumen.movimientos_hoy;
        
        // Obtener productos para gráficos
        const productosResp = await fetch('/api/inventario/productos?page=1&per_page=1000', {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        const productosData = await productosResp.json();
        const productos = productosData.data || [];
        
        // Agrupar por categoría
        const porCategoria = {};
        productos.forEach(p => {
            const cat = p.categoria || 'Sin Categoría';
            if (!porCategoria[cat]) {
                porCategoria[cat] = { stock: 0, valor: 0, entradas: 0, salidas: 0 };
            }
            porCategoria[cat].stock += p.stock_actual || 0;
            porCategoria[cat].valor += (p.stock_actual || 0) * (p.costo_unitario || 0);
        });
        
        // Gráfico Stock por Categoría
        crearGraficoStock(porCategoria);
        
        // Gráfico Valor por Categoría
        crearGraficoValor(porCategoria);
        
        // Obtener movimientos para gráficos de movimientos y tendencias
        const movimientosResp = await fetch('/api/reportes/movimientos', {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        const movimientosData = await movimientosResp.json();
        
        // Gráfico Movimientos por Tipo
        crearGraficoMovimientosTipo(movimientosData.movimientos || []);
        
        // Gráfico Tendencias de Entradas vs Salidas
        crearGraficoTendencias(movimientosData.movimientos || []);
        
    } catch (error) {
        console.error('Error en resumen:', error);
    }
}

function crearGraficoStock(porCategoria) {
    const ctx = document.getElementById('chartStockCategoria');
    if (!ctx) return;
    
    const categorias = Object.keys(porCategoria);
    const stocks = categorias.map(c => porCategoria[c].stock);
    
    if (charts.stockCategoria) charts.stockCategoria.destroy();
    charts.stockCategoria = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: categorias,
            datasets: [{
                label: 'Stock Disponible',
                data: stocks,
                backgroundColor: '#4ECDC4',
                borderColor: '#2C9B8E',
                borderWidth: 1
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

function crearGraficoValor(porCategoria) {
    const ctx = document.getElementById('chartValorCategoria');
    if (!ctx) return;
    
    const categorias = Object.keys(porCategoria);
    const valores = categorias.map(c => porCategoria[c].valor);
    
    if (charts.valorCategoria) charts.valorCategoria.destroy();
    charts.valorCategoria = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: categorias,
            datasets: [{
                data: valores,
                backgroundColor: ['#FF6B6B', '#4ECDC4', '#95E1D3', '#F38181', '#FFDAB9'],
                borderColor: '#fff',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { position: 'right' } }
        }
    });
}

function crearGraficoMovimientosTipo(movimientos) {
    const ctx = document.getElementById('chartMovimientosTipo');
    if (!ctx) return;
    
    // Contar movimientos por tipo
    let entradas = 0;
    let salidas = 0;
    
    movimientos.forEach(m => {
        if (m.tipo === 'ENTRADA') {
            entradas += m.cantidad || 0;
        } else if (m.tipo === 'SALIDA') {
            salidas += m.cantidad || 0;
        }
    });
    
    if (charts.movimientosTipo) charts.movimientosTipo.destroy();
    charts.movimientosTipo = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Entradas', 'Salidas'],
            datasets: [{
                label: 'Cantidad de Movimientos',
                data: [entradas, salidas],
                backgroundColor: ['#4ECDC4', '#FF6B6B'],
                borderColor: ['#2D9B9B', '#CC5555'],
                borderWidth: 2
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

function crearGraficoTendencias(movimientos) {
    const ctx = document.getElementById('chartTendencias');
    if (!ctx) return;
    
    // Agrupar movimientos por fecha
    const porFecha = {};
    
    movimientos.forEach(m => {
        const fecha = m.fecha_movimiento ? m.fecha_movimiento.split('T')[0] : new Date().toISOString().split('T')[0];
        
        if (!porFecha[fecha]) {
            porFecha[fecha] = { entradas: 0, salidas: 0 };
        }
        
        if (m.tipo === 'ENTRADA') {
            porFecha[fecha].entradas += m.cantidad || 0;
        } else if (m.tipo === 'SALIDA') {
            porFecha[fecha].salidas += m.cantidad || 0;
        }
    });
    
    // Obtener fechas ordenadas (íºltimos 14 días)
    const fechas = Object.keys(porFecha).sort().slice(-14);
    const entradas = fechas.map(f => porFecha[f].entradas);
    const salidas = fechas.map(f => porFecha[f].salidas);
    
    if (charts.tendencias) charts.tendencias.destroy();
    charts.tendencias = new Chart(ctx, {
        type: 'line',
        data: {
            labels: fechas,
            datasets: [
                {
                    label: 'Entradas',
                    data: entradas,
                    borderColor: '#4ECDC4',
                    backgroundColor: 'rgba(78, 205, 196, 0.1)',
                    tension: 0.3,
                    fill: true,
                    borderWidth: 2
                },
                {
                    label: 'Salidas',
                    data: salidas,
                    borderColor: '#FF6B6B',
                    backgroundColor: 'rgba(255, 107, 107, 0.1)',
                    tension: 0.3,
                    fill: true,
                    borderWidth: 2
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: true } },
            scales: { y: { beginAtZero: true } }
        }
    });
}

// ========== ANíLISIS PEPS/FIFO ==========
async function actualizarAnalisisPEPS() {
    try {
        const pepsResp = await fetch('/api/reportes/analisis-peps-fifo', {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        const pepsData = await pepsResp.json();
        
        if (pepsData.error) {
            console.error('Error PEPS:', pepsData.error);
            return;
        }
        
        const datos = pepsData.data || [];
        const resumen = pepsData.resumen || {};
        
        // Actualizar métricas - convertir a níºmero si es necesario
        const rotacionPromedio = Number(resumen.rotacion_promedio) || 0;
        const diasPromedio = Number(resumen.dias_promedio_inventario) || 0;
        
        document.getElementById('pepsRotacionPromedio').textContent = rotacionPromedio.toFixed(2);
        document.getElementById('pepsDiasDisponible').textContent = diasPromedio.toFixed(2);
        document.getElementById('pepsEdadPromedio').textContent = (datos.length > 0 ? 
            (datos.reduce((s, d) => s + d.edad_promedio_dias, 0) / datos.length).toFixed(1) : 0);
        
        // Cargar tabla
        const tbody = document.getElementById('tablaBodyPEPS');
        if (tbody) {
            tbody.innerHTML = datos.map(d => `
                <tr>
                    <td><strong>${d.nombre}</strong></td>
                    <td>${d.codigo}</td>
                    <td>${(Number(d.stock_actual) || 0).toFixed(2)}</td>
                    <td><span class="badge bg-info">${(Number(d.indice_rotacion) || 0).toFixed(2)}</span></td>
                    <td>${(Number(d.dias_inventario_disponible) || 0).toFixed(1)} días</td>
                    <td><span class="badge ${d.eficiencia_peps === 'í“ptima' ? 'bg-success' : 'bg-warning'}">${d.eficiencia_peps}</span></td>
                    <td>$${(Number(d.valor_inventario) || 0).toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}</td>
                </tr>
            `).join('');
        }
    } catch (error) {
        console.error('Error PEPS:', error);
    }
}

// ========== FLUJO CADENA SUMINISTRO ==========
async function actualizarFlujoSuministro() {
    try {
        const flujoResp = await fetch('/api/reportes/flujo-cadena-suministro?dias=30', {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        // Verificar si el endpoint existe (404)
        if (flujoResp.status === 404) {
            console.warn('Endpoint de flujo no disponible (404)');
            return;
        }
        
        const flujoData = await flujoResp.json();
        
        if (flujoData.error) {
            console.error('Error Flujo:', flujoData.error);
            return;
        }
        
        const etapas = flujoData.etapas || {};
        const eficiencia = flujoData.eficiencia || {};
        
        // Actualizar níºmeros en diagrama
        document.getElementById('flujoCompras').textContent = etapas.compras?.cantidad || 0;
        document.getElementById('flujoRecepcion').textContent = etapas.recepcion?.cantidad || 0;
        document.getElementById('flujoAlmacen').textContent = etapas.almacenamiento_entrada?.cantidad_movimientos || 0;
        document.getElementById('flujoDistribucion').textContent = etapas.distribucion?.requisiciones_completadas || 0;
        
        // Actualizar métricas de eficiencia
        document.getElementById('flujoTasaCumplimiento').textContent = 
            (Number(eficiencia.ordenes_completadas_porcentaje) || 0).toFixed(1) + '%';
        document.getElementById('flujoTasaCumplimientoBar').style.width = 
            (Number(eficiencia.ordenes_completadas_porcentaje) || 0) + '%';
        document.getElementById('flujoRatioEntrSalida').textContent = 
            (Number(eficiencia.flujo_entrada_salida_ratio) || 0).toFixed(2) + 'x';
        
        // Crear gráfico de flujo
        crearGraficoFlujo(etapas);
        
    } catch (error) {
        console.error('Error Flujo:', error);
    }
}

function crearGraficoFlujo(etapas) {
    const ctx = document.getElementById('chartFlujo');
    if (!ctx) return;
    
    if (charts.flujo) charts.flujo.destroy();
    charts.flujo = new Chart(ctx, {
        type: 'line',
        data: {
            labels: ['Compras', 'Recepción', 'Almacén', 'Distribución'],
            datasets: [{
                label: 'Cantidad de Operaciones',
                data: [
                    etapas.compras?.cantidad || 0,
                    etapas.recepcion?.cantidad || 0,
                    etapas.almacenamiento_entrada?.cantidad_movimientos || 0,
                    etapas.distribucion?.requisiciones_completadas || 0
                ],
                borderColor: '#4ECDC4',
                backgroundColor: 'rgba(78, 205, 196, 0.1)',
                borderWidth: 3,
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

// ========== CICLO DE VIDA PRODUCTO ==========
async function actualizarCicloVida() {
    try {
        const cicloResp = await fetch('/api/reportes/ciclo-vida-producto', {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        const cicloData = await cicloResp.json();
        
        if (cicloData.error) {
            console.error('Error Ciclo:', cicloData.error);
            return;
        }
        
        const datos = cicloData.data || [];
        const resumen = cicloData.resumen || {};
        
        // Actualizar contadores por fase
        document.getElementById('cicloIntroduccion').textContent = resumen.introduccion || 0;
        document.getElementById('cicloCrecimiento').textContent = resumen.crecimiento || 0;
        document.getElementById('cicloMadurez').textContent = resumen.madurez || 0;
        document.getElementById('cicloDeclive').textContent = resumen.declive || 0;
        
        // Cargar tabla
        const tbody = document.getElementById('tablaBodyCicloVida');
        if (tbody) {
            tbody.innerHTML = datos.map(d => {
                const colorFase = {
                    'Introducción': 'primary',
                    'Crecimiento': 'success',
                    'Madurez': 'warning',
                    'Declive': 'danger'
                }[d.fase] || 'secondary';
                
                return `
                    <tr>
                        <td><strong>${d.nombre}</strong></td>
                        <td><span class="badge bg-${colorFase}">${d.fase}</span></td>
                        <td>${d.dias_en_almacen} días</td>
                        <td>${d.stock_actual.toFixed(2)}</td>
                        <td>${d.velocidad_consumo_promedio.toFixed(2)} u/día</td>
                        <td><small>${d.recomendacion}</small></td>
                    </tr>
                `;
            }).join('');
        }
    } catch (error) {
        console.error('Error Ciclo:', error);
    }
}

// ========== KPIs GERENCIALES ==========
async function actualizarKPIs() {
    try {
        const kpisResp = await fetch('/api/reportes/kpis-avanzados?dias=30', {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        const kpisData = await kpisResp.json();
        
        if (kpisData.error) {
            console.error('Error KPIs:', kpisData.error);
            return;
        }
        
        // Actualizar métricas
        const inv = kpisData.inventario || {};
        const ef = kpisData.eficiencia || {};
        
        document.getElementById('kpiInvValor').textContent = '$' + (inv.valor_total || 0).toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2});
        document.getElementById('kpiRotacion').textContent = (ef.rotacion_promedio || 0).toFixed(2);
        document.getElementById('kpiPrecision').textContent = (ef.precision_inventario_porcentaje || 0).toFixed(1) + '%';
        document.getElementById('kpiCumplimiento').textContent = (ef.tasa_cumplimiento_compra_porcentaje || 0).toFixed(1) + '%';
        
        // Alertas
        const alertasDiv = document.getElementById('kpiAlertas');
        const alertas = kpisData.alertas || [];
        if (alertas.length > 0) {
            alertasDiv.innerHTML = alertas.map(a => `
                <div class="alert alert-warning mb-2">
                    <i class="fas fa-exclamation-triangle me-2"></i>${a}
                </div>
            `).join('');
        }
        
        // Gráfico de eficiencia
        crearGraficoEficiencia(ef);
        
    } catch (error) {
        console.error('Error KPIs:', error);
    }
}

function crearGraficoEficiencia(eficiencia) {
    const ctx = document.getElementById('chartEficiencia');
    if (!ctx) return;
    
    if (charts.eficiencia) charts.eficiencia.destroy();
    charts.eficiencia = new Chart(ctx, {
        type: 'radar',
        data: {
            labels: ['Precisión', 'Cumplimiento', 'Rotación', 'Cobertura'],
            datasets: [{
                label: 'Eficiencia (%)',
                data: [
                    eficiencia.precision_inventario_porcentaje || 0,
                    eficiencia.tasa_cumplimiento_compra_porcentaje || 0,
                    Math.min((eficiencia.rotacion_promedio || 0) * 10, 100),
                    eficiencia.cobertura_de_demanda_porcentaje || 0
                ],
                borderColor: '#4ECDC4',
                backgroundColor: 'rgba(78, 205, 196, 0.3)',
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: { r: { beginAtZero: true, max: 100 } }
        }
    });
}

// ========== UTILIDADES ==========
function exportarReportePDF() {
    showNotification('Generando PDF completo...', 'info');
    const token = localStorage.getItem('token');
    const url = '/api/reportes/descargar-pdf/reporte-avanzado-completo';
    
    if (token) {
        window.location.href = `${url}?token=${token}`;
    } else {
        window.location.href = url;
    }
}

function exportarReporteExcel() {
    showNotification('Generando Excel completo...', 'info');
    const token = localStorage.getItem('token');
    const url = '/api/reportes/descargar-excel/reporte-avanzado-completo';
    
    if (token) {
        window.location.href = `${url}?token=${token}`;
    } else {
        window.location.href = url;
    }
}

// ========== DESCARGAR REPORTES CORPORATIVOS ==========

function descargarReportePDF(tipo) {
    try {
        const token = localStorage.getItem('token');
        let url = '';
        
        if (tipo === 'inventario') {
            url = '/api/reportes/descargar-pdf/resumen-inventario';
        } else if (tipo === 'movimientos') {
            url = '/api/reportes/descargar-pdf/movimientos';
        } else if (tipo === 'peps-fifo') {
            url = '/api/reportes/descargar-pdf/analisis-peps-fifo';
        } else if (tipo === 'ciclo-vida') {
            url = '/api/reportes/descargar-pdf/ciclo-vida';
        }
        
        if (url && token) {
            window.location.href = `${url}?token=${token}`;
        } else if (url) {
            window.location.href = url;
        }
    } catch (error) {
        console.error('Error:', error);
        showNotification('Error al descargar PDF', 'danger');
    }
}

function descargarReporteExcel(tipo) {
    try {
        const token = localStorage.getItem('token');
        let url = '';
        
        if (tipo === 'inventario') {
            url = '/api/reportes/descargar-excel/resumen-inventario';
        } else if (tipo === 'movimientos') {
            url = '/api/reportes/descargar-excel/movimientos';
        } else if (tipo === 'peps-fifo') {
            url = '/api/reportes/descargar-excel/analisis-peps-fifo';
        } else if (tipo === 'ciclo-vida') {
            url = '/api/reportes/descargar-excel/ciclo-vida';
        }
        
        if (url && token) {
            window.location.href = `${url}?token=${token}`;
        } else if (url) {
            window.location.href = url;
        }
    } catch (error) {
        console.error('Error:', error);
        showNotification('Error al descargar Excel', 'danger');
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
        
        // Mostrar notificación de inicio
        showNotification('Generando respaldo completo del sistema...', 'info');
        
        if (url && token) {
            // Crear un link temporal para la descarga
            const link = document.createElement('a');
            link.href = `${url}?token=${token}`;
            link.click();
            
            // Restaurar botón después de unos segundos
            setTimeout(() => {
                if (btnRespaldo) {
                    btnRespaldo.disabled = false;
                    btnRespaldo.innerHTML = '<i class="fas fa-database me-2"></i>Respaldo Sistema';
                }
                showNotification('Respaldo generado exitosamente', 'success');
            }, 3000);
        } else if (url) {
            window.location.href = url;
        }
    } catch (error) {
        console.error('Error:', error);
        showNotification('Error al generar respaldo completo', 'danger');
        
        // Restaurar botón en caso de error
        const btnRespaldo = document.getElementById('btnRespaldoCompleto');
        if (btnRespaldo) {
            btnRespaldo.disabled = false;
            btnRespaldo.innerHTML = '<i class="fas fa-database me-2"></i>Respaldo Sistema';
        }
    }
}

function showNotification(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.setAttribute('role', 'alert');
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
    `;
    
    const container = document.querySelector('.content-main') || document.body;
    container.insertBefore(alertDiv, container.firstChild);
    
    setTimeout(() => {
        alertDiv.remove();
    }, 5000);
}


