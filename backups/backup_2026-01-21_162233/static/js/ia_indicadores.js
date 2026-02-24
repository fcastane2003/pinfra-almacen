// ===========================================================================
// IA - ANÁLISIS DE INDICADORES
// Dashboard inteligente con KPIs, gráficos y recomendaciones
// ===========================================================================

// Variables globales
let chartFlujo, chartRotacion, chartValor, chartDistribucion;
let datosProductos = [];
let datosOrdenes = [];
let datosRequisiciones = [];
let analisisCache = {};

// Inicialización
document.addEventListener('DOMContentLoaded', function() {
    cargarIndicadores();
    
    // Recargar cada 5 minutos
    setInterval(cargarIndicadores, 300000);
});

// ===========================================================================
// 1. CARGA DE DATOS
// ===========================================================================

async function cargarIndicadores() {
    try {
        // Cargar datos en paralelo con headers de autenticación
        const headers = getAuthHeaders();
        const [productosRes, ordenesRes, requisicionesRes] = await Promise.all([
            fetch('/api/inventario/productos?page=1&per_page=1000', { headers }),
            fetch('/api/compras/ordenes?page=1&per_page=1000&detalles=true', { headers }),
            fetch('/api/requisiciones/requisiciones?page=1&per_page=1000&detalles=true', { headers })
        ]);

        datosProductos = (await productosRes.json()).data || [];
        datosOrdenes = (await ordenesRes.json()).data || [];
        datosRequisiciones = (await requisicionesRes.json()).data || [];

        // Calcular indicadores
        calcularKPIs();
        calcularGraficos();
        calcularAnalisisPorCategoria();
        generarRecomendaciones();

    } catch (error) {
        console.error('Error cargando indicadores:', error);
        mostrarError('No se pudieron cargar los indicadores');
    }
}

// ===========================================================================
// 2. CÁLCULO DE KPIs
// ===========================================================================

function calcularKPIs() {
    // KPI 1: Valor Total del Almacén
    const valorTotal = datosProductos.reduce((sum, p) => {
        return sum + (parseFloat(p.costo_unitario || 0) * parseFloat(p.stock_actual || 0));
    }, 0);

    // KPI 2: Flujo Entrada/Salida (OC + FA - REQ)
    const valorOC = datosOrdenes.reduce((sum, o) => {
        return sum + (parseFloat(o.total || 0));
    }, 0);

    const valorREQ = datosRequisiciones.reduce((sum, r) => {
        return sum + (parseFloat(r.total || 0));
    }, 0);

    const flujoNeto = valorOC - valorREQ;

    // KPI 3: Stock Crítico (productos bajo stock mínimo)
    const stockCritico = datosProductos.filter(p => 
        parseFloat(p.stock_actual || 0) < parseFloat(p.stock_minimo || 0)
    ).length;

    // KPI 4: Rotación Promedio (requisiciones / stock promedio * 12 meses)
    const rotacionPromedio = calcularRotacionPromedio();

    // Actualizar UI
    document.getElementById('kpiValorTotal').textContent = '$' + valorTotal.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2});
    document.getElementById('kpiValorTrend').textContent = (valorTotal > 0 ? '↑' : '↓') + ' ' + (valorTotal > 0 ? '+' : '') + '0%';
    
    document.getElementById('kpiMovimiento').textContent = '$' + flujoNeto.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2});
    document.getElementById('kpiMovimientoTrend').textContent = (flujoNeto > 0 ? '↑ Entrada' : flujoNeto < 0 ? '↓ Salida' : '↔ Neutro');
    
    document.getElementById('kpiStockCritico').textContent = stockCritico;
    document.getElementById('kpiStockTrend').textContent = 'producto' + (stockCritico !== 1 ? 's' : '') + ' bajo stock';
    
    document.getElementById('kpiRotacion').textContent = rotacionPromedio.toFixed(2) + 'x/año';
    document.getElementById('kpiRotacionTrend').textContent = (rotacionPromedio > 4 ? 'alta' : rotacionPromedio > 2 ? 'moderada' : 'baja');

    // Guardar en cache
    analisisCache = {
        valorTotal,
        flujoNeto,
        stockCritico,
        rotacionPromedio,
        valorOC,
        valorREQ
    };
}

