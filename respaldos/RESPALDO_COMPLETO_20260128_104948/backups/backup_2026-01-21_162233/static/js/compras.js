/**
 * Módulo Compras - Funciones del Frontend
 */

document.addEventListener('DOMContentLoaded', async () => {
    await cargarOrdenes();
    await cargarEstadisticas();
    await cargarProveedores();
    await cargarProductos();
    await cargarProveedoresTab();
    configurarFormOrden();
});

let paginaActualOrdenes = 1;
const porPaginaOrdenes = 10;
let ordenEnEdicion = null;

/**
 * Cargar lista de órdenes
 */
async function cargarOrdenes(pagina = 1) {
    try {
        const resultado = await Compras.getOrdenes(pagina, porPaginaOrdenes);
        
        if (resultado.error) {
            mostrarError(resultado.error);
            return;
        }
        
        const tbody = document.querySelector('#ordenesTable tbody');
        if (!tbody) return;
        
        tbody.innerHTML = '';
        
        resultado.data.forEach(orden => {
            const badge = {
                'Pendiente': 'bg-warning',
                'Recibida': 'bg-success',
                'Cancelada': 'bg-danger'
            }[orden.estado] || 'bg-secondary';
            
            const fila = `
                <tr>
                    <td>${orden.id}</td>
                    <td>${orden.numero || orden.id}</td>
                    <td>${orden.proveedor || '-'}</td>
                    <td>${orden.fecha}</td>
                    <td>$${parseFloat(orden.total || 0).toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}</td>
                    <td><span class="badge ${badge}">${orden.estado}</span></td>
                    <td>
                        <button type="button" class="btn btn-sm btn-info" onclick="verOrden(${orden.id})">Ver</button>
                        <button type="button" class="btn btn-sm btn-warning" onclick="editarOrden(${orden.id})">Editar</button>
                        ${orden.estado === 'Pendiente' ? `
                            <button type="button" class="btn btn-sm btn-success" onclick="cambiarEstadoOrden(${orden.id}, 'Recibida')">Recibir</button>
                        ` : ''}
                        <button type="button" class="btn btn-sm btn-dark" onclick="eliminarOrden(${orden.id})">Eliminar</button>
                    </td>
                </tr>
            `;
            tbody.innerHTML += fila;
        });
        
        paginaActualOrdenes = pagina;
    } catch (error) {
        console.error('Error:', error);
        mostrarError('Error al cargar órdenes');
    }
}

/**
 * Cargar estadísticas
 */
async function cargarEstadisticas() {
    try {
        const resultado = await Compras.getOrdenes(1, 1000);
        if (!resultado.error && resultado.data) {
            const total = resultado.data.length;
            const pendientes = resultado.data.filter(o => o.estado === 'Pendiente').length;
            const recibidas = resultado.data.filter(o => o.estado === 'Recibida').length;
            const totalGastado = resultado.data.reduce((sum, o) => sum + parseFloat(o.total || 0), 0);
            
            const totalEl = document.getElementById('totalOrdenes');
            const pendientesEl = document.getElementById('ordenesPendientes');
            const recibidasEl = document.getElementById('ordenesRecibidas');
            const gastadoEl = document.getElementById('totalGastado');
            
            if (totalEl) totalEl.textContent = total;
            if (pendientesEl) pendientesEl.textContent = pendientes;
            if (recibidasEl) recibidasEl.textContent = recibidas;
            if (gastadoEl) gastadoEl.textContent = '$' + totalGastado.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2});
        }
    } catch (error) {
        console.error('Error al cargar estadísticas:', error);
    }
}

/**
 * Cargar proveedores para dropdown
 */
async function cargarProveedores() {
    try {
        const proveedores = await Compras.getProveedores(1, 100);
        if (proveedores.data) {
            const select = document.getElementById('ordenProveedor');
            select.innerHTML = '<option value="">Seleccionar proveedor...</option>';
            proveedores.data.forEach(prov => {
                const option = document.createElement('option');
                option.value = prov.id;
                option.textContent = prov.nombre;
                select.appendChild(option);
            });
        }
    } catch (error) {
        console.error('Error al cargar proveedores:', error);
    }
}

/**
 * Cargar proveedores en tabla
 */
