/**
 * Gestión de Permisos - JavaScript Mejorado
 * Almacén PINFRA v2.0 - Con Validaciones Inteligentes
 */

let usuarioActual = null;
let permisosActuales = {};
let cambiosPendientes = {};

// Elementos del DOM
const selectUsuarios = document.getElementById('selectUsuarios');
const contenedorMatriz = document.getElementById('contenedorMatriz');
const contenedorValidaciones = document.getElementById('contenedorValidaciones');
const btnGuardar = document.getElementById('btnGuardar');
const btnLimpiar = document.getElementById('btnLimpiar');

// Cargar usuarios al inicializar
document.addEventListener('DOMContentLoaded', cargarUsuarios);

// Event listeners
if (selectUsuarios) selectUsuarios.addEventListener('change', cargarPermisosUsuario);
if (btnGuardar) btnGuardar.addEventListener('click', guardarPermisos);
if (btnLimpiar) btnLimpiar.addEventListener('click', limpiarSeleccion);

async function cargarUsuarios() {
    try {
        const response = await fetch('/api/usuarios/usuarios', {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error('Error al cargar usuarios');
        
        const respuesta = await response.json();
        const usuarios = respuesta.data || respuesta;
        
        selectUsuarios.innerHTML = '<option value="">-- Selecciona un usuario --</option>';
        usuarios.forEach(usuario => {
            const option = document.createElement('option');
            option.value = usuario.id;
            option.textContent = `${usuario.nombre} (${usuario.rol})`;
            selectUsuarios.appendChild(option);
        });
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta('Error al cargar usuarios', 'danger');
    }
}

async function cargarPermisosUsuario() {
    const usuarioId = selectUsuarios.value;
    
    if (!usuarioId) {
        contenedorMatriz.innerHTML = '';
        contenedorValidaciones.innerHTML = '';
        usuarioActual = null;
        return;
    }
    
    try {
        const response = await fetch(`/api/permisos/usuario/${usuarioId}`, {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error('Error al cargar permisos');
        
        const data = await response.json();
        usuarioActual = data.usuario;
        permisosActuales = JSON.parse(JSON.stringify(data.permisos));
        cambiosPendientes = {};
        
        mostrarMatrizPermisos(data.permisos);
        mostrarAnalisisUsuario(data.usuario, data.permisos);
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta('Error al cargar permisos', 'danger');
    }
}

function mostrarMatrizPermisos(permisos) {
    // Descripciones de acciones para mostrar títulos legibles
    const accionDescripciones = {
        'crear': '➕ Crear',
        'leer': '👁️ Ver',
        'actualizar': '✏️ Editar',
        'eliminar': '🗑️ Eliminar',
        'validar': '✅ Validar',
        'aprobar': '👍 Aprobar',
        'cambiar_rol': '🔄 Cambiar Rol',
        'registrar_entrega': '📦 Registrar Entrega',
        'confirmar_recepcion': '✔️ Confirmar Recepción'
    };

    // Obtener todas las acciones únicas de todos los módulos
    const todasLasAcciones = new Set();
    Object.values(permisos).forEach(acciones => {
        Object.keys(acciones).forEach(accion => todasLasAcciones.add(accion));
    });
    const accionesArray = Array.from(todasLasAcciones);

    let html = `
        <div class="card shadow-sm border-0 mb-3">
            <div class="card-header" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white;">
                <h5 class="mb-1">
                    <i class="fas fa-lock"></i> 
                    Matriz de Permisos
                </h5>
                <small class="opacity-75">
                    Usuario: <strong>${usuarioActual.nombre}</strong> | 
                    Rol: <strong>${usuarioActual.rol}</strong>
                </small>
            </div>
            <div class="card-body">
                <div class="table-responsive">
                    <table class="table table-sm table-hover">
                        <thead class="table-light">
                            <tr>
                                <th style="width: 20%;">Módulo</th>
                                ${accionesArray
                                    .map(accion => `<th class="text-center" style="font-size: 0.75rem; white-space: nowrap;">${accionDescripciones[accion] || accion}</th>`)
                                    .join('')}
                            </tr>
                        </thead>
                        <tbody>
    `;
    
    const moduloDescripciones = {
        'inventario': '📦 Control de inventario',
        'requisiciones': '📋 Gestión de requisiciones',
        'compras': '🛒 Órdenes de compra',
        'usuarios': '👥 Administración de usuarios',
        'reportes': '📊 Generación de reportes',
        'configuracion': '⚙️ Configuración del sistema'
    };
    
    Object.entries(permisos).forEach(([modulo, acciones]) => {
        html += `
            <tr class="modulo-row" data-modulo="${modulo}">
                <td>
                    <strong>${moduloDescripciones[modulo] || modulo}</strong>
                </td>
        `;
        
        // Iterar sobre todas las acciones para mantener columnas consistentes
        accionesArray.forEach(accion => {
            const permitido = acciones[accion];
            if (permitido !== undefined) {
                html += `
                    <td class="text-center">
                        <div class="form-check form-check-inline">
                            <input 
                                type="checkbox" 
                                class="form-check-input permiso-checkbox" 
                                id="check_${modulo}_${accion}"
                                data-modulo="${modulo}"
                                data-accion="${accion}"
                                ${permitido ? 'checked' : ''}
                                onchange="registrarCambio('${modulo}', '${accion}', this.checked)"
                            >
                        </div>
                    </td>
                `;
            } else {
                // Celda vacía si esta acción no aplica a este módulo
                html += '<td class="text-center text-muted">-</td>';
            }
        });
        
        html += '</tr>';
    });
    
    html += `
                        </tbody>
                    </table>
                </div>
                <div class="mt-3 p-3 bg-light rounded">
                    <h6><i class="fas fa-info-circle text-info"></i> Guía de Acciones:</h6>
                    <div class="row small">
                        <div class="col-md-6">
                            <ul class="mb-0">
                                <li><strong>Ver:</strong> Puede consultar información</li>
                                <li><strong>Crear:</strong> Puede crear nuevos registros</li>
                                <li><strong>Editar:</strong> Puede modificar registros existentes</li>
                                <li><strong>Eliminar:</strong> Puede borrar registros</li>
                            </ul>
                        </div>
                        <div class="col-md-6">
                            <ul class="mb-0">
                                <li><strong>Validar:</strong> Puede revisar y validar solicitudes</li>
                                <li><strong>Aprobar:</strong> Puede aprobar o rechazar solicitudes</li>
                                <li><strong>Registrar Entrega:</strong> Puede marcar productos como entregados</li>
                                <li><strong>Confirmar Recepción:</strong> Puede confirmar que recibió productos</li>
                            </ul>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    contenedorMatriz.innerHTML = html;
}

function registrarCambio(modulo, accion, permitido) {
    if (!cambiosPendientes[modulo]) {
        cambiosPendientes[modulo] = {};
    }
    
    cambiosPendientes[modulo][accion] = permitido;
    
    // Validar cambios inmediatamente
    validarCambios();
}

async function validarCambios() {
    if (Object.keys(cambiosPendientes).length === 0) {
        contenedorValidaciones.innerHTML = '';
        return;
    }
    
    try {
        // Compilar permisos nuevos
        const permisosNuevos = JSON.parse(JSON.stringify(permisosActuales));
        Object.entries(cambiosPendientes).forEach(([modulo, acciones]) => {
            if (!permisosNuevos[modulo]) permisosNuevos[modulo] = {};
            Object.assign(permisosNuevos[modulo], acciones);
        });
        
        const response = await fetch(`/api/permisos/usuario/${usuarioActual.id}/validar`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            },
            body: JSON.stringify({ permisos: permisosNuevos })
        });
        
        const data = await response.json();
        mostrarValidaciones(data);
    } catch (error) {
        console.error('Error en validación:', error);
    }
}

function mostrarValidaciones(validacion) {
    let html = '';
    
    // ERRORES
    if (validacion.errores && validacion.errores.length > 0) {
        html += '<div class="alert alert-danger alert-dismissible fade show" role="alert">';
        html += '<h6 class="alert-heading"><i class="fas fa-exclamation-circle"></i> Errores Críticos</h6>';
        validacion.errores.forEach(error => {
            html += `<div class="mb-2">${error}</div>`;
        });
        html += '<button type="button" class="btn-close" data-bs-dismiss="alert"></button>';
        html += '</div>';
        btnGuardar.disabled = true;
    } else {
        btnGuardar.disabled = false;
    }
    
    // ADVERTENCIAS
    if (validacion.advertencias && validacion.advertencias.length > 0) {
        html += '<div class="alert alert-warning alert-dismissible fade show" role="alert">';
        html += '<h6 class="alert-heading"><i class="fas fa-exclamation-triangle"></i> Advertencias Importantes</h6>';
        validacion.advertencias.forEach(adv => {
            html += `<div class="mb-2">${adv}</div>`;
        });
        html += '<hr>';
        html += `
            <div class="form-check">
                <input type="checkbox" class="form-check-input" id="chkForzar">
                <label class="form-check-label" for="chkForzar">
                    <strong>Entiendo los riesgos</strong> y quiero forzar estos cambios
                </label>
            </div>
        `;
        html += '<button type="button" class="btn-close" data-bs-dismiss="alert" style="position: absolute; right: 1rem; top: 1rem;"></button>';
        html += '</div>';
    }
    
    // CAMBIOS RESUMIDOS
    if (validacion.cambios && Object.keys(validacion.cambios).length > 0) {
        html += '<div class="alert alert-info">';
        html += '<h6><i class="fas fa-sync-alt"></i> Cambios a Realizar</h6>';
        html += '<ul class="mb-0">';
        Object.entries(validacion.cambios).forEach(([clave, cambio]) => {
            const estado = cambio.despues ? 
                '<span class="badge bg-success">✓ Activar</span>' : 
                '<span class="badge bg-danger">✗ Desactivar</span>';
            html += `<li><code>${clave}</code>: ${estado}</li>`;
        });
        html += '</ul>';
        html += '</div>';
    }
    
    contenedorValidaciones.innerHTML = html;
}

async function guardarPermisos() {
    if (Object.keys(cambiosPendientes).length === 0) {
        mostrarAlerta('No hay cambios para guardar', 'info');
        return;
    }
    
    const chkForzar = document.getElementById('chkForzar');
    const forzar = chkForzar && chkForzar.checked;
    
    const permisosNuevos = JSON.parse(JSON.stringify(permisosActuales));
    Object.entries(cambiosPendientes).forEach(([modulo, acciones]) => {
        if (!permisosNuevos[modulo]) permisosNuevos[modulo] = {};
        Object.assign(permisosNuevos[modulo], acciones);
    });
    
    try {
        btnGuardar.disabled = true;
        btnGuardar.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Guardando...';
        
        const response = await fetch(`/api/permisos/usuario/${usuarioActual.id}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            },
            body: JSON.stringify({ 
                permisos: permisosNuevos,
                forzar: forzar 
            })
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            if (data.advertencias && data.advertencias.length > 0) {
                mostrarValidaciones(data);
                mostrarAlerta('⚠️ Cambios bloqueados por advertencias. Acepta los riesgos para continuar.', 'warning');
            } else {
                mostrarAlerta(data.error || 'Error al guardar permisos', 'danger');
            }
            btnGuardar.disabled = false;
            btnGuardar.innerHTML = '<i class="fas fa-save"></i> Guardar';
            return;
        }
        
        mostrarAlerta(`✓ ${data.mensaje}`, 'success');
        cambiosPendientes = {};
        await cargarPermisosUsuario();
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta('Error al guardar permisos', 'danger');
        btnGuardar.disabled = false;
        btnGuardar.innerHTML = '<i class="fas fa-save"></i> Guardar';
    }
}

function limpiarSeleccion() {
    selectUsuarios.value = '';
    contenedorMatriz.innerHTML = '';
    contenedorValidaciones.innerHTML = '';
    usuarioActual = null;
    cambiosPendientes = {};
}

function mostrarAnalisisUsuario(usuario, permisos) {
    let totalPermisos = 0;
    let permisosActivos = 0;
    
    Object.values(permisos).forEach(acciones => {
        Object.values(acciones).forEach(permitido => {
            totalPermisos++;
            if (permitido) permisosActivos++;
        });
    });
    
    const porcentaje = Math.round((permisosActivos / totalPermisos) * 100);
    
    let analisis = `
        <div class="card border-0 shadow-sm mb-3">
            <div class="card-body">
                <h6 class="card-title"><i class="fas fa-chart-pie"></i> Análisis del Usuario</h6>
                <div class="row text-center">
                    <div class="col-md-4">
                        <div class="p-2">
                            <div style="font-size: 1.5rem; color: #667eea; font-weight: bold;">${permisosActivos}/${totalPermisos}</div>
                            <small class="text-muted">Permisos Activos (${porcentaje}%)</small>
                        </div>
                    </div>
                    <div class="col-md-4">
                        <div class="p-2">
                            <div style="font-size: 1.1rem; font-weight: bold;">${usuario.rol}</div>
                            <small class="text-muted">Rol Asignado</small>
                        </div>
                    </div>
                    <div class="col-md-4">
                        <div class="p-2">
                            <div style="font-size: 0.9rem; word-break: break-all;">${usuario.email}</div>
                            <small class="text-muted">Email</small>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    const div = document.createElement('div');
    div.innerHTML = analisis;
    contenedorMatriz.insertBefore(div, contenedorMatriz.firstChild);
}

function mostrarAlerta(mensaje, tipo = 'info') {
    const alerta = document.createElement('div');
    alerta.className = `alert alert-${tipo} alert-dismissible fade show position-fixed`;
    alerta.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 350px; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);';
    alerta.innerHTML = `
        ${mensaje}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    document.body.appendChild(alerta);
    
    setTimeout(() => alerta.remove(), 5000);
}
