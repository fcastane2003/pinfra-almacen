/**
 * Módulo de Compras v2.0
 * Flujo: Orden de Compra → Factura → Inventario
 * Diseño mejorado y UX premium
 */

let paginaActualOrdenes = 1;
let paginaActualFacturas = 1;
let ordenActual = null;
let porPaginaOrdenes = 10;
let porPaginaFacturas = 10;
let ordenActualId = null;
let facturaActualId = null;

// ============================================================================
// INICIALIZACIÓN
// ============================================================================

document.addEventListener('DOMContentLoaded', function() {
    console.log('✓ Compras v2.0 iniciado');
    
    // Establecer fecha actual en inputs
    document.getElementById('fechaOrden').valueAsDate = new Date();
    document.getElementById('fechaFactura').valueAsDate = new Date();
    document.getElementById('fechaRecepcion').valueAsDate = new Date();
    
    // Cargar datos iniciales
    cargarEstadisticas();
    cargarOrdenes();
    cargarProveedores();
    cargarProveedoresDropdown();
    
    // Listener para cargar facturas cuando se hace clic en la pestaña
    const facturasTab = document.getElementById('facturas-tab');
    if (facturasTab) {
        facturasTab.addEventListener('click', function() {
            cargarFacturas();
        });
    }
    
    // Event listeners
    document.getElementById('formNuevaOrden').addEventListener('submit', guardarNuevaOrden);
    document.getElementById('formNuevaFactura').addEventListener('submit', guardarNuevaFactura);
    document.getElementById('formDetalleOrden').addEventListener('submit', guardarDetalle);
});

// ============================================================================
// ESTADÍSTICAS
// ============================================================================