async function cargarProveedoresTab() {
    try {
        const resultado = await Compras.getProveedores(1, 100);
        if (!resultado.error && resultado.data) {
            const tbody = document.querySelector('#proveedoresTable tbody');
            if (!tbody) return;
            
            tbody.innerHTML = '';
            resultado.data.forEach(prov => {
                const estadoBadge = prov.activo ? '<span class="badge bg-success">Activo</span>' : '<span class="badge bg-danger">Inactivo</span>';
                const fila = `
                    <tr>
                        <td>${prov.id}</td>
                        <td>${prov.nombre}</td>
                        <td>${prov.contacto || '-'}</td>
                        <td>${prov.email || '-'}</td>
                        <td>${prov.telefono || '-'}</td>
                        <td>${prov.ciudad || '-'}</td>
                        <td>${estadoBadge}</td>
                        <td>
                            <button type="button" class="btn btn-sm btn-info" onclick="verProveedor(${prov.id})">Ver</button>
                        </td>
                    </tr>
                `;
                tbody.innerHTML += fila;
            });
        }
    } catch (error) {
        console.error('Error al cargar proveedores:', error);
    }
}

/**
 * Cargar productos para dropdowns
 */
async function cargarProductos() {
    try {
        const productos = await Inventario.getProductos(1, 100);
        if (productos.data) {
            const selects = document.querySelectorAll('.producto-select-orden');
            selects.forEach(select => {
                // Guardar el valor seleccionado actualmente
                const valorActual = select.value;
                
                select.innerHTML = '<option value="">Seleccionar producto...</option>';
                productos.data.forEach(prod => {
                    const option = document.createElement('option');
                    option.value = prod.id;
                    option.textContent = prod.nombre;
                    select.appendChild(option);
                });
                
                // Restaurar el valor seleccionado si existía
                if (valorActual) {
                    select.value = valorActual;
                }
            });
        }
    } catch (error) {
        console.error('Error al cargar productos:', error);
    }
}

/**
 * Configurar listeners del formulario
 */
function configurarFormOrden() {
    const form = document.getElementById('formOrden');
    if (form) {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            guardarOrden();
        });
    }
}

/**
 * Abrir modal para nueva orden
 */
function abrirModalNuevaOrden() {
    document.getElementById('ordenId').value = '';
    document.getElementById('formOrden').reset();
    document.getElementById('modalOrdenTitulo').textContent = 'Nueva Orden de Compra';
    ordenEnEdicion = null;
    
    // Resetear productos
    const container = document.getElementById('productosOrdenContainer');
    container.innerHTML = `
        <div class="row mb-2">
            <div class="col-md-5">
                <select class="form-select producto-select-orden" required>
                    <option value="">Seleccionar producto...</option>
                </select>
            </div>
            <div class="col-md-2">
                <input type="number" class="form-control cantidad-orden-input" placeholder="Cantidad" min="1" required>
            </div>
            <div class="col-md-3">
                <input type="number" class="form-control precio-orden-input" placeholder="Precio unitario" step="0.01" min="0" required>
            </div>
            <div class="col-md-2">
                <button type="button" class="btn btn-danger btn-sm w-100" onclick="eliminarProductoOrden(this)">
                    <i class="fas fa-trash"></i>
                </button>
            </div>
        </div>
    `;
    
    cargarProductos();
    document.getElementById('ordenFecha').valueAsDate = new Date();
}

/**
 * Guardar orden (crear o editar)
 */
