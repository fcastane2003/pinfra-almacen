/**
 * Módulo de Alertas y Recomendaciones
 * Sistema inteligente de notificaciones y sugerencias
 */

let alertasActuales = [];
let recomendacionesActuales = [];
let prediccionesActuales = [];
let alertaEnEdicion = null;
let recomendacionEnEdicion = null;

// Inicializar cuando carga la página
document.addEventListener('DOMContentLoaded', function() {
    cargarTodo();
    
    // Actualizar cada 5 minutos
    setInterval(cargarAlertas, 300000);
    setInterval(cargarRecomendaciones, 300000);
    setInterval(cargarPredicciones, 600000);
});

/**
 * Cargar todos los datos del módulo
 */
function cargarTodo() {
    cargarAlertas();
    cargarRecomendaciones();
    cargarPredicciones();
    cargarHistorial();
}

/**
 * Inicializar sistema de alertas con datos
 */
async function inicializarSistemaAlertas() {
    if (!confirm('¿Desea generar alertas y predicciones basadas en el estado actual del inventario?')) {
        return;
    }
    
    try {
        mostrarNotificacion('Generando datos del sistema...', 'info');
        
        const response = await fetch('/api/alertas/inicializar-sistema', {
            method: 'POST',
            headers: getAuthHeaders()
        });
        
        const data = await response.json();
        
        if (data.success) {
            mostrarNotificacion(
                `✅ Sistema inicializado: ${data.alertas_creadas} alertas y ${data.predicciones_creadas} predicciones creadas`, 
                'success'
            );
            // Recargar todos los datos
            cargarTodo();
        } else {
            mostrarNotificacion('Error: ' + (data.error || 'No se pudo inicializar'), 'danger');
        }
    } catch (error) {
        console.error('Error inicializando sistema:', error);
        mostrarNotificacion('Error al inicializar el sistema de alertas', 'danger');
    }
}

/**
 * Cargar todas las alertas activas del sistema
 */
function cargarAlertas() {
    fetch('/api/alertas/activas', { headers: getAuthHeaders() })
        .then(response => response.json())
        .then(data => {
            alertasActuales = data.alertas || [];
            actualizarEstadisticasAlertas();
            renderizarAlertas();
        })
        .catch(error => {
            console.error('Error cargando alertas:', error);
            mostrarError('Error al cargar alertas');
        });
}

/**
 * Cargar recomendaciones inteligentes
 */
function cargarRecomendaciones() {
    fetch('/api/alertas/recomendaciones', { headers: getAuthHeaders() })
        .then(response => response.json())
        .then(data => {
            recomendacionesActuales = data.recomendaciones || [];
            renderizarRecomendaciones();
        })
        .catch(error => {
            console.error('Error cargando recomendaciones:', error);
            mostrarError('Error al cargar recomendaciones');
        });
}

/**
 * Cargar predicciones de demanda
 */
function cargarPredicciones() {
    fetch('/api/alertas/predicciones', { headers: getAuthHeaders() })
        .then(response => response.json())
        .then(data => {
            prediccionesActuales = data.predicciones || [];
            renderizarPredicciones();
        })
        .catch(error => {
            console.error('Error cargando predicciones:', error);
            mostrarError('Error al cargar predicciones');
        });
}

/**
 * Cargar historial de alertas resueltas
 */
function cargarHistorial() {
    fetch('/api/alertas/historial', { headers: getAuthHeaders() })
        .then(response => response.json())
        .then(data => {
            renderizarHistorial(data.historial || []);
        })
        .catch(error => {
            console.error('Error cargando historial:', error);
        });
}

/**
 * Actualizar estadísticas de alertas
 */
