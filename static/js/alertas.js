// Archivo: static/js/alertas.js
// Funciones JavaScript para el módulo de alertas

class AlertasManager {
    constructor() {
        this.currentPage = 1;
        this.currentFilters = {};
        this.autoRefreshInterval = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadAlerts();
        this.loadStatistics();
        this.setupAutoRefresh();
    }

    bindEvents() {
        // Auto-refresh toggle
        $('#autoRefresh').change((e) => {
            if (e.target.checked) {
                this.startAutoRefresh();
            } else {
                this.stopAutoRefresh();
            }
        });

        // Filter buttons
        $('.filter-btn').click((e) => {
            const filterType = $(e.target).data('filter');
            const filterValue = $(e.target).data('value');
            this.applyFilter(filterType, filterValue);
        });

        // Clear filters
        $('#clearFilters').click(() => {
            this.clearFilters();
        });
    }

    // Cargar alertas con paginación y filtros
    async loadAlerts(page = 1) {
        try {
            this.currentPage = page;
            const params = new URLSearchParams({
                pagina: page,
                por_pagina: 10,
                ...this.currentFilters
            });

            const response = await fetch(`/api/alertas/?${params}`);
            const data = await response.json();

            if (data.success) {
                this.renderAlerts(data.data.alertas);
                this.renderPagination(data.data.paginacion);
            } else {
                this.showError('Error al cargar alertas: ' + data.error);
            }
        } catch (error) {
            this.showError('Error de conexión al cargar alertas');
        }
    }

    // Cargar estadísticas
    async loadStatistics() {
        try {
            const response = await fetch('/api/alertas/estadisticas');
            const data = await response.json();

            if (data.success) {
                this.renderStatistics(data.data);
            }
        } catch (error) {
            $('#estadisticasContainer').html('<p class="text-muted">Error al cargar estadísticas</p>');
        }
    }

    // Cargar notificaciones del usuario
    async loadNotifications() {
        try {
            const response = await fetch('/api/alertas/notificaciones?solo_no_leidas=true');
            const data = await response.json();

            if (data.success) {
                this.renderNotifications(data.data);
                this.updateNotificationBadge(data.data.length);
                $('#notificacionesModal').modal('show');
            }
        } catch (error) {
            this.showError('Error al cargar notificaciones');
        }
    }

    // Renderizar alertas
    renderAlerts(alertas) {
        const container = $('#alertasContainer');

        if (alertas.length === 0) {
            container.html(`
                <div class="text-center py-5">
                    <i class="fas fa-check-circle text-success" style="font-size: 3rem;"></i>
                    <h4 class="mt-3">Todo en orden!</h4>
                    <p class="text-muted">No hay alertas activas en este momento.</p>
                </div>
            `);
            return;
        }

        let html = '';
        alertas.forEach(alerta => {
            const priorityClass = this.getPriorityClass(alerta.prioridad);
            const iconClass = this.getAlertIcon(alerta.tipo);

            html += `
                <div class="card alert-card ${priorityClass} mb-3 fade-in"
                     onclick="alertasManager.viewAlert(${alerta.id})"
                     style="cursor: pointer;">
                    <div class="card-body">
                        <div class="d-flex justify-content-between align-items-start">
                            <div class="flex-grow-1">
                                <div class="d-flex align-items-center mb-2">
                                    <i class="${iconClass} me-2"></i>
                                    <h6 class="card-title mb-0">${alerta.titulo}</h6>
                                    <span class="badge ${this.getPriorityBadgeClass(alerta.prioridad)} ms-2 priority-badge">
                                        ${alerta.prioridad}
                                    </span>
                                </div>
                                <p class="card-text text-muted small">${alerta.descripcion}</p>
                                <div class="d-flex justify-content-between align-items-center">
                                    <small class="text-muted">
                                        <i class="fas fa-calendar me-1"></i>
                                        ${new Date(alerta.fecha_creacion).toLocaleString()}
                                    </small>
                                    <small class="text-muted">
                                        Estado: <span class="badge bg-${alerta.estado === 'ACTIVA' ? 'danger' : 'success'}">${alerta.estado}</span>
                                    </small>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            `;
        });

        container.html(html);
    }