async function guardarOrden() {
    try {
        const id = document.getElementById('ordenId').value;
        const proveedorId = document.getElementById('ordenProveedor').value;
        const numeroManual = document.getElementById('ordenNumeroManual').value;
        const fecha = document.getElementById('ordenFecha').value;
        const estado = document.getElementById('ordenEstado').value;
        
        // Obtener productos
        const productosRows = document.querySelectorAll('#productosOrdenContainer .row');
        const detalles = [];
        
        productosRows.forEach(row => {
            const productoSelect = row.querySelector('.producto-select-orden');
            const cantidadInput = row.querySelector('.cantidad-orden-input');
            const precioInput = row.querySelector('.precio-orden-input');
            
            if (productoSelect.value && cantidadInput.value && precioInput.value) {
                detalles.push({
                    producto_id: productoSelect.value,
                    cantidad: cantidadInput.value,
                    precio_unitario: precioInput.value
                });
            }
        });
        
        if (detalles.length === 0) {
            mostrarError('Debe agregar al menos un producto');
            return;
        }
        
        const datos = {
            proveedor_id: proveedorId,
            numero_manual: numeroManual,
            fecha_creacion: fecha,
            estado: estado,
            detalles: detalles
        };
        
        let resultado;
        if (id) {
            resultado = await Compras.actualizarOrden(id, datos);
            mostrarExito('Orden actualizada correctamente');
        } else {
            resultado = await Compras.crearOrden(datos);
            mostrarExito('Orden creada correctamente');
        }
        
        // Cerrar modal y recargar datos
        const modal = bootstrap.Modal.getInstance(document.getElementById('modalOrden'));
        modal.hide();
        
        await cargarOrdenes();
        await cargarEstadisticas();
        
    } catch (error) {
        console.error('Error guardando orden:', error);
        mostrarError('Error al guardar orden');
    }
}

/**
 * Editar orden
 */
async function editarOrden(id) {
    try {
        const orden = await Compras.getOrden(id);
        
        if (orden.error) {
            mostrarError(orden.error);
            return;
        }
        
        ordenEnEdicion = orden;
        
        document.getElementById('ordenId').value = orden.id;
        document.getElementById('ordenProveedor').value = orden.proveedor_id || '';
        document.getElementById('ordenFecha').value = orden.fecha_orden.substring(0, 10);
        document.getElementById('ordenEstado').value = orden.estado;
        
        document.getElementById('modalOrdenTitulo').textContent = 'Editar Orden de Compra';
        
        // Cargar detalles
        const container = document.getElementById('productosOrdenContainer');
        container.innerHTML = '';
        
        if (orden.detalles && orden.detalles.length > 0) {
            orden.detalles.forEach(detalle => {
                const row = document.createElement('div');
                row.className = 'row mb-2';
                row.innerHTML = `
                    <div class="col-md-5">
                        <select class="form-select producto-select-orden" required>
                            <option value="">Seleccionar producto...</option>
                        </select>
                    </div>
                    <div class="col-md-2">
                        <input type="number" class="form-control cantidad-orden-input" placeholder="Cantidad" min="1" value="${detalle.cantidad}" required>
                    </div>
                    <div class="col-md-3">
                        <input type="number" class="form-control precio-orden-input" placeholder="Precio unitario" step="0.01" min="0" value="${detalle.precio_unitario}" required>
                    </div>
                    <div class="col-md-2">
                        <button type="button" class="btn btn-danger btn-sm w-100" onclick="eliminarProductoOrden(this)">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                `;
                container.appendChild(row);
                
                const select = row.querySelector('.producto-select-orden');
                select.value = detalle.producto_id || '';
            });
        } else {
            container.innerHTML = `
                <div class="row mb-2">
                    <div class="col-md-5">
                        <select class="form-select producto-select-orden" required>
                            <option value="">Seleccionar producto...</option>
                        </select>
                    </div>
                    <div class="col-md-2">
                        <input type="number" class="form-control cantidad-orden-input" placeholder="Cantidad" min="1" required>
                    </div>
                    <div class="col-md-3">
                        <input type="number" class="form-control precio-orden-input" placeholder="Precio unitario" step="0.01" min="0" required>
                    </div>
                    <div class="col-md-2">
                        <button type="button" class="btn btn-danger btn-sm w-100" onclick="eliminarProductoOrden(this)">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </div>
            `;
        }
        
        await cargarProductos();
        
        const modal = new bootstrap.Modal(document.getElementById('modalOrden'));
        modal.show();
        
    } catch (error) {
        console.error('Error editando orden:', error);
        mostrarError('Error al cargar orden');
    }
}

/**
 * Eliminar orden
 */
async function eliminarOrden(id) {
    if (!confirm('¿Estás seguro de que deseas eliminar esta orden?')) return;
    
    try {
        const resultado = await Compras.eliminarOrden(id);
        mostrarExito('Orden eliminada correctamente');
        
        await cargarOrdenes();
        await cargarEstadisticas();
    } catch (error) {
        console.error('Error eliminando orden:', error);
        mostrarError('Error al eliminar orden');
    }
}

/**
 * Cambiar estado de orden
 */