async function cargarEstadisticas() {
    try {
        const response = await fetch('/api/compras/reportes/resumen', {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error('Error al cargar estadísticas');
        
        const data = await response.json();
        
        document.getElementById('totalOrdenes').textContent = data.total_ordenes;
        document.getElementById('ordenesPendientes').textContent = data.ordenes_por_completar;
        document.getElementById('totalFacturas').textContent = data.total_facturas;
        document.getElementById('gastoTotal').textContent = `$${parseFloat(data.total_gasto).toLocaleString('es-MX', {minimumFractionDigits: 2})}`;
        
    } catch (error) {
        console.error('Error:', error);
    }
}

// ============================================================================
// ÓRDENES DE COMPRA
// ============================================================================

async function cargarOrdenes(pagina = 1) {
    try {
        const response = await fetch(`/api/compras/ordenes?page=${pagina}&per_page=${porPaginaOrdenes}`, {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error('Error al cargar órdenes');
        
        const resultado = await response.json();
        paginaActualOrdenes = pagina;
        
        const tbody = document.getElementById('ordenesTableBody');
        tbody.innerHTML = '';
        
        if (resultado.data.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="6" class="text-center text-muted py-4">
                        <i class="fas fa-inbox"></i> No hay órdenes registradas
                    </td>
                </tr>
            `;
        } else {
            resultado.data.forEach(orden => {
                const estadoBadge = `<span class="estado-badge estado-${orden.estado.toLowerCase().replace(' ', '-')}">${orden.estado}</span>`;
                
                tbody.innerHTML += `
                    <tr>
                        <td><strong>${orden.numero}</strong></td>
                        <td>${orden.proveedor}</td>
                        <td>${orden.fecha}</td>
                        <td>$${parseFloat(orden.total).toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}</td>
                        <td>${estadoBadge}</td>
                        <td>
                            <button class="btn btn-sm btn-primary table-action-btn" onclick="abrirDetallesOrden(${orden.id})">
                                <i class="fas fa-list"></i> Detalles
                            </button>
                            <button class="btn btn-sm btn-info table-action-btn" onclick="verDetalleOrden(${orden.id})">
                                <i class="fas fa-eye"></i> Ver
                            </button>
                            <button class="btn btn-sm btn-warning table-action-btn" onclick="abrirEditarOrden(${orden.id})">
                                <i class="fas fa-edit"></i> Editar
                            </button>
                            ${orden.estado === 'Pendiente Facturación' ? `
                                <button class="btn btn-sm btn-success table-action-btn" onclick="prepararFacturaDesdeOrden(${orden.id})">
                                    <i class="fas fa-file-invoice"></i> Factura
                                </button>
                            ` : ''}
                        </td>
                    </tr>
                `;
            });
        }
        
        actualizarPaginacion('paginacionOrdenes', resultado.pages, paginaActualOrdenes, cargarOrdenes);
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta('Error al cargar órdenes', 'danger');
    }
}

async function verDetalleOrden(id) {
    try {
        const response = await fetch(`/api/compras/ordenes/${id}`, {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error('Error al cargar detalle');
        
        const orden = await response.json();
        ordenActual = orden;
        
        // Llenar modal
        let detallesHTML = '';
        orden.detalles.forEach(detalle => {
            detallesHTML += `
                <div class="detalle-item">
                    <div class="row">
                        <div class="col-md-6">
                            <strong>${detalle.producto}</strong><br>
                            <small class="text-muted">Código: ${detalle.producto_id}</small>
                        </div>
                        <div class="col-md-3 text-end">
                            <strong>Cantidad:</strong> ${detalle.cantidad}<br>
                            <strong>Precio:</strong> $${parseFloat(detalle.costo_unitario).toLocaleString('es-MX', {minimumFractionDigits: 2})}
                        </div>
                        <div class="col-md-3 text-end">
                            <strong style="color: #667eea; font-size: 1.1rem;">
                                $${parseFloat(detalle.monto).toLocaleString('es-MX', {minimumFractionDigits: 2})}
                            </strong>
                        </div>
                    </div>
                </div>
            `;
        });
        
        const content = `
            <div class="row mb-3">
                <div class="col-md-6">
                    <strong>Número Orden:</strong> ${orden.numero}<br>
                    <strong>Proveedor:</strong> ${orden.proveedor}<br>
                    <strong>Fecha:</strong> ${orden.fecha}
                </div>
                <div class="col-md-6 text-end">
                    <strong>Estado:</strong> <span class="estado-badge estado-${orden.estado.toLowerCase().replace(' ', '-')}">${orden.estado}</span><br>
                    <strong style="font-size: 1.3rem; color: #667eea;">Total: $${parseFloat(orden.total).toLocaleString('es-MX', {minimumFractionDigits: 2})}</strong>
                </div>
            </div>
            <hr>
            <h6>Detalles:</h6>
            ${detallesHTML}
            ${orden.observaciones ? `<hr><p><strong>Observaciones:</strong> ${orden.observaciones}</p>` : ''}
        `;
        
        document.getElementById('detalleOrdenContent').innerHTML = content;
        
        // Guardar ID para evidencias
        ordenActualId = id;
        
        // Cargar evidencias
        cargarEvidenciasOrden(id);
        
        // Mostrar modal
        new bootstrap.Modal(document.getElementById('modalDetalleOrden')).show();
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta('Error al cargar detalle', 'danger');
    }
}

async function guardarNuevaOrden(e) {
    e.preventDefault();
    
    try {
        const data = {
            numero: document.getElementById('numeroOrden').value,
            proveedor_id: parseInt(document.getElementById('proveedorOrden').value),
            fecha: document.getElementById('fechaOrden').value,
            observaciones: document.getElementById('observacionesOrden').value,
            detalles: []
        };
        
        if (!data.numero || !data.proveedor_id) {
            mostrarAlerta('Complete todos los campos requeridos', 'warning');
            return;
        }
        
        const response = await fetch('/api/compras/ordenes', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Error al crear orden');
        }
        
        const resultado = await response.json();
        mostrarAlerta('Orden de compra creada exitosamente', 'success');
        
        // Limpiar formulario
        document.getElementById('formNuevaOrden').reset();
        document.getElementById('fechaOrden').valueAsDate = new Date();
        
        // Cerrar modal
        bootstrap.Modal.getInstance(document.getElementById('modalNuevaOrden')).hide();
        
        // Recargar
        cargarOrdenes();
        cargarEstadisticas();
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta(error.message, 'danger');
    }
}

async function abrirEditarOrden(id) {
    try {
        const response = await fetch(`/api/compras/ordenes/${id}`, {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error('Error al cargar orden');
        
        const orden = await response.json();
        ordenActual = orden;
        
        // Pre-llenar formulario de edición
        const editOrdenId = document.getElementById('editOrdenId');
        const editNumeroOrden = document.getElementById('editNumeroOrden');
        const editProveedorOrden = document.getElementById('editProveedorOrden');
        const editFechaOrden = document.getElementById('editFechaOrden');
        const editObservacionesOrden = document.getElementById('editObservacionesOrden');
        
        if (editOrdenId) editOrdenId.value = orden.id;
        if (editNumeroOrden) editNumeroOrden.value = orden.numero;
        if (editProveedorOrden) editProveedorOrden.value = orden.proveedor_id;
        if (editFechaOrden) editFechaOrden.value = orden.fecha_creacion ? orden.fecha_creacion.split('T')[0] : '';
        if (editObservacionesOrden) editObservacionesOrden.value = orden.observaciones || '';
        
        // Mostrar modal de edición
        const modal = document.getElementById('modalEditarOrden');
        if (modal) {
            new bootstrap.Modal(modal).show();
        }
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta('Error al cargar orden', 'danger');
    }
}

async function guardarEditarOrden(e) {
    e.preventDefault();
    
    try {
        const editOrdenId = document.getElementById('editOrdenId');
        const editNumeroOrden = document.getElementById('editNumeroOrden');
        const editProveedorOrden = document.getElementById('editProveedorOrden');
        const editFechaOrden = document.getElementById('editFechaOrden');
        const editObservacionesOrden = document.getElementById('editObservacionesOrden');
        
        if (!editOrdenId || !editNumeroOrden || !editProveedorOrden) {
            mostrarAlerta('Error: Elementos de formulario no encontrados', 'danger');
            return;
        }
        
        const numeroVal = editNumeroOrden.value ? editNumeroOrden.value.trim() : '';
        const proveedorVal = editProveedorOrden.value ? parseInt(editProveedorOrden.value) : 0;
        
        if (!numeroVal || isNaN(proveedorVal) || proveedorVal === 0) {
            mostrarAlerta('Complete todos los campos requeridos (Número y Proveedor)', 'warning');
            return;
        }
        
        const data = {
            numero: numeroVal,
            proveedor_id: proveedorVal,
            fecha: editFechaOrden ? editFechaOrden.value : '',
            observaciones: editObservacionesOrden ? editObservacionesOrden.value : ''
        };
        
        console.log('Enviando datos de actualización:', data);
        
        const response = await fetch(`/api/compras/ordenes/${editOrdenId.value}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            const error = await response.json();
            console.error('Respuesta del servidor:', error);
            throw new Error(error.error || 'Error al actualizar orden');
        }
        
        mostrarAlerta('Orden actualizada correctamente', 'success');
        
        // Cerrar modal
        const modal = document.getElementById('modalEditarOrden');
        if (modal) {
            const modalInstance = bootstrap.Modal.getInstance(modal);
            if (modalInstance) {
                modalInstance.hide();
            }
        }
        
        // Recargar
        cargarOrdenes();
        cargarEstadisticas();
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta(error.message, 'danger');
    }
}

// ============================================================================
// DETALLES DE ÓRDENES
// ============================================================================

let ordenActualDetalles = null;

async function abrirDetallesOrden(ordenId) {
    try {
        // Cargar orden
        const response = await fetch(`/api/compras/ordenes/${ordenId}`, {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error('Error al cargar orden');
        
        const orden = await response.json();
        ordenActualDetalles = orden;
        
        // Cargar detalles
        await cargarDetallesOrden(ordenId);
        
        // Mostrar modal
        const modal = document.getElementById('modalDetallesOrden');
        if (modal) {
            new bootstrap.Modal(modal).show();
        }
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta('Error al cargar detalles', 'danger');
    }
}

async function cargarDetallesOrden(ordenId) {
    try {
        const response = await fetch(`/api/compras/ordenes/${ordenId}/detalles`, {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error('Error al cargar detalles');
        
        const detalles = await response.json();
        
        const tbody = document.getElementById('detallesOrdenTableBody');
        tbody.innerHTML = '';
        
        let subtotal = 0;
        
        if (detalles.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="5" class="text-center text-muted py-3">
                        <i class="fas fa-inbox"></i> Sin productos agregados
                    </td>
                </tr>
            `;
        } else {
            detalles.forEach(detalle => {
                // Redondear el monto a 2 decimales
                const monto = Math.round(detalle.cantidad * detalle.costo_unitario * 100) / 100;
                subtotal += monto;
                
                tbody.innerHTML += `
                    <tr>
                        <td>${detalle.producto}</td>
                        <td class="text-center">${parseFloat(detalle.cantidad).toLocaleString('es-MX', {minimumFractionDigits: 2})}</td>
                        <td class="text-end">$${parseFloat(detalle.costo_unitario).toLocaleString('es-MX', {minimumFractionDigits: 6, maximumFractionDigits: 6})}</td>
                        <td class="text-end"><strong>$${monto.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}</strong></td>
                        <td class="text-center">
                            <button class="btn btn-sm btn-warning" onclick="abrirFormEditarDetalle(${detalle.id})" title="Editar">
                                <i class="fas fa-edit"></i>
                            </button>
                            <button class="btn btn-sm btn-danger" onclick="eliminarDetalle(${ordenActualDetalles.id}, ${detalle.id})" title="Eliminar">
                                <i class="fas fa-trash"></i>
                            </button>
                        </td>
                    </tr>
                `;
            });
        }
        
        // Calcular IVA (16%) y total con redondeo correcto
        const iva = Math.round(subtotal * 0.16 * 100) / 100;
        const total = Math.round((subtotal + iva) * 100) / 100;
        
        document.getElementById('subtotalOrdenDisplay').textContent = `$${subtotal.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
        document.getElementById('ivaOrdenDisplay').textContent = `$${iva.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
        document.getElementById('totalOrdenDisplay').textContent = `$${total.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta('Error al cargar detalles', 'danger');
    }
}

async function abrirFormNuevoDetalle() {
    try {
        // Cargar todos los productos para búsqueda
        const response = await fetch('/api/inventario/productos?page=1&per_page=1000', {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error('Error al cargar productos');
        
        const resultado = await response.json();
        // Guardar productos en variable global para búsqueda
        window.productosParaBusqueda = resultado.data || [];
        
        // Limpiar formulario
        document.getElementById('formDetalleOrden').reset();
        document.getElementById('detalleOrdenId').value = '';
        document.getElementById('detalleOrdenOrdenId').value = ordenActualDetalles.id;
        document.getElementById('detalleProductoId').value = '';
        document.getElementById('detalleProductoValidado').textContent = '';
        document.getElementById('detalleProductoNombre').textContent = '-';
        document.getElementById('detalleBuscaResultados').style.display = 'none';
        document.getElementById('modalDetalleOrdenTitle').textContent = '✏️ Agregar Producto';
        
        // Agregar listeners para búsqueda de producto
        document.getElementById('detalleBuscaProducto').addEventListener('input', buscarProductosEnDetalle);
        document.getElementById('detalleBuscaProducto').addEventListener('focus', mostrarResultadosBusqueda);
        document.getElementById('detalleBuscaProducto').addEventListener('blur', function() {
            setTimeout(() => {
                document.getElementById('detalleBuscaResultados').style.display = 'none';
            }, 200);
        });
        
        // Agregar listeners para cálculo de precio unitario
        document.getElementById('detalleCantidad').addEventListener('change', calcularPrecioUnitario);
        document.getElementById('detalleMontoTotal').addEventListener('change', calcularPrecioUnitario);
        document.getElementById('detalleMontoTotal').addEventListener('blur', redondearMontoTotal);
        document.getElementById('detalleMontoTotal').addEventListener('input', validarMontoTotal);
        
        // Mostrar modal
        const modal = document.getElementById('modalDetalleOrdenForm');
        if (modal) {
            new bootstrap.Modal(modal).show();
        }
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta('Error al abrir formulario', 'danger');
    }
}

// Buscar productos en tiempo real
function buscarProductosEnDetalle() {
    const busqueda = document.getElementById('detalleBuscaProducto').value.trim().toLowerCase();
    const resultsDiv = document.getElementById('detalleBuscaResultados');
    
    if (!busqueda) {
        resultsDiv.style.display = 'none';
        return;
    }
    
    // Filtrar productos por SKU o nombre
    const productosEncontrados = window.productosParaBusqueda.filter(p => {
        const sku = (p.sku || '').toLowerCase();
        const nombre = (p.nombre || '').toLowerCase();
        return sku.includes(busqueda) || nombre.includes(busqueda);
    });
    
    if (productosEncontrados.length === 0) {
        resultsDiv.innerHTML = `<div style="padding: 10px; color: #999;">No se encontraron productos</div>`;
        resultsDiv.style.display = 'block';
        return;
    }
    
    // Mostrar primeros 10 resultados
    const html = productosEncontrados.slice(0, 10).map(p => `
        <div style="
            padding: 10px;
            border-bottom: 1px solid #eee;
            cursor: pointer;
            display: flex;
            justify-content: space-between;
            align-items: center;
        " onmouseover="this.style.backgroundColor='#f5f5f5'" onmouseout="this.style.backgroundColor='white'" onclick="seleccionarProductoDetalle(${p.id}, '${p.sku}', '${p.nombre.replace(/'/g, "\\'")}')">
            <div>
                <strong>${p.sku}</strong> - ${p.nombre}
            </div>
            <div style="font-size: 0.85rem; color: #999;">
                Stock: ${p.stock_actual}
            </div>
        </div>
    `).join('');
    
    resultsDiv.innerHTML = html;
    resultsDiv.style.display = 'block';
}

function mostrarResultadosBusqueda() {
    if (document.getElementById('detalleBuscaProducto').value.trim()) {
        buscarProductosEnDetalle();
    }
}

// Seleccionar producto del dropdown
function seleccionarProductoDetalle(productoId, sku, nombre) {
    document.getElementById('detalleProductoId').value = productoId;
    document.getElementById('detalleBuscaProducto').value = `${sku} - ${nombre}`;
    document.getElementById('detalleProductoNombre').textContent = `${nombre} (${sku})`;
    document.getElementById('detalleProductoValidado').textContent = '✓ Producto validado';
    document.getElementById('detalleProductoValidado').style.color = 'green';
    document.getElementById('detalleBuscaResultados').style.display = 'none';
    document.getElementById('detalleCantidad').focus();
}

// Calcular precio unitario con 6 decimales de precisión
function calcularPrecioUnitario() {
    // Obtener y normalizar los valores (convertir coma a punto)
    const cantidadValue = (document.getElementById('detalleCantidad').value || '').replace(',', '.');
    const montoValue = (document.getElementById('detalleMontoTotal').value || '').replace(',', '.');
    
    const cantidad = parseFloat(cantidadValue) || 0;
    const montoTotal = parseFloat(montoValue) || 0;
    
    if (cantidad > 0 && montoTotal > 0) {
        // Redondear el monto total a 2 decimales primero
        const montoRedondeado = Math.round(montoTotal * 100) / 100;
        // Calcular precio unitario con precisión de 6 decimales
        // Multiplicar por 1000000 para mantener precisión, luego redondear, luego dividir
        const precioUnitario = Math.round((montoRedondeado / cantidad) * 1000000) / 1000000;
        
        // Mostrar sin formato de miles (los inputs numéricos no aceptan comas)
        document.getElementById('detalleCostoUnitario').value = precioUnitario.toFixed(6);
        document.getElementById('detalleMontoDisplay').textContent = `$${montoRedondeado.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
    } else {
        document.getElementById('detalleCostoUnitario').value = '';
        document.getElementById('detalleMontoDisplay').textContent = '$0.00';
    }
}

// Validar el monto total mientras se escribe
function validarMontoTotal() {
    const montoInput = document.getElementById('detalleMontoTotal');
    let valor = montoInput.value;
    
    // Permitir solo números, puntos y comas
    valor = valor.replace(/[^0-9,.]/, '');
    
    // Si hay coma, convertir a punto
    if (valor.includes(',')) {
        valor = valor.replace(',', '.');
    }
    
    // Asegurar solo un punto decimal
    const partes = valor.split('.');
    if (partes.length > 2) {
        valor = partes[0] + '.' + partes.slice(1).join('');
    }
    
    montoInput.value = valor;
}

// Redondear automáticamente el monto total a 2 decimales cuando pierda el foco
function redondearMontoTotal() {
    const montoInput = document.getElementById('detalleMontoTotal');
    let montoValue = montoInput.value || '';
    
    // Limpiar: remover espacios y comillas/caracteres especiales
    montoValue = montoValue.trim();
    
    // Normalizar separador: convertir coma a punto
    montoValue = montoValue.replace(',', '.');
    
    // Remover cualquier carácter que no sea número o punto
    montoValue = montoValue.replace(/[^0-9.]/g, '');
    
    // Asegurar que solo hay un punto
    const partes = montoValue.split('.');
    if (partes.length > 2) {
        montoValue = partes[0] + '.' + partes.slice(1).join('');
    }
    
    const montoNumero = parseFloat(montoValue) || 0;
    
    if (montoNumero > 0) {
        const montoRedondeado = Math.round(montoNumero * 100) / 100;
        // Guardar con formato correcto
        montoInput.value = montoRedondeado.toFixed(2);
    } else {
        montoInput.value = '';
    }
    
    calcularPrecioUnitario();
}

async function abrirFormEditarDetalle(detalleId) {
    try {
        // Cargar todos los productos para búsqueda
        const response = await fetch('/api/inventario/productos?page=1&per_page=1000', {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error('Error al cargar productos');
        
        const resultado = await response.json();
        window.productosParaBusqueda = resultado.data || [];
        
        // Cargar detalles de la orden actual para obtener el detalle específico
        const ordenId = ordenActualDetalles.id;
        const detallesResponse = await fetch(`/api/compras/ordenes/${ordenId}`, {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!detallesResponse.ok) throw new Error('Error al cargar detalles');
        
        const ordenData = await detallesResponse.json();
        const detalle = ordenData.detalles.find(d => d.id === detalleId);
        
        if (!detalle) throw new Error('Detalle no encontrado');
        
        // Cargar datos en el formulario
        document.getElementById('detalleOrdenId').value = detalleId;
        document.getElementById('detalleOrdenOrdenId').value = ordenId;
        document.getElementById('detalleProductoId').value = detalle.producto_id;
        
        // Manejar producto que puede no tener datos completos
        const skuProducto = detalle.producto && detalle.producto.sku ? detalle.producto.sku : 'Sin SKU';
        const nombreProducto = detalle.producto && detalle.producto.nombre ? detalle.producto.nombre : 'Sin Nombre';
        
        document.getElementById('detalleBuscaProducto').value = `${skuProducto} - ${nombreProducto}`;
        document.getElementById('detalleCantidad').value = detalle.cantidad;
        
        // Calcular monto redondeado a 2 decimales
        const montoTotal = Math.round(detalle.cantidad * detalle.costo_unitario * 100) / 100;
        document.getElementById('detalleMontoTotal').value = montoTotal.toFixed(2);
        
        // Mostrar costo unitario con 6 decimales (sin formato de miles)
        document.getElementById('detalleCostoUnitario').value = parseFloat(detalle.costo_unitario).toFixed(6);
        
        document.getElementById('detalleProductoNombre').textContent = `${nombreProducto} (${skuProducto})`;
        document.getElementById('detalleProductoValidado').textContent = '✓ Producto validado';
        document.getElementById('detalleProductoValidado').style.color = 'green';
        document.getElementById('detalleMontoDisplay').textContent = `$${montoTotal.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
        
        document.getElementById('modalDetalleOrdenTitle').textContent = '✏️ Editar Producto';
        
        // Agregar listeners para búsqueda de producto
        document.getElementById('detalleBuscaProducto').addEventListener('input', buscarProductosEnDetalle);
        document.getElementById('detalleBuscaProducto').addEventListener('focus', mostrarResultadosBusqueda);
        document.getElementById('detalleBuscaProducto').addEventListener('blur', function() {
            setTimeout(() => {
                document.getElementById('detalleBuscaResultados').style.display = 'none';
            }, 200);
        });
        
        // Agregar listeners para cálculo
        document.getElementById('detalleCantidad').addEventListener('change', calcularPrecioUnitario);
        document.getElementById('detalleMontoTotal').addEventListener('change', calcularPrecioUnitario);
        document.getElementById('detalleMontoTotal').addEventListener('blur', redondearMontoTotal);
        document.getElementById('detalleMontoTotal').addEventListener('input', validarMontoTotal);
        
        // Mostrar modal
        const modal = document.getElementById('modalDetalleOrdenForm');
        if (modal) {
            new bootstrap.Modal(modal).show();
        }
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta('Error al editar detalle', 'danger');
    }
}

async function guardarDetalle(e) {
    e.preventDefault();
    
    try {
        const detalleId = document.getElementById('detalleOrdenId').value;
        const ordenId = document.getElementById('detalleOrdenOrdenId').value;
        const productoId = document.getElementById('detalleProductoId').value;
        
        // Asegurar que el monto está redondeado antes de guardar
        redondearMontoTotal();
        
        let cantidad = document.getElementById('detalleCantidad').value;
        let montoTotal = document.getElementById('detalleMontoTotal').value;
        let costoUnitario = document.getElementById('detalleCostoUnitario').value;
        
        // Validación: verificar que el producto esté seleccionado
        if (!productoId) {
            mostrarAlerta('Por favor, seleccione un producto de la lista', 'warning');
            return;
        }
        
        if (!cantidad || !montoTotal || !costoUnitario) {
            mostrarAlerta('Complete todos los campos', 'warning');
            return;
        }
        
        // Normalizar valores (convertir coma a punto si existe)
        cantidad = parseFloat((cantidad + '').replace(',', '.'));
        montoTotal = parseFloat((montoTotal + '').replace(',', '.'));
        costoUnitario = parseFloat((costoUnitario + '').replace(',', '.'));
        
        // Redondear valores correctamente
        const cantidadRedondeada = Math.round(cantidad * 100) / 100;
        const montoRedondeado = Math.round(montoTotal * 100) / 100;
        // Redondear costo unitario con precisión de 6 decimales usando multiplicación
        const costoRedondeado = Math.round(costoUnitario * 1000000) / 1000000;
        
        // Validar que los cálculos sean correctos
        const montoCalculado = Math.round(cantidadRedondeada * costoRedondeado * 100) / 100;
        
        if (Math.abs(montoCalculado - montoRedondeado) > 0.01) {
            mostrarAlerta(`Error: El monto no coincide. Esperado: $${montoRedondeado.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}, Calculado: $${montoCalculado.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}`, 'warning');
            return;
        }
        
        const data = {
            producto_id: parseInt(productoId),
            cantidad: cantidadRedondeada,
            costo_unitario: costoRedondeado
        };
        
        let url = `/api/compras/ordenes/${ordenId}/detalles`;
        let method = 'POST';
        
        if (detalleId) {
            url += `/${detalleId}`;
            method = 'PUT';
        }
        
        const response = await fetch(url, {
            method: method,
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Error al guardar detalle');
        }
        
        mostrarAlerta(detalleId ? 'Detalle actualizado' : 'Detalle agregado', 'success');
        
        // Cerrar modal
        const modal = document.getElementById('modalDetalleOrdenForm');
        if (modal) {
            const modalInstance = bootstrap.Modal.getInstance(modal);
            if (modalInstance) {
                modalInstance.hide();
            }
        }
        
        // Recargar detalles
        await cargarDetallesOrden(ordenId);
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta(error.message, 'danger');
    }
}

async function eliminarDetalle(ordenId, detalleId) {
    if (!confirm('¿Eliminar este producto?')) return;
    
    try {
        const response = await fetch(`/api/compras/ordenes/${ordenId}/detalles/${detalleId}`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error('Error al eliminar detalle');
        
        mostrarAlerta('Detalle eliminado', 'success');
        await cargarDetallesOrden(ordenId);
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta('Error al eliminar detalle', 'danger');
    }
}

// ============================================================================
// FACTURAS
// ============================================================================

async function cargarFacturas(pagina = 1) {
    try {
        const response = await fetch(`/api/compras/facturas?page=${pagina}&per_page=${porPaginaFacturas}`, {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error('Error al cargar facturas');
        
        const resultado = await response.json();
        paginaActualFacturas = pagina;
        
        const tbody = document.getElementById('facturasTableBody');
        tbody.innerHTML = '';
        
        if (resultado.data.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="8" class="text-center text-muted py-4">
                        <i class="fas fa-inbox"></i> No hay facturas registradas
                    </td>
                </tr>
            `;
        } else {
            resultado.data.forEach(factura => {
                let estadoBadge = `<span class="estado-badge estado-${factura.estado.toLowerCase()}">`;
                if (factura.estado === 'Borrador') estadoBadge += factura.estado;
                else if (factura.estado === 'Completada') estadoBadge += factura.estado;
                else if (factura.estado === 'Anulada') estadoBadge += factura.estado;
                estadoBadge += '</span>';
                
                // Obtener cantidad de productos del backend
                const cantidadProductos = factura.cantidad_productos || (factura.detalles ? factura.detalles.length : 0);
                
                tbody.innerHTML += `
                    <tr>
                        <td><strong>${factura.numero_factura}</strong></td>
                        <td>${factura.numero_orden}</td>
                        <td>${factura.proveedor}</td>
                        <td>${factura.fecha}</td>
                        <td><span class="badge bg-primary">${cantidadProductos} artículos</span></td>
                        <td>$${parseFloat(factura.total_con_iva || factura.total).toLocaleString('es-MX', {minimumFractionDigits: 2})}</td>
                        <td>${estadoBadge}</td>
                        <td>
                            <button class="btn btn-sm btn-info table-action-btn" onclick="verDetalleFactura(${factura.id})">
                                <i class="fas fa-eye"></i> Ver
                            </button>
                            ${factura.estado === 'Borrador' ? `
                                <button class="btn btn-sm btn-warning table-action-btn" onclick="abrirEditarFactura(${factura.id})">
                                    <i class="fas fa-edit"></i> Editar
                                </button>
                                <button class="btn btn-sm btn-success table-action-btn" onclick="completarFactura(${factura.id}, this)">
                                    <i class="fas fa-check"></i> Completar
                                </button>
                                <button class="btn btn-sm btn-danger table-action-btn" onclick="anularFactura(${factura.id})">
                                    <i class="fas fa-trash"></i> Anular
                                </button>
                            ` : ''}
                        </td>
                    </tr>
                `;
            });
        }
        
        actualizarPaginacion('paginacionFacturas', resultado.pages, paginaActualFacturas, cargarFacturas);
        
    } catch (error) {
        console.error('Error:', error);
    }
}

async function prepararFacturaDesdeOrden(id) {
    try {
        const response = await fetch(`/api/compras/ordenes/${id}`, {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error('Error al cargar orden');
        
        const orden = await response.json();
        ordenActual = orden;
        
        // Pre-llenar datos de orden
        document.getElementById('numOrdenFactura').value = orden.numero;
        document.getElementById('proveedorFactura').value = orden.proveedor;
        document.getElementById('fechaFactura').valueAsDate = new Date();
        document.getElementById('fechaRecepcion').valueAsDate = new Date();
        
        // Cargar detalles desde la orden
        cargarDetallesFacturaDesdeOrden(orden.detalles);
        
        // Sugerir número de factura único
        await sugerirNumeroFactura();
        
        // Mostrar modal
        new bootstrap.Modal(document.getElementById('modalNuevaFactura')).show();
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta('Error al preparar factura', 'danger');
    }
}

// Cargar número de factura sugerido
async function sugerirNumeroFactura() {
    try {
        const response = await fetch('/api/compras/facturas/sugerir-numero', {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) {
            console.warn('No se pudo sugerir número de factura');
            return;
        }
        
        const data = await response.json();
        const inputNumero = document.getElementById('numeroFactura');
        if (inputNumero) {
            inputNumero.value = data.numero_sugerido;
            inputNumero.placeholder = `Ej: ${data.numero_sugerido}`;
        }
    } catch (error) {
        console.error('Error al sugerir número:', error);
    }
}

// Cargar detalles de factura desde la orden de compra
function cargarDetallesFacturaDesdeOrden(detalles) {
    const tbody = document.getElementById('detallesFacturaContainer');
    
    if (!detalles || detalles.length === 0) {
        tbody.innerHTML = `
            <tr class="text-muted">
                <td colspan="6" class="text-center py-3">
                    No hay detalles en la orden
                </td>
            </tr>
        `;
        return;
    }
    
    // Guardar detalles en variable global para recuperarlos después
    window.detallesOrdenActual = detalles;
    
    tbody.innerHTML = detalles.map((detalle, index) => {
        const subtotalItem = detalle.cantidad * detalle.costo_unitario;
        return `
            <tr>
                <td>
                    <small>
                        <strong>${detalle.producto || 'Producto'}</strong><br>
                        <span class="text-muted">Cantidad: ${parseFloat(detalle.cantidad).toLocaleString('es-MX', {minimumFractionDigits: 2})}</span>
                    </small>
                </td>
                <td class="text-center">
                    ${parseFloat(detalle.cantidad).toLocaleString('es-MX', {minimumFractionDigits: 2})}
                </td>
                <td class="text-end">
                    $${parseFloat(detalle.costo_unitario).toLocaleString('es-MX', {minimumFractionDigits: 6, maximumFractionDigits: 6})}
                </td>
                <td class="text-end">
                    $${subtotalItem.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}
                </td>
                <td class="text-center">
                    <input type="checkbox" class="checkbox-detalle-factura" 
                           data-index="${index}" 
                           data-producto-id="${detalle.producto_id}"
                           data-cantidad="${detalle.cantidad}" 
                           data-costo-unitario="${detalle.costo_unitario}"
                           data-monto="${subtotalItem}"
                           onchange="calcularTotalesFactura()" checked>
                </td>
                <td class="text-center">
                    <small>${index + 1}</small>
                </td>
            </tr>
        `;
    }).join('');
    
    // Calcular totales iniciales
    calcularTotalesFactura();
}

// Calcular totales (Subtotal, IVA, Total)
function calcularTotalesFactura() {
    const checkboxes = document.querySelectorAll('.checkbox-detalle-factura:checked');
    let subtotal = 0;
    
    checkboxes.forEach(checkbox => {
        const monto = parseFloat(checkbox.getAttribute('data-monto')) || 0;
        subtotal += monto;
    });
    
    const iva = subtotal * 0.16;
    const total = subtotal + iva;
    
    // Actualizar display
    document.getElementById('subtotalFactura').textContent = 
        `$${subtotal.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
    
    document.getElementById('ivaFactura').textContent = 
        `$${iva.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
    
    document.getElementById('totalFacturaAuto').textContent = 
        `$${total.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}`;
    
    // Guardar valores para cuando se cree la factura
    window.facturaTotales = {
        subtotal: Math.round(subtotal * 100) / 100,
        iva: Math.round(iva * 100) / 100,
        total: Math.round(total * 100) / 100
    };
}

// Marcar/desmarcar todos los detalles
function marcarTodosDetallesFactura(marcar) {
    const checkboxes = document.querySelectorAll('.checkbox-detalle-factura');
    checkboxes.forEach(checkbox => {
        checkbox.checked = marcar;
    });
    calcularTotalesFactura();
}

// Flag para prevenir envíos múltiples
let guardandoFactura = false;

async function guardarNuevaFactura(e) {
    e.preventDefault();
    
    // Prevenir envíos múltiples
    if (guardandoFactura) {
        mostrarAlerta('Por favor espere, enviando factura...', 'info');
        return;
    }
    
    // Deshabilitar botón y marcar como guardando
    guardandoFactura = true;
    const btnGuardar = document.querySelector('button[onclick*="guardarNuevaFactura"]') || 
                      document.querySelector('form[id="formNuevaFactura"] button[type="submit"]');
    if (btnGuardar) {
        btnGuardar.disabled = true;
        btnGuardar.textContent = 'Guardando...';
    }
    
    try {
        // Validar que haya detalles seleccionados
        const detallesSeleccionados = document.querySelectorAll('.checkbox-detalle-factura:checked');
        if (detallesSeleccionados.length === 0) {
            mostrarAlerta('Seleccione al menos un detalle para incluir en la factura', 'warning');
            guardandoFactura = false;
            if (btnGuardar) {
                btnGuardar.disabled = false;
                btnGuardar.textContent = 'Crear Factura';
            }
            return;
        }
        
        // Obtener detalles seleccionados con todos los datos necesarios
        const detalles = Array.from(detallesSeleccionados).map(checkbox => {
            const index = parseInt(checkbox.getAttribute('data-index'));
            return {
                producto_id: parseInt(checkbox.getAttribute('data-producto-id')),
                detalle_index: index,
                cantidad: parseFloat(checkbox.getAttribute('data-cantidad')),
                costo_unitario: parseFloat(checkbox.getAttribute('data-costo-unitario')),
                monto: parseFloat(checkbox.getAttribute('data-monto'))
            };
        });
        
        const data = {
            numero_factura: document.getElementById('numeroFactura').value,
            orden_compra_id: ordenActual.id,
            fecha_factura: document.getElementById('fechaFactura').value,
            fecha_recepcion: document.getElementById('fechaRecepcion').value,
            observaciones: document.getElementById('observacionesFactura').value,
            subtotal: window.facturaTotales ? window.facturaTotales.subtotal : 0,
            iva: window.facturaTotales ? window.facturaTotales.iva : 0,
            total: window.facturaTotales ? window.facturaTotales.total : 0,
            detalles: detalles
        };
        
        if (!data.numero_factura) {
            mostrarAlerta('Complete el número de factura', 'warning');
            guardandoFactura = false;
            if (btnGuardar) {
                btnGuardar.disabled = false;
                btnGuardar.textContent = 'Crear Factura';
            }
            return;
        }
        
        const response = await fetch('/api/compras/facturas', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            
            // Si el error es por número duplicado, ofrecer el sugerido
            if (errorData.numero_sugerido) {
                const mensajeCompleto = `${errorData.error}\n\nNúmero sugerido: ${errorData.numero_sugerido}`;
                mostrarAlerta(mensajeCompleto, 'warning');
                
                // Auto-llenar con el número sugerido
                document.getElementById('numeroFactura').value = errorData.numero_sugerido;
                
                // Habilitar el botón de nuevo
                guardandoFactura = false;
                if (btnGuardar) {
                    btnGuardar.disabled = false;
                    btnGuardar.textContent = 'Crear Factura';
                }
                
                return;
            }
            
            throw new Error(errorData.error || 'Error al crear factura');
        }
        
        const resultado = await response.json();
        mostrarAlerta('Factura creada como borrador - Subtotal: $' + data.subtotal.toLocaleString('es-MX', {minimumFractionDigits: 2}) + ', Total: $' + data.total.toLocaleString('es-MX', {minimumFractionDigits: 2}), 'success');
        
        // Cerrar modal
        bootstrap.Modal.getInstance(document.getElementById('modalNuevaFactura')).hide();
        
        // Recargar
        cargarFacturas();
        cargarEstadisticas();
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta(error.message, 'danger');
    } finally {
        // Reabilitar botón
        guardandoFactura = false;
        if (btnGuardar) {
            btnGuardar.disabled = false;
            btnGuardar.textContent = 'Crear Factura';
        }
    }
}

async function completarFactura(id, btnElement) {
    if (!confirm('¿Completar factura y procesar inventario?\n\nEsto actualizará automáticamente el stock de todos los productos RECIBIDOS O PARCIALES.\n\nLos items marcados como PENDIENTES NO se agregarán al inventario.')) return;
    
    try {
        // Usar el elemento del botón pasado, o intentar obtenerlo del evento
        const btnCompletar = btnElement || (event && event.target) || document.querySelector('[onclick*="completarFactura"]');
        const originalHtml = btnCompletar?.innerHTML || '';
        
        if (btnCompletar) {
            btnCompletar.disabled = true;
            btnCompletar.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Procesando...';
        }
        
        const response = await fetch(`/api/compras/facturas/${id}/completar`, {
            method: 'POST',
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) {
            const error = await response.json();
            // Mostrar errores específicos de validación
            if (error.items_sin_marcar) {
                throw new Error(`${error.error}\n\nItems sin marcar:\n${error.items_sin_marcar.map(i => `- ${i.producto}`).join('\n')}`);
            }
            throw new Error(error.error || 'Error al completar');
        }
        
        const data = await response.json();
        
        // Mostrar modal de confirmación con detalles
        mostrarModalCompletacionFactura(data);
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta(error.message, 'danger');
    } finally {
        // Restaurar botón
        const btnCompletar = btnElement || (event && event.target);
        if (btnCompletar) {
            btnCompletar.disabled = false;
            btnCompletar.innerHTML = originalHtml;
        }
    }
}

function mostrarModalCompletacionFactura(datos) {
    // Separar detalles procesados (actualizados en inventario) de pendientes
    const detallesActualizados = datos.detalles_procesados.filter(d => d.inventario_actualizado);
    const detallesPendientes = datos.detalles_procesados.filter(d => !d.inventario_actualizado);
    
    // Crear HTML con detalles de productos ACTUALIZADOS
    let detallesHTML = '';
    if (detallesActualizados.length > 0) {
        detallesHTML = '<div class="table-responsive"><table class="table table-sm table-striped">';
        detallesHTML += '<thead class="table-success"><tr><th>Producto</th><th class="text-center">Estado</th><th class="text-center">Cantidad</th><th>Nuevo Stock</th><th>Costo Promedio Anterior</th><th>Costo Promedio Nuevo</th></tr></thead><tbody>';
        
        detallesActualizados.forEach(detalle => {
            const costoAnterior = parseFloat(detalle.costo_promedio_anterior).toFixed(2);
            const costoNuevo = parseFloat(detalle.costo_promedio_nuevo).toFixed(2);
            const variacion = (costoNuevo - costoAnterior).toFixed(2);
            const variacionClass = variacion > 0 ? 'text-danger' : variacion < 0 ? 'text-success' : '';
            const estadoBadge = detalle.estado === 'Recibido' ? '<span class="badge bg-success">✓ Recibido</span>' : '<span class="badge bg-warning">⚠ Parcial</span>';
            
            detallesHTML += `
                <tr>
                    <td><strong>${detalle.producto_nombre}</strong></td>
                    <td class="text-center">${estadoBadge}</td>
                    <td class="text-center"><badge class="bg-primary">${parseFloat(detalle.cantidad_ingresada).toFixed(2)}</badge></td>
                    <td class="text-center"><strong>${parseFloat(detalle.nuevo_stock).toFixed(2)}</strong></td>
                    <td>$${costoAnterior}</td>
                    <td><strong class="${variacionClass}">$${costoNuevo}</strong></td>
                </tr>
            `;
        });
        
        detallesHTML += '</tbody></table></div>';
    }
    
    // Crear HTML para detalles PENDIENTES (no procesados)
    let detallesPendientesHTML = '';
    if (detallesPendientes.length > 0) {
        detallesPendientesHTML = `
        <div class="alert alert-warning mt-3">
            <strong><i class="fas fa-exclamation-circle me-2"></i>Productos Pendientes (${detallesPendientes.length})</strong>
            <p class="mt-2 mb-0">Los siguientes productos NO han sido agregados al inventario:</p>
            <div class="table-responsive mt-2">
                <table class="table table-sm table-sm mb-0">
                    <thead class="table-warning">
                        <tr><th>Producto</th><th class="text-center">Estado</th><th class="text-center">Cantidad Solicitada</th><th>Razón</th></tr>
                    </thead>
                    <tbody>
                        ${detallesPendientes.map(d => `
                            <tr>
                                <td><strong>${d.producto_nombre}</strong></td>
                                <td class="text-center"><span class="badge bg-danger">✗ ${d.estado}</span></td>
                                <td class="text-center">${parseFloat(d.cantidad_solicitada).toFixed(2)}</td>
                                <td>${d.razon}</td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            </div>
        </div>
        `;
    }
    
    // Crear modal
    const modalHTML = `
        <div class="modal fade" id="modalCompletacionFactura" tabindex="-1">
            <div class="modal-dialog modal-lg">
                <div class="modal-content border-success">
                    <div class="modal-header bg-success text-white">
                        <h5 class="modal-title">
                            <i class="fas fa-check-circle me-2"></i>Factura Completada Exitosamente
                        </h5>
                        <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <div class="alert alert-success mb-3">
                            <strong>Factura #${datos.numero_factura}</strong> ha sido completada y el inventario ha sido actualizado automáticamente.
                        </div>
                        
                        ${detallesActualizados.length > 0 ? `
                        <h6 class="mb-3">
                            <i class="fas fa-box me-2"></i>Productos Ingresados al Inventario (${datos.cantidad_productos})
                        </h6>
                        ${detallesHTML}
                        ` : ''}
                        
                        ${detallesPendientesHTML}
                        
                        <div class="alert alert-info mt-3">
                            <small>
                                <strong>Cambios realizados:</strong>
                                <ul class="mb-0 mt-2">
                                    <li>✓ Stock disponible actualizado en tiempo real (solo productos recibidos)</li>
                                    <li>✓ Costo promedio recalculado (ponderado)</li>
                                    <li>✓ Movimientos registrados para auditoría</li>
                                    <li>✓ Orden de compra marcada como completada</li>
                                </ul>
                            </small>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-success" data-bs-dismiss="modal" onclick="cargarFacturas(); cargarEstadisticas();">
                            <i class="bi bi-check me-2"></i>Aceptar y Actualizar
                        </button>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    // Insertar y mostrar modal
    const modalContainer = document.getElementById('modalContainer');
    const oldModal = document.getElementById('modalCompletacionFactura');
    if (oldModal) oldModal.remove();
    
    modalContainer.insertAdjacentHTML('beforeend', modalHTML);
    const modal = new bootstrap.Modal(document.getElementById('modalCompletacionFactura'));
    modal.show();
}

async function anularFactura(id) {
    if (!confirm('¿Anular factura y revertir cambios?')) return;
    
    try {
        const response = await fetch(`/api/compras/facturas/${id}/anular`, {
            method: 'POST',
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error('Error al anular');
        
        mostrarAlerta('Factura anulada y cambios revertidos', 'success');
        cargarFacturas();
        cargarEstadisticas();
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta(error.message, 'danger');
    }
}

// NOTA: La función verDetalleFactura está definida al final del archivo con soporte de evidencias

async function abrirEditarFactura(id) {
    try {
        const response = await fetch(`/api/compras/facturas/${id}`, {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error('Error al cargar factura');
        
        const factura = await response.json();
        
        // Pre-llenar formulario de edición
        const editFacturaId = document.getElementById('editFacturaId');
        const editNumeroFactura = document.getElementById('editNumeroFactura');
        const editOrdenFactura = document.getElementById('editOrdenFactura');
        const editProveedorFactura = document.getElementById('editProveedorFactura');
        const editFechaFactura = document.getElementById('editFechaFactura');
        const editFechaRecepcionFactura = document.getElementById('editFechaRecepcionFactura');
        const editObservacionesFactura = document.getElementById('editObservacionesFactura');
        
        if (editFacturaId) editFacturaId.value = factura.id;
        if (editNumeroFactura) editNumeroFactura.value = factura.numero_factura;
        if (editOrdenFactura) editOrdenFactura.value = factura.numero_orden;
        if (editProveedorFactura) editProveedorFactura.value = factura.proveedor;
        if (editFechaFactura) editFechaFactura.value = factura.fecha_factura_iso ? factura.fecha_factura_iso.split('T')[0] : '';
        if (editFechaRecepcionFactura) editFechaRecepcionFactura.value = factura.fecha_recepcion_iso ? factura.fecha_recepcion_iso.split('T')[0] : '';
        if (editObservacionesFactura) editObservacionesFactura.value = factura.observaciones || '';
        
        // Mostrar modal de edición
        const modal = document.getElementById('modalEditarFactura');
        if (modal) {
            new bootstrap.Modal(modal).show();
        }
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta('Error al cargar factura', 'danger');
    }
}

async function guardarEditarFactura(e) {
    e.preventDefault();
    
    try {
        const editFacturaId = document.getElementById('editFacturaId');
        const editNumeroFactura = document.getElementById('editNumeroFactura');
        const editFechaFactura = document.getElementById('editFechaFactura');
        const editFechaRecepcionFactura = document.getElementById('editFechaRecepcionFactura');
        const editObservacionesFactura = document.getElementById('editObservacionesFactura');
        
        if (!editFacturaId || !editNumeroFactura || !editFechaFactura) {
            mostrarAlerta('Error: Elementos de formulario no encontrados', 'danger');
            return;
        }
        
        const numeroVal = editNumeroFactura.value ? editNumeroFactura.value.trim() : '';
        
        if (!numeroVal) {
            mostrarAlerta('Complete el número de factura', 'warning');
            return;
        }
        
        const data = {
            numero_factura: numeroVal,
            fecha_factura: editFechaFactura.value,
            fecha_recepcion: editFechaRecepcionFactura ? editFechaRecepcionFactura.value : '',
            observaciones: editObservacionesFactura ? editObservacionesFactura.value : ''
        };
        
        console.log('Enviando datos de actualización de factura:', data);
        
        const response = await fetch(`/api/compras/facturas/${editFacturaId.value}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            },
            body: JSON.stringify(data)
        });
        
        if (!response.ok) {
            const error = await response.json();
            console.error('Respuesta del servidor:', error);
            throw new Error(error.error || 'Error al actualizar factura');
        }
        
        mostrarAlerta('Factura actualizada correctamente', 'success');
        
        // Cerrar modal
        const modal = document.getElementById('modalEditarFactura');
        if (modal) {
            const modalInstance = bootstrap.Modal.getInstance(modal);
            if (modalInstance) {
                modalInstance.hide();
            }
        }
        
        // Recargar
        cargarFacturas();
        cargarEstadisticas();
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta(error.message, 'danger');
    }
}

// ============================================================================
// PROVEEDORES
// ============================================================================

async function cargarProveedoresDropdown() {
    try {
        const response = await fetch('/api/compras/proveedores', {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error('Error');
        
        const data = await response.json();
        const select = document.getElementById('proveedorOrden');
        const selectEdit = document.getElementById('editProveedorOrden');
        
        data.data.forEach(proveedor => {
            const option = document.createElement('option');
            option.value = proveedor.id;
            option.textContent = proveedor.nombre;
            
            // Agregar al select principal si existe
            if (select) {
                select.appendChild(option);
            }
            
            // También agregar al select de edición si existe
            if (selectEdit) {
                const optionEdit = option.cloneNode(true);
                selectEdit.appendChild(optionEdit);
            }
        });
        
    } catch (error) {
        console.error('Error:', error);
    }
}

async function cargarProveedores() {
    try {
        const response = await fetch('/api/compras/proveedores', {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error('Error');
        
        const data = await response.json();
        const tbody = document.getElementById('proveedoresTableBody');
        tbody.innerHTML = '';
        
        data.data.forEach(prov => {
            tbody.innerHTML += `
                <tr>
                    <td>${prov.codigo}</td>
                    <td><strong>${prov.nombre}</strong></td>
                    <td>${prov.contacto}</td>
                    <td>${prov.email}</td>
                    <td>${prov.telefono}</td>
                    <td><span class="badge bg-primary">${prov.dias_entrega} días</span></td>
                </tr>
            `;
        });
        
    } catch (error) {
        console.error('Error:', error);
    }
}

// ============================================================================
// UTILIDADES
// ============================================================================

function actualizarPaginacion(containerId, totalPages, currentPage, callback) {
    const container = document.getElementById(containerId);
    if (!container || totalPages <= 1) return;
    
    let html = '<nav><ul class="pagination justify-content-center">';
    
    // Botón Anterior
    if (currentPage > 1) {
        html += `<li class="page-item"><a class="page-link" href="#" onclick="event.preventDefault(); ${callback.name}(${currentPage - 1});">← Anterior</a></li>`;
    }
    
    // Números de página
    for (let i = 1; i <= totalPages; i++) {
        if (i === currentPage) {
            html += `<li class="page-item active"><a class="page-link">${i}</a></li>`;
        } else {
            html += `<li class="page-item"><a class="page-link" href="#" onclick="event.preventDefault(); ${callback.name}(${i});">${i}</a></li>`;
        }
    }
    
    // Botón Siguiente
    if (currentPage < totalPages) {
        html += `<li class="page-item"><a class="page-link" href="#" onclick="event.preventDefault(); ${callback.name}(${currentPage + 1});">Siguiente →</a></li>`;
    }
    
    html += '</ul></nav>';
    container.innerHTML = html;
}

function abrirModalNuevaOrden() {
    document.getElementById('formNuevaOrden').reset();
    document.getElementById('fechaOrden').valueAsDate = new Date();
    document.getElementById('totalOrdenAuto').value = '$0.00';
}

function abrirModalNuevaFactura() {
    if (!ordenActual || !ordenActual.id) {
        mostrarAlerta('Seleccione una orden para crear factura', 'warning');
        return;
    }
    
    // Preparar factura con datos de la orden
    prepararFacturaDesdeOrden(ordenActual.id);
}

function mostrarAlerta(mensaje, tipo = 'info') {
    // Usar toast o alert nativo
    const iconos = {
        'success': 'fas fa-check-circle',
        'danger': 'fas fa-exclamation-circle',
        'warning': 'fas fa-exclamation-triangle',
        'info': 'fas fa-info-circle'
    };
    
    console.log(`[${tipo.toUpperCase()}] ${mensaje}`);
    alert(mensaje);
}

// ============================================================================
// EVIDENCIAS - ÓRDENES DE COMPRA
// ============================================================================

async function subirEvidenciaOrden() {
    const fileInput = document.getElementById('inputEvidenciaOrden');
    if (!fileInput.files.length) {
        mostrarAlerta('Seleccione un archivo para subir', 'warning');
        return;
    }
    
    const formData = new FormData();
    formData.append('archivo', fileInput.files[0]);
    
    try {
        const response = await fetch(`/api/compras/ordenes/${ordenActualId}/evidencias`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            },
            body: formData
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Error al subir evidencia');
        }
        
        mostrarAlerta('Evidencia subida exitosamente', 'success');
        fileInput.value = '';
        document.getElementById('previewEvidenciaOrden').style.display = 'none';
        cargarEvidenciasOrden(ordenActualId);
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta(error.message, 'danger');
    }
}

async function cargarEvidenciasOrden(ordenId) {
    const container = document.getElementById('listaEvidenciasOrden');
    if (!container) return;
    
    try {
        const response = await fetch(`/api/compras/ordenes/${ordenId}/evidencias`, {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error('Error al cargar evidencias');
        
        const data = await response.json();
        
        if (!data.evidencias || data.evidencias.length === 0) {
            container.innerHTML = '<p class="text-muted text-center"><i class="fas fa-image"></i> No hay evidencias cargadas</p>';
            return;
        }
        
        const token = localStorage.getItem('token');
        let html = '<div class="row g-2">';
        data.evidencias.forEach((ev, index) => {
            const isPdf = ev.nombre.toLowerCase().endsWith('.pdf');
            const urlConToken = `${ev.url}&token=${token}`;
            html += `
                <div class="col-4 col-md-3">
                    <div class="position-relative" style="border: 1px solid #dee2e6; border-radius: 8px; overflow: hidden;">
                        ${isPdf ? 
                            `<div class="d-flex align-items-center justify-content-center bg-light" style="height: 100px; cursor: pointer;" onclick="verImagenGrande('${urlConToken}', '${ev.nombre}')">
                                <i class="fas fa-file-pdf fa-3x text-danger"></i>
                            </div>` :
                            `<img src="${urlConToken}" class="img-fluid" style="height: 100px; width: 100%; object-fit: cover; cursor: pointer;" 
                                onclick="verImagenGrande('${urlConToken}', '${ev.nombre}')">`
                        }
                        <button type="button" class="btn btn-sm btn-danger position-absolute" 
                            style="top: 2px; right: 2px; padding: 2px 6px; font-size: 10px;"
                            onclick="eliminarEvidenciaOrden(${index})">
                            <i class="fas fa-times"></i>
                        </button>
                        <small class="d-block text-center text-truncate px-1" style="font-size: 10px;">${ev.nombre}</small>
                    </div>
                </div>
            `;
        });
        html += '</div>';
        container.innerHTML = html;
        
    } catch (error) {
        console.error('Error:', error);
        container.innerHTML = '<p class="text-danger text-center">Error al cargar evidencias</p>';
    }
}

async function eliminarEvidenciaOrden(evidenciaId) {
    if (!confirm('¿Eliminar esta evidencia?')) return;
    
    try {
        const response = await fetch(`/api/compras/ordenes/${ordenActualId}/evidencias/${evidenciaId}`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error('Error al eliminar');
        
        mostrarAlerta('Evidencia eliminada', 'success');
        cargarEvidenciasOrden(ordenActualId);
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta('Error al eliminar evidencia', 'danger');
    }
}

function previsualizarEvidenciaOrden(input) {
    const preview = document.getElementById('previewEvidenciaOrden');
    const previewImg = document.getElementById('previewImgOrden');
    
    if (input.files && input.files[0]) {
        const file = input.files[0];
        
        if (file.type.startsWith('image/')) {
            const reader = new FileReader();
            reader.onload = function(e) {
                previewImg.src = e.target.result;
                preview.style.display = 'block';
            };
            reader.readAsDataURL(file);
        } else if (file.type === 'application/pdf') {
            // Icono PDF en SVG base64
            previewImg.src = 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI2NCIgaGVpZ2h0PSI2NCIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSIjZGMzNTQ1Ij48cGF0aCBkPSJNMTQgMkg2Yy0xLjEgMC0yIC45LTIgMnYxNmMwIDEuMS45IDIgMiAyaDEyYzEuMSAwIDItLjkgMi0yVjhsLTYtNnptLTEgN1YzLjVMMTguNSA5SDE0eiIvPjwvc3ZnPg==';
            preview.style.display = 'block';
        }
    }
}

// ============================================================================
// EVIDENCIAS - FACTURAS
// ============================================================================

async function subirEvidenciaFactura() {
    const fileInput = document.getElementById('inputEvidenciaFactura');
    if (!fileInput.files.length) {
        mostrarAlerta('Seleccione un archivo para subir', 'warning');
        return;
    }
    
    const formData = new FormData();
    formData.append('archivo', fileInput.files[0]);
    
    try {
        const response = await fetch(`/api/compras/facturas/${facturaActualId}/evidencias`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            },
            body: formData
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Error al subir evidencia');
        }
        
        mostrarAlerta('Evidencia subida exitosamente', 'success');
        fileInput.value = '';
        document.getElementById('previewEvidenciaFactura').style.display = 'none';
        cargarEvidenciasFactura(facturaActualId);
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta(error.message, 'danger');
    }
}

async function cargarEvidenciasFactura(facturaId) {
    const container = document.getElementById('listaEvidenciasFactura');
    if (!container) return;
    
    try {
        const response = await fetch(`/api/compras/facturas/${facturaId}/evidencias`, {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error('Error al cargar evidencias');
        
        const data = await response.json();
        
        if (!data.evidencias || data.evidencias.length === 0) {
            container.innerHTML = '<p class="text-muted text-center"><i class="fas fa-image"></i> No hay evidencias cargadas</p>';
            return;
        }
        
        const token = localStorage.getItem('token');
        let html = '<div class="row g-2">';
        data.evidencias.forEach((ev, index) => {
            const isPdf = ev.nombre.toLowerCase().endsWith('.pdf');
            const urlConToken = `${ev.url}&token=${token}`;
            html += `
                <div class="col-4 col-md-3">
                    <div class="position-relative" style="border: 1px solid #dee2e6; border-radius: 8px; overflow: hidden;">
                        ${isPdf ? 
                            `<div class="d-flex align-items-center justify-content-center bg-light" style="height: 100px; cursor: pointer;" onclick="verImagenGrande('${urlConToken}', '${ev.nombre}')">
                                <i class="fas fa-file-pdf fa-3x text-danger"></i>
                            </div>` :
                            `<img src="${urlConToken}" class="img-fluid" style="height: 100px; width: 100%; object-fit: cover; cursor: pointer;" 
                                onclick="verImagenGrande('${urlConToken}', '${ev.nombre}')">`
                        }
                        <button type="button" class="btn btn-sm btn-danger position-absolute" 
                            style="top: 2px; right: 2px; padding: 2px 6px; font-size: 10px;"
                            onclick="eliminarEvidenciaFactura(${index})">
                            <i class="fas fa-times"></i>
                        </button>
                        <small class="d-block text-center text-truncate px-1" style="font-size: 10px;">${ev.nombre}</small>
                    </div>
                </div>
            `;
        });
        html += '</div>';
        container.innerHTML = html;
        
    } catch (error) {
        console.error('Error:', error);
        container.innerHTML = '<p class="text-danger text-center">Error al cargar evidencias</p>';
    }
}

async function eliminarEvidenciaFactura(evidenciaId) {
    if (!confirm('¿Eliminar esta evidencia?')) return;
    
    try {
        const response = await fetch(`/api/compras/facturas/${facturaActualId}/evidencias/${evidenciaId}`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error('Error al eliminar');
        
        mostrarAlerta('Evidencia eliminada', 'success');
        cargarEvidenciasFactura(facturaActualId);
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta('Error al eliminar evidencia', 'danger');
    }
}

function previsualizarEvidenciaFactura(input) {
    const preview = document.getElementById('previewEvidenciaFactura');
    const previewImg = document.getElementById('previewImgFactura');
    
    if (input.files && input.files[0]) {
        const file = input.files[0];
        
        if (file.type.startsWith('image/')) {
            const reader = new FileReader();
            reader.onload = function(e) {
                previewImg.src = e.target.result;
                preview.style.display = 'block';
            };
            reader.readAsDataURL(file);
        } else if (file.type === 'application/pdf') {
            // Icono PDF en SVG base64
            previewImg.src = 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI2NCIgaGVpZ2h0PSI2NCIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSIjZGMzNTQ1Ij48cGF0aCBkPSJNMTQgMkg2Yy0xLjEgMC0yIC45LTIgMnYxNmMwIDEuMS45IDIgMiAyaDEyYzEuMSAwIDItLjkgMi0yVjhsLTYtNnptLTEgN1YzLjVMMTguNSA5SDE0eiIvPjwvc3ZnPg==';
            preview.style.display = 'block';
        }
    }
}

// ============================================================================
// VISOR DE IMAGEN
// ============================================================================

function verImagenGrande(url, nombre) {
    const isPdf = nombre.toLowerCase().endsWith('.pdf');
    
    const modalHTML = `
        <div class="modal fade" id="modalVerImagen" tabindex="-1">
            <div class="modal-dialog modal-xl modal-dialog-centered">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title"><i class="fas fa-image me-2"></i>${nombre}</h5>
                        <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body text-center p-0" style="background: #1a1a1a;">
                        ${isPdf ? 
                            `<iframe src="${url}" style="width: 100%; height: 70vh; border: none;"></iframe>` :
                            `<img src="${url}" class="img-fluid" style="max-height: 70vh;">`
                        }
                    </div>
                    <div class="modal-footer">
                        <a href="${url}" download="${nombre}" class="btn btn-success">
                            <i class="fas fa-download me-2"></i>Descargar
                        </a>
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cerrar</button>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    // Remover modal anterior si existe
    const existente = document.getElementById('modalVerImagen');
    if (existente) existente.remove();
    
    document.body.insertAdjacentHTML('beforeend', modalHTML);
    const modal = new bootstrap.Modal(document.getElementById('modalVerImagen'));
    modal.show();
    
    // Limpiar al cerrar
    document.getElementById('modalVerImagen').addEventListener('hidden.bs.modal', function() {
        this.remove();
    });
}

// ============================================================================
// VER DETALLE FACTURA (Con evidencias)
// ============================================================================

async function verDetalleFactura(id) {
    try {
        const response = await fetch(`/api/compras/facturas/${id}`, {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error('Error al cargar factura');
        
        const factura = await response.json();
        facturaActualId = id;
        
        let detallesHTML = '';
        let subtotal = 0;
        if (factura.detalles && factura.detalles.length > 0) {
            factura.detalles.forEach(d => {
                const cantidad = parseFloat(d.cantidad) || 0;
                const precioUnit = parseFloat(d.precio_unitario) || 0;
                const importe = cantidad * precioUnit;
                subtotal += importe;
                detallesHTML += `
                    <tr>
                        <td>${d.producto || 'Producto'}</td>
                        <td class="text-center">${cantidad}</td>
                        <td class="text-end">$${precioUnit.toLocaleString('es-MX', {minimumFractionDigits: 2})}</td>
                        <td class="text-end">$${importe.toLocaleString('es-MX', {minimumFractionDigits: 2})}</td>
                    </tr>
                `;
            });
        }
        
        const iva = subtotal * 0.16;
        const total = subtotal + iva;
        
        const content = `
            <div class="row mb-3">
                <div class="col-md-6">
                    <strong>Nº Factura:</strong> ${factura.numero_factura}<br>
                    <strong>Nº Orden:</strong> ${factura.numero_orden}<br>
                    <strong>Proveedor:</strong> ${factura.proveedor}
                </div>
                <div class="col-md-6 text-end">
                    <strong>Fecha:</strong> ${factura.fecha_factura}<br>
                    <strong>Estado:</strong> <span class="estado-badge estado-${factura.estado.toLowerCase()}">${factura.estado}</span><br>
                    <strong style="font-size: 1.2rem; color: #667eea;">Total: $${total.toLocaleString('es-MX', {minimumFractionDigits: 2})}</strong>
                </div>
            </div>
            <hr>
            <h6><i class="fas fa-list me-2"></i>Detalles:</h6>
            <div class="table-responsive">
                <table class="table table-sm">
                    <thead class="table-light">
                        <tr>
                            <th>Producto</th>
                            <th class="text-center">Cantidad</th>
                            <th class="text-end">Precio Unit.</th>
                            <th class="text-end">Importe</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${detallesHTML}
                        <tr class="table-light">
                            <td colspan="3" class="text-end"><strong>Subtotal:</strong></td>
                            <td class="text-end"><strong>$${subtotal.toLocaleString('es-MX', {minimumFractionDigits: 2})}</strong></td>
                        </tr>
                        <tr class="table-light">
                            <td colspan="3" class="text-end"><strong>IVA (16%):</strong></td>
                            <td class="text-end"><strong>$${iva.toLocaleString('es-MX', {minimumFractionDigits: 2})}</strong></td>
                        </tr>
                        <tr style="background-color: #e8f4f8;">
                            <td colspan="3" class="text-end"><strong>TOTAL:</strong></td>
                            <td class="text-end"><strong style="color: #667eea; font-size: 1.1rem;">$${total.toLocaleString('es-MX', {minimumFractionDigits: 2})}</strong></td>
                        </tr>
                    </tbody>
                </table>
            </div>
            ${factura.observaciones ? `<p><strong>Observaciones:</strong> ${factura.observaciones}</p>` : ''}
            
            <!-- Sección de Evidencias -->
            <hr>
            <div class="card border-0 bg-light">
                <div class="card-body">
                    <h6 class="mb-3"><i class="fas fa-camera me-2 text-primary"></i>Evidencias de Factura</h6>
                    <div class="row g-2 mb-3">
                        <div class="col-8">
                            <input type="file" class="form-control form-control-sm" id="inputEvidenciaFactura" 
                                accept="image/*,.pdf" onchange="previsualizarEvidenciaFactura(this)">
                        </div>
                        <div class="col-4">
                            <button class="btn btn-success btn-sm w-100" onclick="subirEvidenciaFactura()">
                                <i class="fas fa-upload me-1"></i>Subir
                            </button>
                        </div>
                    </div>
                    <div id="previewEvidenciaFactura" style="display: none;" class="mb-3 text-center">
                        <img id="previewImgFactura" src="" class="img-thumbnail" style="max-height: 100px;">
                    </div>
                    <div id="listaEvidenciasFactura">
                        <p class="text-muted text-center"><i class="fas fa-spinner fa-spin"></i> Cargando...</p>
                    </div>
                </div>
            </div>
        `;
        
        document.getElementById('detalleFacturaContent').innerHTML = content;
        cargarEvidenciasFactura(id);
        
        // Mostrar modal
        new bootstrap.Modal(document.getElementById('modalDetalleFactura')).show();
        
        // Si está en Borrador, agregar sección de recepción después de mostrar modal
        if (factura.estado === 'Borrador') {
            setTimeout(() => {
                agregarSeccionRecepcion(id, factura.detalles);
            }, 100);
        }
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta('Error al cargar factura', 'danger');
    }
}

// ============================================================================
// FUNCIONES PARA RECEPCIÓN DE PRODUCTOS EN FACTURAS
// ============================================================================

/**
 * Agregar sección de recepción al modal de factura
 */
function agregarSeccionRecepcion(facturaId, detalles) {
    try {
        const detalleFacturaContent = document.getElementById('detalleFacturaContent');
        if (!detalleFacturaContent) return;
        
        // Crear la sección de recepción como elemento
        const seccionRecepcion = document.createElement('div');
        seccionRecepcion.innerHTML = `
            <hr>
            <div class="card border-0 bg-warning bg-opacity-10">
                <div class="card-body">
                    <h6 class="mb-3"><i class="fas fa-check-circle me-2 text-warning"></i>Recepción de Productos</h6>
                    <p class="text-muted small mb-3">Marca cada producto como Recibido, Parcial o Pendiente antes de completar la factura.</p>
                    <div class="table-responsive">
                        <table class="table table-sm table-bordered">
                            <thead class="table-warning">
                                <tr>
                                    <th>Producto</th>
                                    <th class="text-center">Cantidad Esperada</th>
                                    <th class="text-center">Estado</th>
                                    <th>Observaciones</th>
                                </tr>
                            </thead>
                            <tbody id="tablaMarcacionRecepcion">
                                <tr><td colspan="4" class="text-center text-muted">Cargando...</td></tr>
                            </tbody>
                        </table>
                    </div>
                    <div class="mt-3 d-flex gap-2">
                        <button class="btn btn-warning btn-sm" onclick="validarRecepcionFactura(${facturaId})">
                            <i class="fas fa-check-double me-1"></i>Validar Recepción
                        </button>
                        <button class="btn btn-success btn-sm" onclick="completarFactura(${facturaId}, this)">
                            <i class="fas fa-check me-1"></i>Completar Factura
                        </button>
                    </div>
                    <div id="avisoRecepcion" style="display:none;" class="alert alert-danger mt-3 mb-0" role="alert"></div>
                </div>
            </div>
        `;
        
        // Buscar la sección de evidencias e insertar antes
        const seccionEvidencias = detalleFacturaContent.querySelector('.card.border-0.bg-light');
        if (seccionEvidencias) {
            seccionEvidencias.parentNode.insertBefore(seccionRecepcion, seccionEvidencias);
        } else {
            detalleFacturaContent.appendChild(seccionRecepcion);
        }
        
        // Cargar tabla
        cargarTablaRecepcionProductos(facturaId, detalles);
        
    } catch (error) {
        console.error('Error agregando sección de recepción:', error);
    }
}

/**
 * Carga la tabla de marcación de recepción de productos
 */
async function cargarTablaRecepcionProductos(facturaId, detalles) {
    try {
        const tbody = document.getElementById('tablaMarcacionRecepcion');
        if (!tbody) return;
        
        let html = '';
        
        for (const detalle of detalles) {
            const estadoActual = detalle.estado || 'Sin marcar';
            const badgeClass = estadoActual === 'Recibido' ? 'bg-success' : 
                              estadoActual === 'Parcial' ? 'bg-warning' : 
                              estadoActual === 'Pendiente' ? 'bg-danger' : 'bg-secondary';
            
            html += `
                <tr>
                    <td>
                        <strong>${detalle.producto || 'Producto sin nombre'}</strong>
                        <br><small class="text-muted">ID: ${detalle.producto_id}</small>
                    </td>
                    <td class="text-center">
                        <span class="badge bg-primary">${parseFloat(detalle.cantidad || 0).toFixed(2)}</span>
                    </td>
                    <td class="text-center">
                        <select class="form-select form-select-sm estado-recepcion" 
                                data-detalle-id="${detalle.id}" 
                                onchange="cambiarEstadoRecepcion(this, ${facturaId}, ${detalle.id})">
                            <option value="">-- Seleccionar --</option>
                            <option value="Recibido" ${estadoActual === 'Recibido' ? 'selected' : ''}>✓ Recibido</option>
                            <option value="Parcial" ${estadoActual === 'Parcial' ? 'selected' : ''}>⚠ Parcial</option>
                            <option value="Pendiente" ${estadoActual === 'Pendiente' ? 'selected' : ''}>✗ Pendiente</option>
                        </select>
                    </td>
                    <td>
                        <input type="text" class="form-control form-control-sm obs-recepcion" 
                               data-detalle-id="${detalle.id}"
                               placeholder="Agregar observación..." 
                               value="${detalle.observaciones || ''}"
                               maxlength="200">
                    </td>
                </tr>
            `;
        }
        
        tbody.innerHTML = html;
        
    } catch (error) {
        console.error('Error cargando tabla de recepción:', error);
    }
}

/**
 * Cambiar estado de recepción de un item
 */
async function cambiarEstadoRecepcion(selectElement, facturaId, detalleId) {
    try {
        const nuevoEstado = selectElement.value;
        
        if (!nuevoEstado) {
            selectElement.classList.remove('is-valid', 'is-invalid');
            return;
        }
        
        // Obtener observación del mismo row
        const obsInput = selectElement.closest('tr').querySelector('.obs-recepcion');
        const observacion = obsInput ? obsInput.value : '';
        
        // Enviar actualización al servidor
        const response = await fetch(`/api/compras/facturas/${facturaId}/detalles/${detalleId}/marcar-recepcion`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${localStorage.getItem('token')}`
            },
            body: JSON.stringify({
                estado: nuevoEstado,
                observaciones: observacion
            })
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Error al actualizar estado');
        }
        
        // Marcar como actualizado
        selectElement.classList.add('is-valid');
        selectElement.classList.remove('is-invalid');
        
        console.log(`✓ Item ${detalleId} marcado como ${nuevoEstado}`);
        
    } catch (error) {
        console.error('Error:', error);
        selectElement.classList.add('is-invalid');
        mostrarAlerta(error.message, 'danger');
    }
}

/**
 * Validar que todos los items estén marcados antes de completar
 */
async function validarRecepcionFactura(facturaId) {
    try {
        const response = await fetch(`/api/compras/facturas/${facturaId}/validar-recepcion`, {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) {
            throw new Error('Error al validar');
        }
        
        const data = await response.json();
        const avisoDiv = document.getElementById('avisoRecepcion');
        
        if (data.valida) {
            // Ocultar aviso si todo está bien
            avisoDiv.style.display = 'none';
            
            // Mostrar confirmación positiva
            const tablaRecepcion = document.getElementById('tablaMarcacionRecepcion');
            if (tablaRecepcion) {
                tablaRecepcion.closest('.card').classList.add('border-success', 'border-2');
            }
            
            mostrarAlerta(`✓ ${data.mensaje}`, 'success');
            
        } else {
            // Mostrar aviso de items sin marcar
            avisoDiv.style.display = 'block';
            avisoDiv.innerHTML = `
                <i class="fas fa-exclamation-triangle me-2"></i>
                <strong>${data.mensaje}</strong>
                <br>
                <small>Items sin marcar: ${data.detalles
                    .filter(d => d.estado === 'Sin marcar')
                    .map(d => d.producto)
                    .join(', ')}</small>
            `;
            
            mostrarAlerta('Por favor marca todos los items antes de completar', 'warning');
        }
        
    } catch (error) {
        console.error('Error:', error);
        mostrarAlerta('Error al validar recepción', 'danger');
    }
}