    // Renderizar estadísticas
    renderStatistics(stats) {
        const container = $('#estadisticasContainer');

        let html = `
            <div class="stats-card card text-white mb-2">
                <div class="card-body p-3">
                    <div class="d-flex justify-content-between">
                        <div>
                            <h6 class="mb-0">Alertas Hoy</h6>
                            <h4 class="mb-0">${stats.alertas_hoy || 0}</h4>
                        </div>
                        <i class="fas fa-calendar-day fa-2x opacity-75"></i>
                    </div>
                </div>
            </div>

            <div class="stats-card warning card text-white mb-2">
                <div class="card-body p-3">
                    <div class="d-flex justify-content-between">
                        <div>
                            <h6 class="mb-0">Críticas Activas</h6>
                            <h4 class="mb-0">${stats.criticas_activas || 0}</h4>
                        </div>
                        <i class="fas fa-exclamation-triangle fa-2x opacity-75"></i>
                    </div>
                </div>
            </div>
        `;

        // Agregar estadísticas por estado
        if (stats.alertas_por_estado) {
            Object.entries(stats.alertas_por_estado).forEach(([estado, count]) => {
                const estadoClass = estado === 'ACTIVA' ? 'warning' : 'success';
                html += `
                    <div class="stats-card ${estadoClass} card text-white mb-2">
                        <div class="card-body p-3">
                            <div class="d-flex justify-content-between">
                                <div>
                                    <h6 class="mb-0">${estado}</h6>
                                    <h4 class="mb-0">${count}</h4>
                                </div>
                                <i class="fas fa-info-circle fa-2x opacity-75"></i>
                            </div>
                        </div>
                    </div>
                `;
            });
        }

        container.html(html);
    }

    // Renderizar notificaciones
    renderNotifications(notificaciones) {
        const container = $('#notificacionesModalBody');

        if (notificaciones.length === 0) {
            container.html('<p class="text-muted text-center">No hay notificaciones pendientes</p>');
            return;
        }

        let html = '<div class="list-group">';
        notificaciones.forEach(notif => {
            const leidaClass = notif.leida ? '' : 'list-group-item-primary';
            html += `
                <div class="list-group-item ${leidaClass}"
                     onclick="alertasManager.markAsRead(${notif.id})"
                     style="cursor: pointer;">
                    <div class="d-flex w-100 justify-content-between">
                        <h6 class="mb-1">${notif.alerta.titulo}</h6>
                        <small>${new Date(notif.fecha_creacion).toLocaleDateString()}</small>
                    </div>
                    <p class="mb-1">${notif.alerta.descripcion}</p>
                    <small class="text-muted">
                        ${notif.leida ? 'Leída' : 'Sin leer'} • Prioridad: ${notif.alerta.prioridad}
                    </small>
                </div>
            `;
        });
        html += '</div>';

        container.html(html);
    }

    // Renderizar paginación
    renderPagination(paginacion) {
        const container = $('#paginacionContainer');
        const pagUl = $('#paginacion');

        if (paginacion.total_paginas <= 1) {
            container.hide();
            return;
        }

        container.show();

        let html = '';

        // Anterior
        if (paginacion.pagina_actual > 1) {
            html += `<li class="page-item"><a class="page-link" href="#" onclick="alertasManager.loadAlerts(${paginacion.pagina_actual - 1})">Anterior</a></li>`;
        }

        // Páginas
        for (let i = Math.max(1, paginacion.pagina_actual - 2); i <= Math.min(paginacion.total_paginas, paginacion.pagina_actual + 2); i++) {
            const activeClass = i === paginacion.pagina_actual ? 'active' : '';
            html += `<li class="page-item ${activeClass}"><a class="page-link" href="#" onclick="alertasManager.loadAlerts(${i})">${i}</a></li>`;
        }

        // Siguiente
        if (paginacion.pagina_actual < paginacion.total_paginas) {
            html += `<li class="page-item"><a class="page-link" href="#" onclick="alertasManager.loadAlerts(${paginacion.pagina_actual + 1})">Siguiente</a></li>`;
        }

        pagUl.html(html);
    }

    // Ver detalles de alerta
    async viewAlert(alertaId) {
        try {
            const response = await fetch(`/api/alertas/${alertaId}`);
            const data = await response.json();

            if (data.success) {
                this.showAlertDetails(data.data);
                $('#alertaModal').modal('show');
            }
        } catch (error) {
            this.showError('Error al cargar detalles de la alerta');
        }
    }