async function cambiarEstadoOrden(id, nuevoEstado) {
    if (!confirm(`¿Cambiar estado a ${nuevoEstado}?`)) return;
    
    try {
        const orden = await Compras.getOrden(id);
        const datos = {
            ...orden,
            estado: nuevoEstado
        };
        
        await Compras.actualizarOrden(id, datos);
        mostrarExito(`Orden ${nuevoEstado.toLowerCase()}`);
        
        await cargarOrdenes();
        await cargarEstadisticas();
    } catch (error) {
        console.error('Error cambiando estado:', error);
        mostrarError('Error al cambiar estado');
    }
}

/**
 * Ver detalles de orden
 */
async function verOrden(id) {
    try {
        ordenActualId = id;  // Guardar ID para evidencias
        
        const orden = await Compras.getOrden(id);
        
        if (orden.error) {
            mostrarError(orden.error);
            return;
        }
        
        let html = `
            <div class="row mb-3">
                <div class="col-md-6">
                    <p><strong>Número OC:</strong> ${orden.numero || orden.id}</p>
                    <p><strong>Fecha:</strong> ${orden.fecha_orden}</p>
                </div>
                <div class="col-md-6">
                    <p><strong>Proveedor:</strong> ${orden.proveedor || '-'}</p>
                    <p><strong>Estado:</strong> <span class="badge bg-info">${orden.estado}</span></p>
                </div>
            </div>
            <div class="mb-3">
                <h6><i class="fas fa-list me-2"></i>Detalles de Productos:</h6>
                <table class="table table-sm table-bordered">
                    <thead class="table-light">
                        <tr>
                            <th>Producto</th>
                            <th>Cantidad</th>
                            <th>Precio Unitario</th>
                            <th>Total</th>
                        </tr>
                    </thead>
                    <tbody>
        `;
        
        if (orden.detalles && orden.detalles.length > 0) {
            let totalOrden = 0;
            orden.detalles.forEach(detalle => {
                const total = parseFloat(detalle.cantidad) * parseFloat(detalle.precio_unitario);
                totalOrden += total;
                html += `
                    <tr>
                        <td>${detalle.producto}</td>
                        <td>${detalle.cantidad}</td>
                        <td>$${parseFloat(detalle.precio_unitario).toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}</td>
                        <td>$${total.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}</td>
                    </tr>
                `;
            });
            html += `
                    <tr class="table-active">
                        <td colspan="3"><strong>Total Orden:</strong></td>
                        <td><strong>$${totalOrden.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}</strong></td>
                    </tr>
            `;
        } else {
            html += '<tr><td colspan="4" class="text-center text-muted">Sin detalles</td></tr>';
        }
        
        html += `
                    </tbody>
                </table>
            </div>
        `;
        
        document.getElementById('detallesOrdenContent').innerHTML = html;
        
        // Cargar evidencias de la orden
        cargarEvidenciasOrden(id);
        
        const modal = new bootstrap.Modal(document.getElementById('modalDetallesOrden'));
        modal.show();
        
    } catch (error) {
        console.error('Error viendo orden:', error);
        mostrarError('Error al cargar detalles');
    }
}

/**
 * Ver proveedor
 */
async function verProveedor(id) {
    try {
        const proveedor = await Compras.getProveedor(id);
        
        if (proveedor.error) {
            mostrarError(proveedor.error);
            return;
        }
        
        const estadoBadge = proveedor.activo ? '<span class="badge bg-success">Activo</span>' : '<span class="badge bg-danger">Inactivo</span>';
        const html = `
            <div class="row">
                <div class="col-md-6">
                    <p><strong>Nombre:</strong> ${proveedor.nombre}</p>
                    <p><strong>Contacto:</strong> ${proveedor.contacto || '-'}</p>
                    <p><strong>Email:</strong> ${proveedor.email || '-'}</p>
                </div>
                <div class="col-md-6">
                    <p><strong>Teléfono:</strong> ${proveedor.telefono || '-'}</p>
                    <p><strong>Ciudad:</strong> ${proveedor.ciudad || '-'}</p>
                    <p><strong>Estado:</strong> ${estadoBadge}</p>
                </div>
            </div>
        `;
        
        document.getElementById('detallesOrdenContent').innerHTML = html;
        const modal = new bootstrap.Modal(document.getElementById('modalDetallesOrden'));
        modal.show();
        
    } catch (error) {
        console.error('Error viendo proveedor:', error);
        mostrarError('Error al cargar proveedor');
    }
}