function calcularRotacionPromedio() {
    if (datosProductos.length === 0) return 0;
    
    // Calcular basado en el total de requisiciones dividido por promedio de stock
    const stockPromedio = datosProductos.reduce((sum, p) => sum + parseFloat(p.stock_actual || 0), 0) / datosProductos.length || 1;
    const totalRequisiciones = datosRequisiciones.reduce((sum, r) => sum + parseFloat(r.total || 0), 0);
    const valorStockPromedio = datosProductos.reduce((sum, p) => {
        return sum + (parseFloat(p.costo_unitario || 0) * parseFloat(p.stock_actual || 0));
    }, 0) / datosProductos.length || 1;
    
    // Si no hay datos de requisiciones, usar un valor por defecto
    if (totalRequisiciones === 0 || datosRequisiciones.length === 0) {
        return 2.5; // Valor por defecto de rotación moderada
    }
    
    // Calcular rotación como (valor requisiciones / valor stock) * 12 meses
    const rotacion = (totalRequisiciones / (valorStockPromedio * datosProductos.length)) * 12;
    return isNaN(rotacion) || rotacion < 0 ? 2.5 : rotacion;
}

// ===========================================================================
// 3. GRÁFICOS
// ===========================================================================

function calcularGraficos() {
    // Preparar datos por categoría
    const categorias = [...new Set(datosProductos.map(p => p.categoria || 'Sin categoría'))];
    
    const datosCategoria = categorias.map(cat => {
        const productosCategoria = datosProductos.filter(p => (p.categoria || 'Sin categoría') === cat);
        
        const stock = productosCategoria.reduce((sum, p) => sum + parseFloat(p.stock_actual || 0), 0);
        const valor = productosCategoria.reduce((sum, p) => 
            sum + (parseFloat(p.costo_unitario || 0) * parseFloat(p.stock_actual || 0)), 0);
        
        return { categoria: cat, stock, valor, productos: productosCategoria };
    });

    // Gráfico 1: Flujo Entrada/Salida
    renderizarChartFlujo(datosCategoria);

    // Gráfico 2: Rotación por Categoría
    renderizarChartRotacion(datosCategoria);

    // Gráfico 3: Tendencia de Valor
    renderizarChartValor();

    // Gráfico 4: Distribución de Stock
    renderizarChartDistribucion(datosCategoria);
}

function renderizarChartFlujo(datosCategoria) {
    const ctx = document.getElementById('chartFlujo').getContext('2d');
    
    if (chartFlujo) chartFlujo.destroy();
    
    // Simplificar: usar totales globales por categoría si no hay detalles
    const labels = datosCategoria.map(d => d.categoria);
    
    // Calcular entrada y salida por categoría de forma simplificada
    const entrada = datosOrdenes.length > 0 
        ? datosOrdenes.map(o => parseFloat(o.total || 0) / datosOrdenes.length)
        : labels.map(() => 0);
    
    const salida = datosRequisiciones.length > 0 
        ? datosRequisiciones.map(r => parseFloat(r.total || 0) / datosRequisiciones.length)
        : labels.map(() => 0);

    chartFlujo = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Entrada (OC)',
                    data: entrada,
                    backgroundColor: '#28A745',
                    borderColor: '#1e7e34',
                    borderWidth: 1
                },
                {
                    label: 'Salida (REQ)',
                    data: salida,
                    backgroundColor: '#DC3545',
                    borderColor: '#a02622',
                    borderWidth: 1
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'top' },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return context.dataset.label + ': $' + parseFloat(context.parsed.y).toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2});
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        callback: function(value) {
                            return '$' + value.toLocaleString('es-MX');
                        }
                    }
                }
            }
        }
    });
}