    // Mostrar detalles de alerta en modal
    showAlertDetails(alerta) {
        const modalBody = $('#alertaModalBody');
        const btnResolver = $('#btnResolverAlerta');
        const btnIgnorar = $('#btnIgnorarAlerta');

        $('#alertaModalTitle').text(alerta.titulo);

        let html = `
            <div class="row">
                <div class="col-md-8">
                    <h6>Descripción</h6>
                    <p>${alerta.descripcion}</p>

                    <h6>Detalles</h6>
                    <table class="table table-sm">
                        <tr><td><strong>Tipo:</strong></td><td>${alerta.tipo}</td></tr>
                        <tr><td><strong>Prioridad:</strong></td><td><span class="badge ${this.getPriorityBadgeClass(alerta.prioridad)}">${alerta.prioridad}</span></td></tr>
                        <tr><td><strong>Estado:</strong></td><td><span class="badge bg-${alerta.estado === 'ACTIVA' ? 'danger' : 'success'}">${alerta.estado}</span></td></tr>
                        <tr><td><strong>Fecha:</strong></td><td>${new Date(alerta.fecha_creacion).toLocaleString()}</td></tr>
                    </table>
                </div>
                <div class="col-md-4">
                    <div class="card">
                        <div class="card-body text-center">
                            <i class="${this.getAlertIcon(alerta.tipo)} fa-3x mb-3"></i>
                            <h6>Acciones</h6>
                        </div>
                    </div>
                </div>
            </div>
        `;

        if (alerta.datos_adicionales) {
            html += `
                <h6>Datos Adicionales</h6>
                <pre class="bg-light p-2 rounded"><code>${JSON.stringify(alerta.datos_adicionales, null, 2)}</code></pre>
            `;
        }

        modalBody.html(html);

        // Configurar botones
        if (alerta.estado === 'ACTIVA') {
            btnResolver.show().off('click').click(() => this.resolveAlert(alerta.id));
            btnIgnorar.show().off('click').click(() => this.ignoreAlert(alerta.id));
        } else {
            btnResolver.hide();
            btnIgnorar.hide();
        }
    }

