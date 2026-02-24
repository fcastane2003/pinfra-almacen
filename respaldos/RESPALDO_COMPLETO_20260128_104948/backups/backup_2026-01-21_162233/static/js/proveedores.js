/**
 * Script de Proveedores
 */

// Cargar proveedores cuando se carga la página
document.addEventListener('DOMContentLoaded', function() {
    cargarProveedores();
    actualizarEstadisticas();
});

/**
 * Cargar lista de proveedores
 */
async function cargarProveedores(page = 1, search = '') {
    try {
        const url = `/api/proveedores?page=${page}&per_page=10&search=${search}`;
        const response = await fetch(url, {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });

        if (!response.ok) throw new Error('Error cargando proveedores');

        const datos = await response.json();
        mostrarProveedores(datos.data);
        mostrarPaginacion(datos.current_page, datos.pages);
        actualizarEstadisticas();

    } catch (error) {
        console.error('Error:', error);
        mostrarError('Error al cargar proveedores');
    }
}

/**
 * Actualizar estadísticas de proveedores
 */
async function actualizarEstadisticas() {
    try {
        const response = await fetch(`/api/proveedores?page=1&per_page=1000`, {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });
        
        if (response.ok) {
            const datos = await response.json();
            const proveedores = datos.data || [];
            
            document.getElementById('totalProveedores').textContent = proveedores.length;
            
            const activos = proveedores.filter(p => p.estado === 'Activo' || p.activo === true).length;
            const inactivos = proveedores.length - activos;
            
            document.getElementById('proveedoresActivos').textContent = activos;
            document.getElementById('proveedoresInactivos').textContent = inactivos;
        }
    } catch (error) {
        console.error('Error actualizando estadísticas:', error);
    }
}

/**
 * Mostrar tabla de proveedores
 */
function mostrarProveedores(proveedores) {
    const tbody = document.querySelector('#tablaProveedores tbody');
    
    if (!proveedores || proveedores.length === 0) {
        tbody.innerHTML = '<tr><td colspan="8" class="text-center text-muted">No hay proveedores</td></tr>';
        return;
    }

    tbody.innerHTML = proveedores.map(p => `
        <tr>
            <td><strong>${p.codigo}</strong></td>
            <td>${p.nombre}</td>
            <td>${p.contacto || '-'}</td>
            <td>${p.email || '-'}</td>
            <td>${p.telefono || '-'}</td>
            <td>${p.dias_entrega || 5}</td>
            <td>${p.activo ? '✅ Activo' : '⛔ Inactivo'}</td>
            <td style="text-align: center; white-space: nowrap;">
                <button class="btn btn-sm btn-link" type="button" title="Editar" style="padding: 0; margin: 0 5px; font-size: 1.2em;" onclick="editarProveedor(${p.id})">
                    🖊
                </button>
                <button class="btn btn-sm btn-link" type="button" title="Eliminar" style="padding: 0; margin: 0 5px; font-size: 1.2em; color: #dc3545;" onclick="eliminarProveedor(${p.id}, '${p.nombre}')">
                    🗑
                </button>
            </td>
        </tr>
    `).join('');
}

/**
 * Mostrar controles de paginación
 */
function mostrarPaginacion(pagina_actual, total_paginas) {
    const container = document.getElementById('paginacionProveedores');
    
    if (total_paginas <= 1) {
        container.innerHTML = '';
        return;
    }

    let html = '<ul class="pagination justify-content-center">';

    // Botón anterior
    if (pagina_actual > 1) {
        html += `<li class="page-item"><a class="page-link" href="#" onclick="cargarProveedores(${pagina_actual - 1})">Anterior</a></li>`;
    }

    // Números de página
    for (let i = 1; i <= total_paginas; i++) {
        if (i === pagina_actual) {
            html += `<li class="page-item active"><span class="page-link">${i}</span></li>`;
        } else {
            html += `<li class="page-item"><a class="page-link" href="#" onclick="cargarProveedores(${i})">${i}</a></li>`;
        }
    }

    // Botón siguiente
    if (pagina_actual < total_paginas) {
        html += `<li class="page-item"><a class="page-link" href="#" onclick="cargarProveedores(${pagina_actual + 1})">Siguiente</a></li>`;
    }

    html += '</ul>';
    container.innerHTML = html;
}

/**
 * Buscar proveedores
 */
function buscarProveedores() {
    const search = document.getElementById('searchProveedores').value;
    cargarProveedores(1, search);
}

/**
 * Abrir modal para nuevo proveedor
 */