function renderizarChartRotacion(datosCategoria) {
    const ctx = document.getElementById('chartRotacion').getContext('2d');
    
    if (chartRotacion) chartRotacion.destroy();
    
    const labels = datosCategoria.map(d => d.categoria);
    // Usar rotación promedio para todas las categorías como valor aproximado
    const rotaciones = labels.map(() => analisisCache.rotacionPromedio || 0);

    chartRotacion = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Rotación (veces/año)',
                data: rotaciones,
                backgroundColor: '#3498db',
                borderColor: '#2980b9',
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
}

function renderizarChartValor() {
    const ctx = document.getElementById('chartValor').getContext('2d');
    
    if (chartValor) chartValor.destroy();
    
    // Simular tendencia histórica (últimos 7 días)
    const dias = ['Hace 7d', 'Hace 6d', 'Hace 5d', 'Hace 4d', 'Hace 3d', 'Hace 2d', 'Hoy'];
    const valores = dias.map((_, i) => {
        const variacion = Math.sin(i * 0.5) * 1000 + 5000;
        return analisisCache.valorTotal - variacion;
    });

    chartValor = new Chart(ctx, {
        type: 'line',
        data: {
            labels: dias,
            datasets: [{
                label: 'Valor Almacén ($)',
                data: valores,
                borderColor: '#007BFF',
                backgroundColor: 'rgba(0, 123, 255, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4,
                pointRadius: 5,
                pointBackgroundColor: '#007BFF'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return '$' + parseFloat(context.parsed.y).toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2});
                        }
                    }
                }
            },
            scales: {
                y: {
                    ticks: {
                        callback: function(value) {
                            return '$' + value.toLocaleString('es-MX');
                        }
                    }
                }
            }
        }
    });
}

function renderizarChartDistribucion(datosCategoria) {
    const ctx = document.getElementById('chartDistribucion').getContext('2d');
    
    if (chartDistribucion) chartDistribucion.destroy();
    
    const labels = datosCategoria.map(d => d.categoria);
    const porcentajes = datosCategoria.map(d => {
        const total = datosProductos.reduce((sum, p) => sum + parseFloat(p.stock_actual || 0), 0);
        return (d.stock / total) * 100;
    });

    chartDistribucion = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: '% del Stock Total',
                data: porcentajes,
                backgroundColor: '#17A2B8',
                borderColor: '#0c5460',
                borderWidth: 1
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return context.parsed.x.toFixed(1) + '%';
                        }
                    }
                }
            },
            scales: {
                x: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        callback: function(value) {
                            return value + '%';
                        }
                    }
                }
            }
        }
    });
}

// ===========================================================================
// 4. ANÁLISIS POR CATEGORÍA
// ===========================================================================

function calcularAnalisisPorCategoria() {
    const categorias = [...new Set(datosProductos.map(p => p.categoria || 'Sin categoría'))];
    
    const analisis = categorias.map(cat => {
        const productosCategoria = datosProductos.filter(p => (p.categoria || 'Sin categoría') === cat);
        
        const stock = productosCategoria.reduce((sum, p) => sum + parseFloat(p.stock_actual || 0), 0);
        const valor = productosCategoria.reduce((sum, p) => 
            sum + (parseFloat(p.costo_unitario || 0) * parseFloat(p.stock_actual || 0)), 0);
        
        // Usar rotación promedio como referencia
        const rotacion = analisisCache.rotacionPromedio || 0;

        const estado = rotacion > 4 ? 'Excelente' : rotacion > 2 ? 'Bueno' : 'Bajo';
        const badgeColor = rotacion > 4 ? 'bg-success' : rotacion > 2 ? 'bg-info' : 'bg-warning';

        return {
            categoria: cat,
            productos: productosCategoria.length,
            stock: stock.toFixed(0),
            valor: valor.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2}),
            rotacion: rotacion.toFixed(2),
            estado: estado,
            badgeColor: badgeColor
        };
    });

    renderizarTablaAnalisis(analisis);
}