    // Resolver alerta
    async resolveAlert(alertaId) {
        try {
            const response = await fetch(`/api/alertas/${alertaId}/resolver`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });

            const data = await response.json();

            if (data.success) {
                $('#alertaModal').modal('hide');
                this.loadAlerts();
                this.loadStatistics();
                this.showSuccess('Alerta resuelta exitosamente');
            } else {
                this.showError(data.error || 'Error al resolver alerta');
            }
        } catch (error) {
            this.showError('Error de conexión');
        }
    }

    // Ignorar alerta
    async ignoreAlert(alertaId) {
        try {
            const response = await fetch(`/api/alertas/${alertaId}/ignorar`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });

            const data = await response.json();

            if (data.success) {
                $('#alertaModal').modal('hide');
                this.loadAlerts();
                this.showSuccess('Alerta ignorada');
            } else {
                this.showError(data.error || 'Error al ignorar alerta');
            }
        } catch (error) {
            this.showError('Error de conexión');
        }
    }

    // Marcar notificación como leída
    async markAsRead(notificacionId) {
        try {
            await fetch(`/api/alertas/notificaciones/${notificacionId}/leer`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });

            this.loadNotifications();
        } catch (error) {
            this.showError('Error al marcar como leída');
        }
    }

    // Aplicar filtros
    applyFilter(tipo, valor) {
        this.currentFilters[tipo] = valor;
        this.loadAlerts(1);
    }

    // Limpiar filtros
    clearFilters() {
        this.currentFilters = {};
        this.loadAlerts(1);
    }

    // Funciones de administración
    async verifyAlertsAutomatically() {
        if (!confirm('¿Desea ejecutar la verificación automática de alertas?')) return;

        try {
            const response = await fetch('/api/alertas/verificar-automaticas', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });

            const data = await response.json();

            if (data.success) {
                this.showSuccess(`Verificación completada. ${data.data.alertas_generadas} alertas generadas.`);
                this.loadAlerts();
                this.loadStatistics();
            } else {
                this.showError(data.error || 'Error en verificación');
            }
        } catch (error) {
            this.showError('Error de conexión');
        }
    }

    async sendNotifications() {
        if (!confirm('¿Desea enviar las notificaciones pendientes?')) return;

        try {
            const response = await fetch('/api/alertas/enviar-notificaciones', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });

            const data = await response.json();

            if (data.success) {
                this.showSuccess(`${data.data.notificaciones_enviadas} notificaciones enviadas.`);
            } else {
                this.showError(data.error || 'Error al enviar notificaciones');
            }
        } catch (error) {
            this.showError('Error de conexión');
        }
    }

    async cleanOldAlerts() {
        const dias = prompt('¿Cuántos días de antigüedad? (por defecto 30)', '30');
        if (!dias) return;

        try {
            const response = await fetch(`/api/alertas/limpiar-antiguas?dias=${dias}`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                }
            });

            const data = await response.json();

            if (data.success) {
                this.showSuccess(`${data.data.alertas_eliminadas} alertas antiguas eliminadas.`);
                this.loadAlerts();
                this.loadStatistics();
            } else {
                this.showError(data.error || 'Error al limpiar alertas');
            }
        } catch (error) {
            this.showError('Error de conexión');
        }
    }

    // Auto-refresh
    setupAutoRefresh() {
        if ($('#autoRefresh').is(':checked')) {
            this.startAutoRefresh();
        }
    }

    startAutoRefresh() {
        this.autoRefreshInterval = setInterval(() => {
            if ($('#autoRefresh').is(':checked')) {
                this.loadAlerts();
                this.loadStatistics();
            }
        }, 30000); // 30 segundos
    }

    stopAutoRefresh() {
        if (this.autoRefreshInterval) {
            clearInterval(this.autoRefreshInterval);
            this.autoRefreshInterval = null;
        }
    }

    // Funciones de utilidad
    getPriorityClass(prioridad) {
        const classes = {
            'CRITICA': 'alert-critical',
            'ALTA': 'alert-high',
            'MEDIA': 'alert-medium',
            'BAJA': 'alert-low'
        };
        return classes[prioridad] || 'alert-low';
    }

    getPriorityBadgeClass(prioridad) {
        const classes = {
            'CRITICA': 'bg-danger',
            'ALTA': 'bg-warning',
            'MEDIA': 'bg-info',
            'BAJA': 'bg-success'
        };
        return classes[prioridad] || 'bg-secondary';
    }

    getAlertIcon(tipo) {
        const icons = {
            'STOCK_BAJO': 'fas fa-exclamation-triangle text-warning',
            'STOCK_CRITICO': 'fas fa-times-circle text-danger',
            'CADUCIDAD_PROXIMA': 'fas fa-clock text-info',
            'MOVIMIENTO_INUSUAL': 'fas fa-chart-line text-primary',
            'EXCESO_ENTREGA': 'fas fa-plus-circle text-success'
        };
        return icons[tipo] || 'fas fa-bell text-secondary';
    }

    updateNotificationBadge(count) {
        const badge = $('#notificationCount');
        if (count > 0) {
            badge.text(count).show();
        } else {
            badge.hide();
        }
    }

    // Funciones de UI
    showSuccess(mensaje) {
        this.showToast(mensaje, 'success');
    }

    showError(mensaje) {
        this.showToast(mensaje, 'danger');
    }

    showToast(mensaje, tipo) {
        const toast = $(`
            <div class="toast align-items-center text-white bg-${tipo} border-0" role="alert">
                <div class="d-flex">
                    <div class="toast-body">
                        <i class="fas fa-${tipo === 'success' ? 'check-circle' : 'exclamation-triangle'} me-2"></i>
                        ${mensaje}
                    </div>
                    <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
                </div>
            </div>
        `);

        $('#alertasContainer').prepend(toast);
        const bsToast = new bootstrap.Toast(toast[0]);
        bsToast.show();

        setTimeout(() => toast.remove(), 5000);
    }
}

// Funciones globales para acceso desde HTML
function verificarAlertasAutomaticas() {
    alertasManager.verifyAlertsAutomatically();
}

function enviarNotificaciones() {
    alertasManager.sendNotifications();
}

function limpiarAlertasAntiguas() {
    alertasManager.cleanOldAlerts();
}

function cargarEstadisticas() {
    alertasManager.loadStatistics();
}

function cargarNotificaciones() {
    alertasManager.loadNotifications();
}

function filtrarAlertas(tipo, valor) {
    alertasManager.applyFilter(tipo, valor);
}

function limpiarFiltros() {
    alertasManager.clearFilters();
}

// Inicializar cuando el DOM esté listo
$(document).ready(function() {
    window.alertasManager = new AlertasManager();
});