function actualizarEstadisticasAlertas() {
    const criticas = alertasActuales.filter(a => a.prioridad === 'critica').length;
    const activas = alertasActuales.length;
    const resueltas = alertasActuales.filter(a => 
        a.fecha_resolucion && 
        new Date(a.fecha_resolucion).toDateString() === new Date().toDateString()
    ).length;
    
    document.getElementById('alertas-criticas').textContent = criticas;
    document.getElementById('alertas-activas').textContent = activas;
    document.getElementById('recomendaciones-count').textContent = recomendacionesActuales.length;
    document.getElementById('alertas-resueltas').textContent = resueltas;
}

/**
 * Renderizar lista de alertas
 */
function renderizarAlertas() {
    const container = document.getElementById('alertas-container');
    
    if (alertasActuales.length === 0) {
        container.innerHTML = `
            <div class="text-center py-5">
                <i class="fas fa-check-circle fa-3x text-success"></i>
                <p class="text-muted mt-2">No hay alertas activas</p>
            </div>
        `;
        return;
    }
    
    // Ordenar por prioridad
    const orden = { 'critica': 0, 'alta': 1, 'media': 2, 'baja': 3 };
    const alertasOrdenadas = [...alertasActuales].sort((a, b) => 
        orden[a.prioridad] - orden[b.prioridad]
    );
    
    container.innerHTML = alertasOrdenadas.map(alerta => `
        <div class="alerta-item ${alerta.prioridad}">
            <div class="d-flex justify-content-between align-items-start">
                <div class="flex-grow-1">
                    <div class="d-flex align-items-center gap-2 mb-1">
                        <h6 class="mb-0">${escapeHtml(alerta.titulo)}</h6>
                        <span class="badge badge-prioridad badge-${alerta.prioridad}">
                            ${alerta.prioridad.toUpperCase()}
                        </span>
                    </div>
                    <p class="text-muted small mb-2">${escapeHtml(alerta.descripcion)}</p>
                    <small class="text-muted">
                        <i class="fas fa-clock"></i>
                        ${formatearFecha(alerta.fecha_creacion)}
                    </small>
                </div>
                <div class="btn-group-vertical btn-group-sm ms-2">
                    <button class="btn btn-outline-success btn-sm" 
                            onclick="abrirModalResolver(${alerta.id}, '${escapeHtml(alerta.titulo)}')">
                        <i class="fas fa-check"></i>
                    </button>
                    <button class="btn btn-outline-secondary btn-sm" 
                            onclick="ignorarAlerta(${alerta.id})">
                        <i class="fas fa-times"></i>
                    </button>
                </div>
            </div>
        </div>
    `).join('');
}

/**
 * Renderizar lista de recomendaciones
 */