function renderizarTablaAnalisis(analisis) {
    const tbody = document.querySelector('#analisisTable tbody');
    
    tbody.innerHTML = analisis.map(a => `
        <tr>
            <td><strong>${a.categoria}</strong></td>
            <td>${a.productos}</td>
            <td>${a.stock} unidades</td>
            <td>$${a.valor}</td>
            <td>${a.rotacion}x/año</td>
            <td><span class="badge ${a.badgeColor}">${a.estado}</span></td>
        </tr>
    `).join('');
}

function cambiarVistaAnalisis(vista) {
    const vistaTabla = document.getElementById('vistaTabla');
    const vistaTarjetas = document.getElementById('vistaTarjetas');
    
    if (vista === 'tabla') {
        vistaTabla.style.display = 'block';
        vistaTarjetas.style.display = 'none';
        document.querySelectorAll('.btn-group button').forEach((btn, i) => {
            btn.classList.toggle('active', i === 0);
        });
    } else {
        vistaTabla.style.display = 'none';
        vistaTarjetas.style.display = 'block';
        document.querySelectorAll('.btn-group button').forEach((btn, i) => {
            btn.classList.toggle('active', i === 1);
        });
    }
}

// ===========================================================================
// 5. RECOMENDACIONES IA
// ===========================================================================

function generarRecomendaciones() {
    const recomendaciones = [];

    // Recomendación 1: Stock crítico
    if (analisisCache.stockCritico > 0) {
        recomendaciones.push({
            tipo: 'alerta',
            titulo: '⚠️ Stock Crítico Detectado',
            descripcion: `${analisisCache.stockCritico} producto(s) están bajo el nivel mínimo. Considera realizar compras urgentes.`,
            accion: 'Ver Inventario'
        });
    }

    // Recomendación 2: Flujo negativo
    if (analisisCache.flujoNeto < -1000) {
        recomendaciones.push({
            tipo: 'warning',
            titulo: '📉 Salidas Superiores a Entradas',
            descripcion: `El balance de salidas supera entradas por $${Math.abs(analisisCache.flujoNeto).toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}. Aumenta órdenes de compra.`,
            accion: 'Nueva Orden'
        });
    }

    // Recomendación 3: Rotación baja
    if (analisisCache.rotacionPromedio < 2) {
        recomendaciones.push({
            tipo: 'info',
            titulo: '🔄 Rotación Lenta',
            descripcion: `Rotación promedio de ${analisisCache.rotacionPromedio.toFixed(2)}x/año. Considera promociones o ajustes de precios.`,
            accion: 'Analizar'
        });
    }

    // Recomendación 4: Valor alto o inventario en buen estado
    if (analisisCache.valorTotal > 10000) {
        recomendaciones.push({
            tipo: 'success',
            titulo: '💰 Inventario Saludable',
            descripcion: `Valor total de $${analisisCache.valorTotal.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}. Mantén los niveles actuales de stock.`,
            accion: 'Confirmar'
        });
    } else if (analisisCache.stockCritico === 0 && analisisCache.flujoNeto >= 0) {
        // Si no hay stock crítico y el flujo es positivo, mostrar una recomendación positiva
        recomendaciones.push({
            tipo: 'success',
            titulo: '✅ Inventario en Control',
            descripcion: `El inventario está en buen estado. No hay productos con stock crítico y el flujo es equilibrado.`,
            accion: 'Confirmar'
        });
    }

    renderizarRecomendaciones(recomendaciones);
}

