/**
 * Módulo de Reportes de Auditoría de Requisiciones
 * Funcionalidad: Generar, listar y descargar reportes de auditoría
 */

/**
 * Función para obtener token (siempre actualizado)
 */
function obtenerToken() {
    return localStorage.getItem('token');
}

const API_BASE_AUDITORIA = '/api/reportes-auditoria';

/**
 * Genera reporte de auditoría COMPLETO
 */
function generarReporteAuditoriaCompleto() {
    mostrarSpinner('Generando reporte completo...');
    
    const token = obtenerToken();
    if (!token) {
        mostrarNotificacion('No hay sesión activa. Por favor inicia sesión.', 'warning');
        ocultarSpinner();
        return;
    }
    
    fetch(`${API_BASE_AUDITORIA}/generar`, {
        method: 'POST',
        headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ completo: true })
    })
    .then(response => {
        if (response.status === 422) {
            throw new Error('Solicitud no válida (422). Verifica tu sesión.');
        }
        if (response.status === 401) {
            throw new Error('No autorizado. Tu sesión ha expirado.');
        }
        if (!response.ok) throw new Error(`Error ${response.status}`);
        return response.json();
    })
    .then(data => {
        if (data.status === 'success') {
            mostrarNotificacion(`Reporte generado: ${data.archivo}`, 'success');
            cargarListadoReportesAuditoria();
            setTimeout(() => descargarReporte(data.archivo), 500);
        } else {
            mostrarNotificacion(`Error: ${data.error}`, 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        mostrarNotificacion(error.message || 'Error al generar el reporte', 'error');
    })
    .finally(() => ocultarSpinner());
}

/**
 * Genera reporte de auditoría por RANGO
 */
function generarReporteAuditoriaRango() {
    const inicio = document.getElementById('filtroInicio').value;
    const fin = document.getElementById('filtroFin').value;

    if (!inicio || !fin) {
        mostrarNotificacion('Por favor ingrese tanto el valor inicial como el final', 'warning');
        return;
    }

    if (parseInt(inicio) > parseInt(fin)) {
        mostrarNotificacion('El valor inicial debe ser menor que el final', 'warning');
        return;
    }

    const token = obtenerToken();
    if (!token) {
        mostrarNotificacion('No hay sesión activa. Por favor inicia sesión.', 'warning');
        return;
    }

    mostrarSpinner(`Generando reporte (${inicio} - ${fin})...`);
    
    fetch(`${API_BASE_AUDITORIA}/generar`, {
        method: 'POST',
        headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            numero_inicio: parseInt(inicio),
            numero_fin: parseInt(fin)
        })
    })
    .then(response => {
        if (response.status === 422) {
            throw new Error('Solicitud no válida (422). Verifica tu sesión.');
        }
        if (response.status === 401) {
            throw new Error('No autorizado. Tu sesión ha expirado.');
        }
        if (!response.ok) throw new Error(`Error ${response.status}`);
        return response.json();
    })
    .then(data => {
        if (data.status === 'success') {
            mostrarNotificacion(`Reporte generado: ${data.archivo}`, 'success');
            cargarListadoReportesAuditoria();
            setTimeout(() => descargarReporte(data.archivo), 500);
        } else {
            mostrarNotificacion(`Error: ${data.error}`, 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        mostrarNotificacion(error.message || 'Error al generar el reporte', 'error');
    })
    .finally(() => ocultarSpinner());
}

/**
 * Carga el listado de reportes generados
 */
function cargarListadoReportesAuditoria() {
    const token = obtenerToken();
    
    if (!token) {
        console.log('No hay token de autenticación');
        renderizarReportesAuditoria([]);
        return;
    }
    
    fetch(`${API_BASE_AUDITORIA}/listar`, {
        method: 'GET',
        headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
        }
    })
    .then(response => {
        if (!response.ok) {
            if (response.status === 422 || response.status === 401) {
                console.warn(`Error ${response.status} al cargar reportes`);
                renderizarReportesAuditoria([]);
                return;
            }
            throw new Error(`Error ${response.status}`);
        }
        return response.json();
    })
    .then(data => {
        if (data && data.status === 'success' && data.reportes) {
            renderizarReportesAuditoria(data.reportes);
        } else {
            renderizarReportesAuditoria([]);
        }
    })
    .catch(error => {
        console.error('Error al cargar reportes:', error);
        renderizarReportesAuditoria([]);
    });
}