function renderizarRecomendaciones() {
    const container = document.getElementById('recomendaciones-container');
    
    if (recomendacionesActuales.length === 0) {
        container.innerHTML = `
            <div class="text-center py-5">
                <i class="fas fa-lightbulb fa-3x text-muted"></i>
                <p class="text-muted mt-2">Sin recomendaciones en este momento</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = recomendacionesActuales.map((rec, idx) => `
        <div class="recomendacion-item">
            <div class="d-flex justify-content-between align-items-start">
                <div class="flex-grow-1">
                    <h6 class="mb-1">
                        <i class="fas fa-lightbulb text-warning"></i>
                        ${escapeHtml(rec.titulo)}
                    </h6>
                    <p class="text-muted small mb-2">${escapeHtml(rec.descripcion)}</p>
                    <div class="d-flex gap-2 flex-wrap">
                        <small class="badge bg-info">${rec.tipo}</small>
                        <small class="badge bg-secondary">${rec.prioridad}</small>
                    </div>
                </div>
                <button class="btn btn-primary btn-sm" 
                        onclick="abrirModalImplementar(${idx}, '${escapeHtml(rec.titulo)}')">
                    <i class="fas fa-arrow-right"></i> Actuar
                </button>
            </div>
        </div>
    `).join('');
}

/**
 * Renderizar predicciones de demanda
 */
function renderizarPredicciones() {
    const container = document.getElementById('predicciones-container');
    
    if (prediccionesActuales.length === 0) {
        container.innerHTML = `
            <div class="text-center py-5">
                <i class="fas fa-chart-line fa-3x text-muted"></i>
                <p class="text-muted mt-2">Sin predicciones disponibles</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = prediccionesActuales.map(pred => {
        const tendenciaIcono = {
            'aumentando': '<i class="fas fa-arrow-up text-danger"></i>',
            'estable': '<i class="fas fa-equals text-muted"></i>',
            'disminuyendo': '<i class="fas fa-arrow-down text-success"></i>'
        };
        
        return `
            <div class="prediccion-item">
                <div class="d-flex justify-content-between align-items-start">
                    <div class="flex-grow-1">
                        <h6 class="mb-1">${escapeHtml(pred.producto_nombre)}</h6>
                        <div class="row g-2 small">
                            <div class="col-auto">
                                <strong>Demanda Estimada:</strong>
                                ${pred.demanda_predicha} unidades
                            </div>
                            <div class="col-auto">
                                <strong>Confianza:</strong>
                                <span class="badge bg-info">${pred.confianza.toFixed(0)}%</span>
                            </div>
                            <div class="col-auto">
                                <strong>Tendencia:</strong>
                                ${tendenciaIcono[pred.tendencia] || '-'}
                                ${pred.tendencia}
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        `;
    }).join('');
}

/**
 * Renderizar historial de alertas
 */
function renderizarHistorial(historial) {
    const tbody = document.getElementById('historial-tbody');
    
    if (historial.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="6" class="text-center py-4 text-muted">
                    Sin alertas resueltas
                </td>
            </tr>
        `;
        return;
    }
    
    tbody.innerHTML = historial.map(item => `
        <tr>
            <td><small>${formatearFecha(item.fecha_resolucion)}</small></td>
            <td><small>${escapeHtml(item.titulo)}</small></td>
            <td><small class="badge bg-secondary">${item.tipo}</small></td>
            <td><small class="badge badge-${item.prioridad}">${item.prioridad}</small></td>
            <td><small>${escapeHtml(item.usuario_nombre || 'Sistema')}</small></td>
            <td>
                <button class="btn btn-sm btn-outline-secondary" 
                        onclick="mostrarDetallesHistorial(${item.id})">
                    <i class="fas fa-eye"></i>
                </button>
            </td>
        </tr>
    `).join('');
}

/**
 * Abrir modal para resolver alerta
 */
function abrirModalResolver(alertaId, titulo) {
    alertaEnEdicion = alertaId;
    document.getElementById('alerta-detalles').innerHTML = `
        <strong>${escapeHtml(titulo)}</strong>
    `;
    new bootstrap.Modal(document.getElementById('modalResolverAlerta')).show();
}

/**
 * Resolver alerta
 */
function resolverAlerta() {
    const observaciones = document.getElementById('observaciones-resolver').value;
    
    fetch(`/api/alertas/${alertaEnEdicion}/resolver`, {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({
            observaciones: observaciones
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            mostrarExito('Alerta resuelta correctamente');
            bootstrap.Modal.getInstance(document.getElementById('modalResolverAlerta')).hide();
            cargarAlertas();
            cargarHistorial();
        } else {
            mostrarError(data.error || 'Error al resolver alerta');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        mostrarError('Error al resolver alerta');
    });
}

/**
 * Ignorar alerta
 */
function ignorarAlerta(alertaId) {
    if (!confirm('¿Ignorar esta alerta?')) return;
    
    fetch(`/api/alertas/${alertaId}/ignorar`, {
        method: 'POST',
        headers: getAuthHeaders()
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            mostrarExito('Alerta ignorada');
            cargarAlertas();
        } else {
            mostrarError('Error al ignorar alerta');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        mostrarError('Error al ignorar alerta');
    });
}

/**
 * Abrir modal para implementar recomendación
 */
function abrirModalImplementar(recIdx, titulo) {
    recomendacionEnEdicion = recIdx;
    document.getElementById('recomendacion-detalles').innerHTML = `
        <strong>${escapeHtml(titulo)}</strong>
    `;
    new bootstrap.Modal(document.getElementById('modalImplementarRecomendacion')).show();
}

/**
 * Implementar recomendación
 */
function implementarRecomendacion() {
    const accion = document.getElementById('accion-implementar').value;
    
    if (!accion) {
        mostrarError('Selecciona una acción');
        return;
    }
    
    const recomendacion = recomendacionesActuales[recomendacionEnEdicion];
    
    fetch('/api/alertas/implementar-recomendacion', {
        method: 'POST',
        headers: getAuthHeaders(),
        body: JSON.stringify({
            recomendacion_id: recomendacion ? recomendacion.id : null,
            accion: accion
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            mostrarExito(data.message || 'Recomendación implementada');
            bootstrap.Modal.getInstance(document.getElementById('modalImplementarRecomendacion')).hide();
            
            // Si hay redirección, ir al módulo correspondiente
            if (data.redirect) {
                setTimeout(() => {
                    window.location.href = data.redirect;
                }, 1500);
            } else {
                cargarRecomendaciones();
            }
        } else {
            mostrarError(data.error || 'Error al implementar recomendación');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        mostrarError('Error al implementar recomendación');
    });
}

/**
 * Filtrar alertas por tipo
 */
function filtrarAlertas(tipo) {
    if (!tipo) {
        renderizarAlertas();
        return;
    }
    
    const alertasFiltradas = alertasActuales.filter(a => a.tipo === tipo);
    const container = document.getElementById('alertas-container');
    
    if (alertasFiltradas.length === 0) {
        container.innerHTML = `
            <div class="text-center py-5">
                <i class="fas fa-search fa-3x text-muted"></i>
                <p class="text-muted mt-2">No hay alertas de este tipo</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = alertasFiltradas.map(alerta => `
        <div class="alerta-item ${alerta.prioridad}">
            <div class="d-flex justify-content-between align-items-start">
                <div class="flex-grow-1">
                    <h6 class="mb-0">${escapeHtml(alerta.titulo)}</h6>
                    <p class="text-muted small mb-1">${escapeHtml(alerta.descripcion)}</p>
                    <small class="text-muted">
                        <i class="fas fa-clock"></i>
                        ${formatearFecha(alerta.fecha_creacion)}
                    </small>
                </div>
            </div>
        </div>
    `).join('');
}

/**
 * Mostrar detalles en historial
 */
function mostrarDetallesHistorial(alertaId) {
    // Buscar la alerta en el historial cargado
    fetch(`/api/alertas/historial`, { headers: getAuthHeaders() })
        .then(response => response.json())
        .then(data => {
            const historial = data.historial || [];
            const alerta = historial.find(a => a.id === alertaId);
            
            if (!alerta) {
                mostrarError('No se encontró la alerta');
                return;
            }
            
            // Crear y mostrar modal con detalles
            const modalHtml = `
                <div class="modal fade" id="modalDetallesAlerta" tabindex="-1">
                    <div class="modal-dialog">
                        <div class="modal-content">
                            <div class="modal-header">
                                <h5 class="modal-title">
                                    <i class="fas fa-info-circle text-info"></i> Detalles de Alerta
                                </h5>
                                <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                            </div>
                            <div class="modal-body">
                                <div class="mb-3">
                                    <label class="form-label fw-bold">Título:</label>
                                    <p class="mb-0">${escapeHtml(alerta.titulo)}</p>
                                </div>
                                <div class="mb-3">
                                    <label class="form-label fw-bold">Descripción:</label>
                                    <p class="mb-0">${escapeHtml(alerta.descripcion || 'Sin descripción')}</p>
                                </div>
                                <div class="row mb-3">
                                    <div class="col-6">
                                        <label class="form-label fw-bold">Tipo:</label>
                                        <p class="mb-0"><span class="badge bg-secondary">${alerta.tipo}</span></p>
                                    </div>
                                    <div class="col-6">
                                        <label class="form-label fw-bold">Prioridad:</label>
                                        <p class="mb-0"><span class="badge badge-${alerta.prioridad}">${alerta.prioridad}</span></p>
                                    </div>
                                </div>
                                <div class="row mb-3">
                                    <div class="col-6">
                                        <label class="form-label fw-bold">Estado:</label>
                                        <p class="mb-0">
                                            <span class="badge ${alerta.estado === 'resuelta' ? 'bg-success' : 'bg-warning'}">
                                                ${alerta.estado === 'resuelta' ? '✓ Resuelta' : '○ Ignorada'}
                                            </span>
                                        </p>
                                    </div>
                                    <div class="col-6">
                                        <label class="form-label fw-bold">Resuelta por:</label>
                                        <p class="mb-0">${escapeHtml(alerta.usuario_nombre || 'Sistema')}</p>
                                    </div>
                                </div>
                                <div class="row">
                                    <div class="col-6">
                                        <label class="form-label fw-bold">Fecha Creación:</label>
                                        <p class="mb-0 small">${formatearFecha(alerta.fecha_creacion)}</p>
                                    </div>
                                    <div class="col-6">
                                        <label class="form-label fw-bold">Fecha Resolución:</label>
                                        <p class="mb-0 small">${formatearFecha(alerta.fecha_resolucion)}</p>
                                    </div>
                                </div>
                            </div>
                            <div class="modal-footer">
                                <button type="button" class="btn btn-secondary btn-sm" data-bs-dismiss="modal">Cerrar</button>
                            </div>
                        </div>
                    </div>
                </div>
            `;
            
            // Remover modal anterior si existe
            const existingModal = document.getElementById('modalDetallesAlerta');
            if (existingModal) {
                existingModal.remove();
            }
            
            // Agregar nuevo modal al DOM
            document.body.insertAdjacentHTML('beforeend', modalHtml);
            
            // Mostrar modal
            const modal = new bootstrap.Modal(document.getElementById('modalDetallesAlerta'));
            modal.show();
            
            // Limpiar modal al cerrar
            document.getElementById('modalDetallesAlerta').addEventListener('hidden.bs.modal', function() {
                this.remove();
            });
        })
        .catch(error => {
            console.error('Error:', error);
            mostrarError('Error al cargar detalles');
        });
}

/**
 * Helpers
 */
function formatearFecha(fecha) {
    if (!fecha) return '-';
    const d = new Date(fecha);
    const hoy = new Date();
    
    if (d.toDateString() === hoy.toDateString()) {
        return `Hoy a las ${d.toLocaleTimeString('es-ES', { hour: '2-digit', minute: '2-digit' })}`;
    }
    
    return d.toLocaleDateString('es-ES') + ' ' + 
           d.toLocaleTimeString('es-ES', { hour: '2-digit', minute: '2-digit' });
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function mostrarExito(mensaje) {
    mostrarNotificacion(mensaje, 'success');
}

function mostrarError(mensaje) {
    mostrarNotificacion(mensaje, 'danger');
}

function mostrarNotificacion(mensaje, tipo = 'info') {
    const alertClass = {
        'success': 'alert-success',
        'danger': 'alert-danger',
        'warning': 'alert-warning',
        'info': 'alert-info'
    };
    
    const iconos = {
        'success': '✓',
        'danger': '✗',
        'warning': '⚠',
        'info': 'ℹ'
    };
    
    const toast = document.createElement('div');
    toast.className = `alert ${alertClass[tipo] || 'alert-info'} position-fixed bottom-0 end-0 m-3`;
    toast.innerHTML = `${iconos[tipo] || ''} ${mensaje}`;
    toast.style.zIndex = '9999';
    toast.style.maxWidth = '400px';
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 4000);
}

/**
 * Obtener headers de autenticación
 */
function getAuthHeaders() {
    const token = localStorage.getItem('token');
    return {
        'Content-Type': 'application/json',
        'Authorization': token ? `Bearer ${token}` : ''
    };
}