/**
 * Agregar producto a orden
 */
function agregarProductoOrden() {
    const container = document.getElementById('productosOrdenContainer');
    const row = document.createElement('div');
    row.className = 'row mb-2';
    row.innerHTML = `
        <div class="col-md-5">
            <select class="form-select producto-select-orden" required>
                <option value="">Seleccionar producto...</option>
            </select>
        </div>
        <div class="col-md-2">
            <input type="number" class="form-control cantidad-orden-input" placeholder="Cantidad" min="1" required>
        </div>
        <div class="col-md-3">
            <input type="number" class="form-control precio-orden-input" placeholder="Precio unitario" step="0.01" min="0" required>
        </div>
        <div class="col-md-2">
            <button type="button" class="btn btn-danger btn-sm w-100" onclick="eliminarProductoOrden(this)">
                <i class="fas fa-trash"></i>
            </button>
        </div>
    `;
    container.appendChild(row);
    
    cargarProductos();
}

/**
 * Eliminar producto de orden
 */
function eliminarProductoOrden(button) {
    button.closest('.row').remove();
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


// ============================================================
// FUNCIONES PARA EVIDENCIAS DE ÓRDENES Y FACTURAS
// ============================================================

let ordenActualId = null;
let facturaActualId = null;

/**
 * Previsualizar imagen antes de subir (Orden)
 */
function previsualizarEvidenciaOrden(input) {
    const preview = document.getElementById('previewEvidenciaOrden');
    const img = document.getElementById('imgPreviewOrden');
    
    if (input.files && input.files[0]) {
        const file = input.files[0];
        
        if (file.type.startsWith('image/')) {
            const reader = new FileReader();
            reader.onload = function(e) {
                img.src = e.target.result;
                preview.style.display = 'block';
            };
            reader.readAsDataURL(file);
        } else {
            // Es PDF u otro archivo
            preview.style.display = 'none';
        }
    }
}

/**
 * Previsualizar imagen antes de subir (Factura)
 */
function previsualizarEvidenciaFactura(input) {
    const preview = document.getElementById('previewEvidenciaFactura');
    const img = document.getElementById('imgPreviewFactura');
    
    if (input.files && input.files[0]) {
        const file = input.files[0];
        
        if (file.type.startsWith('image/')) {
            const reader = new FileReader();
            reader.onload = function(e) {
                img.src = e.target.result;
                preview.style.display = 'block';
            };
            reader.readAsDataURL(file);
        } else {
            preview.style.display = 'none';
        }
    }
}

/**
 * Subir evidencia de Orden
 */
async function subirEvidenciaOrden() {
    const input = document.getElementById('inputEvidenciaOrden');
    
    if (!input.files || !input.files[0]) {
        mostrarError('Por favor seleccione un archivo');
        return;
    }
    
    if (!ordenActualId) {
        mostrarError('No se ha seleccionado una orden');
        return;
    }
    
    const formData = new FormData();
    formData.append('archivo', input.files[0]);
    
    try {
        const response = await fetch(`/api/compras/ordenes/${ordenActualId}/evidencias`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            },
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            mostrarExito('Evidencia subida correctamente');
            input.value = '';
            document.getElementById('previewEvidenciaOrden').style.display = 'none';
            cargarEvidenciasOrden(ordenActualId);
        } else {
            mostrarError(data.error || 'Error al subir evidencia');
        }
    } catch (error) {
        console.error('Error:', error);
        mostrarError('Error al subir evidencia');
    }
}

/**
 * Subir evidencia de Factura
 */
async function subirEvidenciaFactura() {
    const input = document.getElementById('inputEvidenciaFactura');
    
    if (!input.files || !input.files[0]) {
        mostrarError('Por favor seleccione un archivo');
        return;
    }
    
    if (!facturaActualId) {
        mostrarError('No se ha seleccionado una factura');
        return;
    }
    
    const formData = new FormData();
    formData.append('archivo', input.files[0]);
    
    try {
        const response = await fetch(`/api/compras/facturas/${facturaActualId}/evidencias`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            },
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            mostrarExito('Evidencia subida correctamente');
            input.value = '';
            document.getElementById('previewEvidenciaFactura').style.display = 'none';
            cargarEvidenciasFactura(facturaActualId);
        } else {
            mostrarError(data.error || 'Error al subir evidencia');
        }
    } catch (error) {
        console.error('Error:', error);
        mostrarError('Error al subir evidencia');
    }
}