async function abrirModalNuevoProveedor() {
    document.getElementById('proveedorId').value = '';
    document.getElementById('formProveedor').reset();
    document.getElementById('modalProveedorTitulo').textContent = 'Nuevo Proveedor';
    document.getElementById('proveedorCodigo').disabled = true; // Deshabilitado porque es auto-generado
    
    // Obtener el siguiente código automáticamente
    try {
        const response = await fetch('/api/proveedores/siguiente-codigo', {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            document.getElementById('proveedorCodigo').value = data.codigo;
        } else {
            // Si falla, permitir ingreso manual
            document.getElementById('proveedorCodigo').disabled = false;
            console.warn('No se pudo obtener código automático');
        }
    } catch (error) {
        console.error('Error obteniendo código:', error);
        document.getElementById('proveedorCodigo').disabled = false;
    }
    
    const modal = new bootstrap.Modal(document.getElementById('modalProveedor'));
    modal.show();
}

/**
 * Editar proveedor
 */
async function editarProveedor(id) {
    try {
        const response = await fetch(`/api/proveedores/${id}`, {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });

        if (!response.ok) throw new Error('Error cargando proveedor');

        const proveedor = await response.json();

        document.getElementById('proveedorId').value = id;
        document.getElementById('proveedorCodigo').value = proveedor.codigo;
        document.getElementById('proveedorNombre').value = proveedor.nombre;
        document.getElementById('proveedorContacto').value = proveedor.contacto || '';
        document.getElementById('proveedorEmail').value = proveedor.email || '';
        document.getElementById('proveedorTelefono').value = proveedor.telefono || '';
        document.getElementById('proveedorCuenta').value = proveedor.cuenta_bancaria || '';
        document.getElementById('proveedorTerminos').value = proveedor.terminos_pago || '';
        document.getElementById('proveedorDiasEntrega').value = proveedor.dias_entrega || 5;
        document.getElementById('proveedorActivo').checked = proveedor.activo;
        
        document.getElementById('modalProveedorTitulo').textContent = 'Editar Proveedor';
        document.getElementById('proveedorCodigo').disabled = true;

        const modal = new bootstrap.Modal(document.getElementById('modalProveedor'));
        modal.show();

    } catch (error) {
        console.error('Error:', error);
        mostrarError('Error al cargar proveedor');
    }
}

/**
 * Guardar proveedor (crear o actualizar)
 */
async function guardarProveedor() {
    try {
        const id = document.getElementById('proveedorId').value;
        const codigo = document.getElementById('proveedorCodigo').value;
        const nombre = document.getElementById('proveedorNombre').value;

        if (!codigo || !nombre) {
            mostrarError('Código y nombre son obligatorios');
            return;
        }

        const datos = {
            codigo: codigo,
            nombre: nombre,
            contacto: document.getElementById('proveedorContacto').value,
            email: document.getElementById('proveedorEmail').value,
            telefono: document.getElementById('proveedorTelefono').value,
            cuenta_bancaria: document.getElementById('proveedorCuenta').value,
            terminos_pago: document.getElementById('proveedorTerminos').value,
            dias_entrega: parseInt(document.getElementById('proveedorDiasEntrega').value),
            activo: document.getElementById('proveedorActivo').checked
        };

        let response;
        if (id) {
            // Actualizar
            response = await fetch(`/api/proveedores/${id}`, {
                method: 'PUT',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${localStorage.getItem('token')}`
                },
                body: JSON.stringify(datos)
            });
            if (response.ok) {
                mostrarExito('Proveedor actualizado correctamente');
            }
        } else {
            // Crear
            response = await fetch(`/api/proveedores`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${localStorage.getItem('token')}`
                },
                body: JSON.stringify(datos)
            });
            if (response.ok) {
                mostrarExito('Proveedor creado correctamente');
            }
        }

        if (!response.ok) {
            const error = await response.json();
            mostrarError(error.error || 'Error al guardar proveedor');
            return;
        }

        const modal = bootstrap.Modal.getInstance(document.getElementById('modalProveedor'));
        modal.hide();

        cargarProveedores();

    } catch (error) {
        console.error('Error:', error);
        mostrarError('Error al guardar proveedor');
    }
}

/**
 * Eliminar proveedor
 */
async function eliminarProveedor(id, nombre) {
    if (!confirm(`¿Eliminar proveedor "${nombre}"?`)) return;

    try {
        const response = await fetch(`/api/proveedores/${id}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });

        if (!response.ok) {
            const error = await response.json();
            mostrarError(error.error || 'Error al eliminar proveedor');
            return;
        }

        mostrarExito('Proveedor eliminado correctamente');
        cargarProveedores();

    } catch (error) {
        console.error('Error:', error);
        mostrarError('Error al eliminar proveedor');
    }
}

/**
 * Exportar proveedores a CSV
 */
function exportarProveedores() {
    try {
        const tabla = document.getElementById('tablaProveedores');
        const filas = tabla.querySelectorAll('tbody tr');
        
        let csv = 'Codigo,Nombre,Contacto,Email,Telefono,Dias_Entrega,Estado\n';
        
        filas.forEach(fila => {
            const celdas = fila.querySelectorAll('td');
            if (celdas.length > 1) {
                csv += `${celdas[0].textContent},"${celdas[1].textContent}","${celdas[2].textContent}","${celdas[3].textContent}","${celdas[4].textContent}",${celdas[5].textContent},"${celdas[6].textContent}"\n`;
            }
        });

        const blob = new Blob([csv], { type: 'text/csv' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `proveedores_${new Date().getTime()}.csv`;
        a.click();
        
        mostrarExito('Proveedores exportados correctamente');
    } catch (error) {
        console.error('Error:', error);
        mostrarError('Error al exportar proveedores');
    }
}

/**
 * Mostrar mensaje de éxito
 */
function mostrarExito(mensaje) {
    const toastContainer = document.getElementById('toastContainer');
    const toastEl = document.createElement('div');
    toastEl.className = 'toast show';
    toastEl.setAttribute('role', 'alert');
    toastEl.innerHTML = `
        <div class="toast-header bg-success text-white">
            <i class="fas fa-check-circle me-2"></i>
            <strong class="me-auto">Éxito</strong>
            <button type="button" class="btn-close btn-close-white" data-bs-dismiss="toast"></button>
        </div>
        <div class="toast-body">
            ${mensaje}
        </div>
    `;
    toastContainer.appendChild(toastEl);
    setTimeout(() => toastEl.remove(), 3000);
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
    setTimeout(() => toastEl.remove(), 3000);
}