/**
 * Renderiza la tabla de reportes
 */
function renderizarReportesAuditoria(reportes) {
    const tbody = document.getElementById('reportesAuditoriaBody');
    
    if (!reportes || reportes.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="4" class="text-center text-muted py-3">
                    No hay reportes generados
                </td>
            </tr>
        `;
        return;
    }

    tbody.innerHTML = reportes.map(reporte => {
        const tamanioKB = (reporte.tamaño_bytes / 1024).toFixed(2);
        const fecha = new Date(reporte.fecha_creacion).toLocaleString('es-ES');
        
        return `
            <tr>
                <td>
                    <strong>${reporte.nombre}</strong>
                </td>
                <td>
                    <small>${tamanioKB} KB</small>
                </td>
                <td>
                    <small>${fecha}</small>
                </td>
                <td>
                    <button class="btn btn-sm btn-primary" onclick="descargarReporte('${reporte.nombre}')">
                        <i class="fas fa-download me-1"></i>Descargar
                    </button>
                </td>
            </tr>
        `;
    }).join('');
}

/**
 * Descarga un reporte específico
 */
function descargarReporte(nombreArchivo) {
    const url = `${API_BASE_AUDITORIA}/descargar/${nombreArchivo}`;
    
    fetch(url, {
        method: 'GET',
        headers: {
            'Authorization': `Bearer ${obtenerToken()}`
        }
    })
    .then(response => {
        if (!response.ok) throw new Error(`Error ${response.status}`);
        return response.blob();
    })
    .then(blob => {
        const urlBlob = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = urlBlob;
        a.download = nombreArchivo;
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(urlBlob);
        mostrarNotificacion('Archivo descargado correctamente', 'success');
    })
    .catch(error => {
        console.error('Error:', error);
        mostrarNotificacion('Error al descargar el archivo', 'error');
    });
}

/**
 * Utilidad: Mostrar spinner
 */
function mostrarSpinner(mensaje) {
    const modal = document.createElement('div');
    modal.id = 'spinnerModal';
    modal.className = 'modal fade show d-block';
    modal.setAttribute('tabindex', '-1');
    modal.style.backgroundColor = 'rgba(0,0,0,0.5)';
    
    modal.innerHTML = `
        <div class="modal-dialog modal-dialog-centered">
            <div class="modal-content">
                <div class="modal-body text-center py-5">
                    <div class="spinner-border text-primary mb-3" role="status">
                        <span class="visually-hidden">Cargando...</span>
                    </div>
                    <p>${mensaje}</p>
                </div>
            </div>
        </div>
    `;
    
    document.body.appendChild(modal);
}

/**
 * Utilidad: Ocultar spinner
 */
function ocultarSpinner() {
    const modal = document.getElementById('spinnerModal');
    if (modal) modal.remove();
}

/**
 * Utilidad: Mostrar notificación
 */
function mostrarNotificacion(mensaje, tipo = 'info') {
    const container = document.getElementById('toastContainer') || document.body;
    
    const toast = document.createElement('div');
    toast.className = `toast show`;
    toast.role = 'alert';
    
    const bgClass = {
        'success': 'bg-success',
        'error': 'bg-danger',
        'warning': 'bg-warning',
        'info': 'bg-info'
    }[tipo] || 'bg-info';
    
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body ${bgClass} text-white">
                ${mensaje}
            </div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    
    container.appendChild(toast);
    
    setTimeout(() => {
        toast.remove();
    }, 5000);
}

/**
 * Inicialización al cargar la página
 */
document.addEventListener('DOMContentLoaded', function() {
    // Esperar un poco para asegurar que todo está listo
    setTimeout(() => {
        // Cargar listado inicial de reportes
        const tbody = document.getElementById('reportesAuditoriaBody');
        if (tbody) {
            cargarListadoReportesAuditoria();
        }
    }, 500);
    
    // Permitir Enter en los campos de rango
    const filtroInicio = document.getElementById('filtroInicio');
    const filtroFin = document.getElementById('filtroFin');
    
    if (filtroInicio) {
        filtroInicio.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') generarReporteAuditoriaRango();
        });
    }
    
    if (filtroFin) {
        filtroFin.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') generarReporteAuditoriaRango();
        });
    }
});