/**
 * Cargar evidencias de una Orden
 */
async function cargarEvidenciasOrden(ordenId) {
    try {
        const response = await fetch(`/api/compras/ordenes/${ordenId}/evidencias`, {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });
        
        const data = await response.json();
        const container = document.getElementById('listaEvidenciasOrden');
        
        if (data.evidencias && data.evidencias.length > 0) {
            container.innerHTML = data.evidencias.map(ev => `
                <div class="col-md-4 col-lg-3">
                    <div class="card h-100">
                        <div class="card-img-top bg-light d-flex align-items-center justify-content-center" 
                             style="height: 150px; cursor: pointer;" 
                             onclick="verImagenGrande('${ev.url}', '${ev.nombre}')">
                            ${ev.nombre.toLowerCase().endsWith('.pdf') 
                                ? '<i class="fas fa-file-pdf fa-4x text-danger"></i>'
                                : `<img src="${ev.url}&token=${localStorage.getItem('token')}" class="img-fluid" style="max-height: 150px; object-fit: contain;" alt="${ev.nombre}">`
                            }
                        </div>
                        <div class="card-body p-2">
                            <p class="card-text small text-truncate mb-1" title="${ev.nombre}">${ev.nombre}</p>
                            <div class="btn-group btn-group-sm w-100">
                                <button class="btn btn-outline-primary" onclick="verImagenGrande('${ev.url}', '${ev.nombre}')" title="Ver">
                                    <i class="fas fa-eye"></i>
                                </button>
                                <a class="btn btn-outline-success" href="${ev.url}&token=${localStorage.getItem('token')}" download title="Descargar">
                                    <i class="fas fa-download"></i>
                                </a>
                                <button class="btn btn-outline-danger" onclick="eliminarEvidenciaOrden(${ordenId}, ${ev.id})" title="Eliminar">
                                    <i class="fas fa-trash"></i>
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            `).join('');
        } else {
            container.innerHTML = `
                <div class="col-12 text-center text-muted py-4">
                    <i class="fas fa-images fa-3x mb-3 opacity-50"></i>
                    <p>No hay evidencias adjuntas</p>
                    <small>Suba imágenes de la orden de compra física</small>
                </div>
            `;
        }
    } catch (error) {
        console.error('Error cargando evidencias:', error);
    }
}

/**
 * Cargar evidencias de una Factura
 */
async function cargarEvidenciasFactura(facturaId) {
    try {
        const response = await fetch(`/api/compras/facturas/${facturaId}/evidencias`, {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });
        
        const data = await response.json();
        const container = document.getElementById('listaEvidenciasFactura');
        
        if (data.evidencias && data.evidencias.length > 0) {
            container.innerHTML = data.evidencias.map(ev => `
                <div class="col-md-4 col-lg-3">
                    <div class="card h-100">
                        <div class="card-img-top bg-light d-flex align-items-center justify-content-center" 
                             style="height: 150px; cursor: pointer;" 
                             onclick="verImagenGrande('${ev.url}', '${ev.nombre}')">
                            ${ev.nombre.toLowerCase().endsWith('.pdf') 
                                ? '<i class="fas fa-file-pdf fa-4x text-danger"></i>'
                                : `<img src="${ev.url}&token=${localStorage.getItem('token')}" class="img-fluid" style="max-height: 150px; object-fit: contain;" alt="${ev.nombre}">`
                            }
                        </div>
                        <div class="card-body p-2">
                            <p class="card-text small text-truncate mb-1" title="${ev.nombre}">${ev.nombre}</p>
                            <div class="btn-group btn-group-sm w-100">
                                <button class="btn btn-outline-primary" onclick="verImagenGrande('${ev.url}', '${ev.nombre}')" title="Ver">
                                    <i class="fas fa-eye"></i>
                                </button>
                                <a class="btn btn-outline-success" href="${ev.url}&token=${localStorage.getItem('token')}" download title="Descargar">
                                    <i class="fas fa-download"></i>
                                </a>
                                <button class="btn btn-outline-danger" onclick="eliminarEvidenciaFactura(${facturaId}, ${ev.id})" title="Eliminar">
                                    <i class="fas fa-trash"></i>
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            `).join('');
        } else {
            container.innerHTML = `
                <div class="col-12 text-center text-muted py-4">
                    <i class="fas fa-images fa-3x mb-3 opacity-50"></i>
                    <p>No hay evidencias adjuntas</p>
                    <small>Suba imágenes de la factura física</small>
                </div>
            `;
        }
    } catch (error) {
        console.error('Error cargando evidencias:', error);
    }
}