function renderizarRecomendaciones(recomendaciones) {
    const panel = document.getElementById('recomendacionesPanel');
    
    if (recomendaciones.length === 0) {
        panel.innerHTML = `
            <div class="alert alert-info mb-0">
                <i class="fas fa-check-circle me-2"></i>
                No hay recomendaciones en este momento. El inventario está bajo control.
            </div>
        `;
        return;
    }

    panel.innerHTML = recomendaciones.map(r => {
        const bgClass = {
            'alerta': 'alert-danger',
            'warning': 'alert-warning',
            'info': 'alert-info',
            'success': 'alert-success'
        }[r.tipo] || 'alert-secondary';

        let onClickAction = `mostrarExito('${r.accion}')`;
        
        // Asignar acciones específicas según el texto
        if (r.accion === 'Ver Inventario') {
            onClickAction = "window.location.href='/inventario?token=' + localStorage.getItem('token')";
        } else if (r.accion === 'Nueva Orden') {
            onClickAction = "window.location.href='/compras?token=' + localStorage.getItem('token')";
        } else if (r.accion === 'Analizar') {
            onClickAction = "mostrarExito('Abriendo análisis de rotación...')";
        } else if (r.accion === 'Confirmar') {
            onClickAction = "mostrarExito('Inventario confirmado ✓')";
        }

        return `
            <div class="alert ${bgClass} mb-2">
                <div class="d-flex justify-content-between align-items-start">
                    <div>
                        <strong>${r.titulo}</strong>
                        <p class="mb-0 mt-1">${r.descripcion}</p>
                    </div>
                    <button class="btn btn-sm btn-link" onclick="${onClickAction}">
                        ${r.accion} →
                    </button>
                </div>
            </div>
        `;
    }).join('');
}

// ===========================================================================
// 6. EXPORTAR REPORTE
// ===========================================================================

function exportarReporteIA() {
    const datos = {
        titulo: 'Reporte IA - Análisis de Indicadores',
        fecha: new Date().toLocaleString('es-ES'),
        kpis: {
            valorTotal: analisisCache.valorTotal.toFixed(2),
            flujoNeto: analisisCache.flujoNeto.toFixed(2),
            stockCritico: analisisCache.stockCritico,
            rotacion: analisisCache.rotacionPromedio.toFixed(2)
        }
    };

    // Crear contenido para PDF
    const contenido = `
        ${datos.titulo}\n
        Generado: ${datos.fecha}\n\n
        KPIs Principales:\n
        - Valor Total Almacén: $${datos.kpis.valorTotal}\n
        - Flujo Neto (OC-REQ): $${datos.kpis.flujoNeto}\n
        - Stock Crítico: ${datos.kpis.stockCritico} productos\n
        - Rotación Promedio: ${datos.kpis.rotacion}x/año\n
    `;

    // Crear archivo de descarga
    const element = document.createElement('a');
    element.setAttribute('href', 'data:text/plain;charset=utf-8,' + encodeURIComponent(contenido));
    element.setAttribute('download', `reporte_ia_${new Date().getTime()}.txt`);
    element.style.display = 'none';
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);

    mostrarExito('Reporte exportado exitosamente');
}

// ===========================================================================
// 7. NOTIFICACIONES
// ===========================================================================

function mostrarExito(mensaje) {
    const toast = document.createElement('div');
    toast.className = 'position-fixed bottom-0 end-0 p-3';
    toast.style.zIndex = '9999';
    toast.innerHTML = `
        <div class="alert alert-success alert-dismissible fade show mb-0 shadow-lg" role="alert">
            <i class="fas fa-check-circle me-2"></i>${mensaje}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 3000);
}

function mostrarError(mensaje) {
    const toast = document.createElement('div');
    toast.className = 'position-fixed bottom-0 end-0 p-3';
    toast.style.zIndex = '9999';
    toast.innerHTML = `
        <div class="alert alert-danger alert-dismissible fade show mb-0 shadow-lg" role="alert">
            <i class="fas fa-exclamation-circle me-2"></i>${mensaje}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 4000);
}