/**
 * Ver imagen en grande
 */
function verImagenGrande(url, nombre) {
    const urlCompleta = url + '&token=' + localStorage.getItem('token');
    
    if (nombre.toLowerCase().endsWith('.pdf')) {
        // Abrir PDF en nueva pestaña
        window.open(urlCompleta, '_blank');
    } else {
        // Mostrar imagen en modal
        document.getElementById('tituloImagenModal').textContent = nombre;
        document.getElementById('imagenGrandeModal').src = urlCompleta;
        document.getElementById('btnDescargarImagen').href = urlCompleta;
        
        const modal = new bootstrap.Modal(document.getElementById('modalVerImagen'));
        modal.show();
    }
}

/**
 * Eliminar evidencia de Orden
 */
async function eliminarEvidenciaOrden(ordenId, evidenciaId) {
    if (!confirm('¿Está seguro de eliminar esta evidencia?')) return;
    
    try {
        const response = await fetch(`/api/compras/ordenes/${ordenId}/evidencias/${evidenciaId}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            mostrarExito('Evidencia eliminada');
            cargarEvidenciasOrden(ordenId);
        } else {
            mostrarError(data.error || 'Error al eliminar');
        }
    } catch (error) {
        console.error('Error:', error);
        mostrarError('Error al eliminar evidencia');
    }
}

/**
 * Eliminar evidencia de Factura
 */
async function eliminarEvidenciaFactura(facturaId, evidenciaId) {
    if (!confirm('¿Está seguro de eliminar esta evidencia?')) return;
    
    try {
        const response = await fetch(`/api/compras/facturas/${facturaId}/evidencias/${evidenciaId}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });
        
        const data = await response.json();
        
        if (response.ok) {
            mostrarExito('Evidencia eliminada');
            cargarEvidenciasFactura(facturaId);
        } else {
            mostrarError(data.error || 'Error al eliminar');
        }
    } catch (error) {
        console.error('Error:', error);
        mostrarError('Error al eliminar evidencia');
    }
}

/**
 * Ver detalles de factura con evidencias
 */
async function verFactura(id) {
    try {
        facturaActualId = id;
        
        const response = await fetch(`/api/compras/facturas/${id}`, {
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            }
        });
        
        const factura = await response.json();
        
        if (factura.error) {
            mostrarError(factura.error);
            return;
        }
        
        let html = `
            <div class="row mb-3">
                <div class="col-md-6">
                    <p><strong>Número:</strong> ${factura.numero_factura || '-'}</p>
                    <p><strong>Serie:</strong> ${factura.numero_serie || '-'}</p>
                    <p><strong>Proveedor:</strong> ${factura.proveedor || '-'}</p>
                </div>
                <div class="col-md-6">
                    <p><strong>Fecha:</strong> ${factura.fecha_factura || '-'}</p>
                    <p><strong>Estado:</strong> <span class="badge bg-info">${factura.estado}</span></p>
                    <p><strong>Total:</strong> <span class="text-success fw-bold">$${parseFloat(factura.total || 0).toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}</span></p>
                </div>
            </div>
            ${factura.observaciones ? `<div class="alert alert-light"><strong>Observaciones:</strong> ${factura.observaciones}</div>` : ''}
        `;
        
        document.getElementById('detallesFacturaContent').innerHTML = html;
        
        // Cargar evidencias
        cargarEvidenciasFactura(id);
        
        const modal = new bootstrap.Modal(document.getElementById('modalDetallesFactura'));
        modal.show();
        
    } catch (error) {
        console.error('Error viendo factura:', error);
        mostrarError('Error al cargar detalles de factura');
    }
}