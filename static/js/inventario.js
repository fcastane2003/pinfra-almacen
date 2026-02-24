/**

 * Módulo Inventario - Funciones del Frontend

 */



// === CONTROL DE PERMISOS POR ROL ===

function getRolUsuarioInventario() {

    try {

        const usuario = localStorage.getItem('usuario');

        if (usuario) {

            return JSON.parse(usuario).rol || 'Auxiliar';

        }

    } catch (e) {

        console.error('Error obteniendo rol:', e);

    }

    return 'Auxiliar';

}



// Roles que NO pueden ver acciones en inventario

const ROLES_SIN_ACCIONES_INVENTARIO = ['Supervisor de Intendencia', 'Auxiliar de Intendencia', 'Mantenimiento', 'Auxiliar'];



// Cargar productos cuando se carga la página

document.addEventListener('DOMContentLoaded', async () => {

    // Ocultar columna de acciones y botón nuevo si el rol no tiene permiso

    const rolActual = getRolUsuarioInventario();

    if (ROLES_SIN_ACCIONES_INVENTARIO.includes(rolActual)) {

        const colAcciones = document.querySelector('.col-acciones-inventario');

        if (colAcciones) colAcciones.style.display = 'none';

        

        // Ocultar botón Nuevo Producto

        const btnNuevo = document.querySelector('.btn-nuevo-producto');

        if (btnNuevo) btnNuevo.style.display = 'none';

    }

    

    await cargarCategorias();

    await cargarProductos();

    await cargarEstadisticas();

    configurarFormProducto();

    // Configurar búsqueda y filtros

    configurarBusqueda();

});



// Variables globales

let paginaActual = 1;

const porPagina = 10;

let productoEnEdicion = null;

let categoriasDisponibles = [];

let busquedaActual = "";


/**

 * Cargar categorías disponibles para el select

 */

async function cargarCategorias() {

    try {

        const response = await fetch('/api/inventario/categorias', {

            headers: {

                'Authorization': `Bearer ${localStorage.getItem('token')}`

            }

        });

        const resultado = await response.json();

        

        if (resultado.data) {

            categoriasDisponibles = resultado.data;

            const select = document.getElementById('productoCategoria');

            if (select) {

                select.innerHTML = '<option value="">Seleccione una categoría...</option>';

                resultado.data.forEach(cat => {

                    select.innerHTML += `<option value="${cat.id}">${cat.nombre}</option>`;

                });

            }

        }

    } catch (error) {

        console.error('Error cargando categorías:', error);

    }

}



/**

 * Cargar y mostrar lista de productos

 */

async function cargarProductos(pagina = 1, buscar = "", letra = "") {

    try {

        const resultado = await Inventario.getProductos(pagina, porPagina, buscar, letra);

        

        if (resultado.error) {

            mostrarError(resultado.error);

            return;

        }

        

        const tbody = document.querySelector('#productosTable tbody');

        if (!tbody) return;

        

        tbody.innerHTML = '';

        

        // Ordenar productos alfabéticamente por SKU (A-Z)

        const productosOrdenados = resultado.data.sort((a, b) => {

            const skuA = (a.sku || '').toUpperCase();

            const skuB = (b.sku || '').toUpperCase();

            return skuA.localeCompare(skuB);

        });

        

        // Verificar si el rol puede ver acciones

        const rolActual = getRolUsuarioInventario();

        const puedeVerAcciones = !ROLES_SIN_ACCIONES_INVENTARIO.includes(rolActual);

        

        productosOrdenados.forEach(producto => {

            const estadoEmoji = producto.stock_actual <= producto.stock_minimo ? 

                '⚠️' : 

                '✅';

            

            const descripcion = producto.descripcion ? producto.descripcion.substring(0, 50) + (producto.descripcion.length > 50 ? '...' : '') : '-';

            

            // Construir celda de acciones solo si el rol tiene permiso

            const celdaAcciones = puedeVerAcciones ? `

                    <td style="text-align: center; white-space: nowrap;">

                        <button class="btn btn-sm btn-link" type="button" title="Ver detalles" style="padding: 0; margin: 0 5px; font-size: 1.2em;" onclick="verProducto(${producto.id})">🔍</button>

                        <button class="btn btn-sm btn-link" type="button" title="Editar" style="padding: 0; margin: 0 5px; font-size: 1.2em;" onclick="editarProducto(${producto.id})">🖊</button>

                        <button class="btn btn-sm btn-link" type="button" title="Eliminar" style="padding: 0; margin: 0 5px; font-size: 1.2em; color: #dc3545;" onclick="eliminarProducto(${producto.id})">🗑</button>

                    </td>` : '';

            

            const fila = `

                <tr>

                    <td><strong style="font-size: 0.85rem;">${producto.sku}</strong></td>

                    <td>${producto.nombre}</td>

                    <td><small>${descripcion}</small></td>

                    <td>${producto.stock_actual}</td>

                    <td>${producto.stock_minimo}</td>

                    <td>${estadoEmoji}</td>

                    ${celdaAcciones}

                </tr>

            `;

            tbody.innerHTML += fila;

        });

        

        // Actualizar paginación

        actualizarPaginacion(resultado.pages, pagina);

        paginaActual = pagina;

        

    } catch (error) {

        console.error('Error cargando productos:', error);

        mostrarError('Error al cargar productos');

    }

}



/**

 * Cargar y mostrar estadísticas

 */

async function cargarEstadisticas() {

    try {

        const stats = await Inventario.getEstadisticas();

        

        if (stats.error) {

            console.error(stats.error);

            return;

        }

        

        // Actualizar tarjetas de estadísticas si existen

        const totalProductos = document.querySelector('[data-stat="total-productos"]');

        const stockBajo = document.querySelector('[data-stat="stock-bajo"]');

        const valorTotal = document.querySelector('[data-stat="valor-total"]');

        const totalCategorias = document.querySelector('[data-stat="total-categorias"]');

        

        if (totalProductos) totalProductos.textContent = stats.total_productos;

        if (stockBajo) stockBajo.textContent = stats.stock_bajo;

        if (valorTotal) valorTotal.textContent = '$' + stats.valor_total.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2});

        if (totalCategorias) totalCategorias.textContent = stats.total_categorias || 0;

        

    } catch (error) {

        console.error('Error cargando estadísticas:', error);

    }

}



/**

 * Ver detalles de un producto

 */

async function verProducto(id) {

    try {

        const producto = await Inventario.getProducto(id);

        

        if (producto.error) {

            mostrarError(producto.error);

            return;

        }

        

        alert(`

            ID: ${producto.id}

            Nombre: ${producto.nombre}

            Código: ${producto.codigo}

            Categoría: ${producto.categoria}

            Stock Actual: ${producto.stock_actual}

            Stock Mínimo: ${producto.stock_minimo}

            Precio: $${producto.costo_unitario}

        `);

    } catch (error) {

        console.error('Error:', error);

        mostrarError('Error al cargar detalles del producto');

    }

}



/**

 * Editar producto

 */

async function editarProducto(id) {

    const cantidad = prompt('Nueva cantidad en stock:');

    if (cantidad === null) return;

    

    try {

        const resultado = await Inventario.actualizarProducto(id, {

            stock_actual: parseInt(cantidad)

        });

        

        if (resultado.error) {

            mostrarError(resultado.error);

        } else {

            mostrarExito('Producto actualizado');

            cargarProductos(paginaActual, busquedaActual);

        }

    } catch (error) {

        console.error('Error:', error);

        mostrarError('Error al actualizar producto');

    }

}



/**

 * Eliminar producto

 */

async function eliminarProducto(id) {

    if (!confirm('¿Está seguro de que desea eliminar este producto?')) return;

    

    try {

        const resultado = await Inventario.eliminarProducto(id);

        

        if (resultado.error) {

            mostrarError(resultado.error);

        } else {

            mostrarExito('Producto eliminado');

            cargarProductos(paginaActual, busquedaActual);

        }

    } catch (error) {

        console.error('Error:', error);

        mostrarError('Error al eliminar producto');

    }

}



/**

 * Actualizar paginación

 */

function actualizarPaginacion(totalPages, paginaActual) {

    const paginacionDiv = document.querySelector('[data-paginacion]');

    if (!paginacionDiv) return;

    

    let html = '';

    

    if (paginaActual > 1) {

        html += `<button class="btn btn-sm btn-outline-primary" onclick="cargarProductos(${paginaActual - 1}, '${busquedaActual}')">← Anterior</button>`;

    }

    

    for (let i = 1; i <= totalPages; i++) {

        if (i === paginaActual) {

            html += `<button class="btn btn-sm btn-primary">${i}</button>`;

        } else {

            html += `<button class="btn btn-sm btn-outline-primary" onclick="cargarProductos(${i}, '${busquedaActual}')">${i}</button>`;

        }

    }

    

    if (paginaActual < totalPages) {

        html += `<button class="btn btn-sm btn-outline-primary" onclick="cargarProductos(${paginaActual + 1}, '${busquedaActual}')">Siguiente →</button>`;

    }

    

    paginacionDiv.innerHTML = html;

}



/**

 * Mostrar mensaje de éxito

 */

function mostrarExito(mensaje) {

    const alertDiv = document.createElement('div');

    alertDiv.className = 'alert alert-success alert-dismissible fade show position-fixed';

    alertDiv.style.cssText = 'top: 20px; right: 20px; z-index: 9999;';

    alertDiv.innerHTML = `

        ${mensaje}

        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>

    `;

    document.body.appendChild(alertDiv);

    

    setTimeout(() => alertDiv.remove(), 4000);

}



/**

 * Mostrar mensaje de error

 */

function mostrarError(mensaje) {

    const alertDiv = document.createElement('div');

    alertDiv.className = 'alert alert-danger alert-dismissible fade show position-fixed';

    alertDiv.style.cssText = 'top: 20px; right: 20px; z-index: 9999;';

    alertDiv.innerHTML = `

        ${mensaje}

        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>

    `;

    document.body.appendChild(alertDiv);

    

    setTimeout(() => alertDiv.remove(), 4000);

}



/**

 * Configurar eventos del formulario de producto

 */

function configurarFormProducto() {

    const form = document.getElementById('formProducto');

    if (form) {

        form.addEventListener('submit', guardarProducto);

    }

}



/**

 * Generar SKU automáticamente

 */

async function generarSKU() {

    try {

        const resultado = await Inventario.getProductos(1, 1);

        const productos = resultado.data || [];

        const totalProductos = resultado.total || 0;

        const nuevoNumero = (totalProductos + 1).toString().padStart(3, '0');

        const nuevoSKU = `PROD-${nuevoNumero}`;

        document.getElementById('productoSKU').value = nuevoSKU;

    } catch (error) {

        console.error('Error generando SKU:', error);

        mostrarError('Error al generar SKU');

    }

}



/**

 * Abrir modal para nuevo producto

 */

function abrirModalNuevoProducto() {

    productoEnEdicion = null;

    document.getElementById('formProducto').reset();

    document.getElementById('productoId').value = '';

    document.getElementById('modalProductoTitulo').textContent = 'Nuevo Producto';

    generarSKU();  // Generar SKU automáticamente

}



/**

 * Guardar producto (crear o editar)

 */

async function guardarProducto(event) {

    event.preventDefault();

    

    const id = document.getElementById('productoId').value;

    const categoriaSelect = document.getElementById('productoCategoria');

    const categoriaId = categoriaSelect.value ? parseInt(categoriaSelect.value) : null;

    

    const datos = {

        nombre: document.getElementById('productoNombre').value,

        sku: document.getElementById('productoSKU').value,

        descripcion: document.getElementById('productoDescripcion').value,

        categoria_id: categoriaId,

        stock_actual: parseInt(document.getElementById('productoStockActual').value),

        stock_minimo: parseInt(document.getElementById('productoStockMinimo').value),

        costo_unitario: parseFloat(document.getElementById('productoPrecio').value),

        activo: document.getElementById('productoActivo').value === 'true'

    };

    

    try {

        let resultado;

        

        if (id) {

            // Editar

            resultado = await Inventario.actualizarProducto(id, datos);

        } else {

            // Crear

            resultado = await Inventario.crearProducto(datos);

        }

        

        if (resultado.error) {

            mostrarError(resultado.error);

        } else {

            mostrarExito(id ? 'Producto actualizado exitosamente' : 'Producto creado exitosamente');
            bootstrap.Modal.getInstance(document.getElementById('modalProducto')).hide();

            await cargarProductos(1, busquedaActual);

            await cargarEstadisticas();

        }

    } catch (error) {

        console.error('Error guardando producto:', error);

        mostrarError('Error al guardar el producto');

    }

}



/**

 * Editar producto

 */

async function editarProducto(id) {

    try {

        const producto = await Inventario.getProducto(id);

        

        if (producto.error) {

            mostrarError(producto.error);

            return;

        }

        

        document.getElementById('productoId').value = producto.id;

        document.getElementById('productoNombre').value = producto.nombre;

        document.getElementById('productoSKU').value = producto.sku;

        document.getElementById('productoDescripcion').value = producto.descripcion || '';

        document.getElementById('productoStockActual').value = producto.stock_actual;

        document.getElementById('productoStockMinimo').value = producto.stock_minimo;

        document.getElementById('productoPrecio').value = producto.costo_unitario;

        document.getElementById('productoActivo').value = producto.activo ? 'true' : 'false';

        

        // Seleccionar la categoría correcta en el select

        const categoriaSelect = document.getElementById('productoCategoria');

        if (producto.categoria_id) {

            categoriaSelect.value = producto.categoria_id;

        } else if (producto.categoria) {

            // Buscar la categoría por nombre si no hay categoria_id

            const catEncontrada = categoriasDisponibles.find(c => c.nombre === producto.categoria);

            if (catEncontrada) {

                categoriaSelect.value = catEncontrada.id;

            } else {

                categoriaSelect.value = '';

            }

        } else {

            categoriaSelect.value = '';

        }

        

        document.getElementById('modalProductoTitulo').textContent = 'Editar Producto';

        

        const modal = new bootstrap.Modal(document.getElementById('modalProducto'));

        modal.show();

        

    } catch (error) {

        console.error('Error editando producto:', error);

        mostrarError('Error al cargar el producto');

    }

}



/**

 * Eliminar producto

 */

async function eliminarProducto(id) {

    if (!confirm('¿Estás seguro de que deseas eliminar este producto?')) {

        return;

    }

    

    try {

        const resultado = await Inventario.eliminarProducto(id);

        

        if (resultado.error) {

            mostrarError(resultado.error);

        } else {

            mostrarExito('Producto eliminado exitosamente');
            await cargarProductos(1, busquedaActual);

            await cargarEstadisticas();

        }

    } catch (error) {

        console.error('Error eliminando producto:', error);

        mostrarError('Error al eliminar el producto');

    }

}



/**

 * Ver detalles completos del producto

 */

async function verProducto(id) {

    try {

        const producto = await Inventario.getProducto(id);

        

        if (producto.error) {

            mostrarError(producto.error);

            return;

        }

        

        // Crear contenido con pestañas

        const contenido = `

            <ul class="nav nav-tabs mb-3" id="detallesTabs" role="tablist">

                <li class="nav-item" role="presentation">

                    <button class="nav-link active" id="tab-info" data-bs-toggle="tab" data-bs-target="#info" type="button" role="tab">

                        <i class="fas fa-info-circle me-2"></i>Información General

                    </button>

                </li>

                <li class="nav-item" role="presentation">

                    <button class="nav-link" id="tab-trazabilidad" data-bs-toggle="tab" data-bs-target="#trazabilidad" type="button" role="tab">

                        <i class="fas fa-history me-2"></i>Trazabilidad

                    </button>

                </li>

            </ul>

            

            <div class="tab-content" id="detallesTabContent">

                <!-- TAB 1: INFORMACIÓN GENERAL -->

                <div class="tab-pane fade show active" id="info" role="tabpanel">

                    <div class="row mb-3">

                        <div class="col-md-6">

                            <strong>Nombre:</strong>

                            <p>${producto.nombre}</p>

                        </div>

                        <div class="col-md-6">

                            <strong>Código:</strong>

                            <p>${producto.sku || '-'}</p>

                        </div>

                    </div>

                    <div class="row mb-3">

                        <div class="col-md-6">

                            <strong>Categoría:</strong>

                            <p>${producto.categoria || '-'}</p>

                        </div>

                        <div class="col-md-6">

                            <strong>Estado:</strong>

                            <p>${producto.activo ? '<span class="badge bg-success">Activo</span>' : '<span class="badge bg-danger">Inactivo</span>'}</p>

                        </div>

                    </div>

                    <div class="row mb-3">

                        <div class="col-md-4">

                            <strong>Stock Actual:</strong>

                            <p class="text-primary" style="font-size: 1.2rem;">${producto.stock_actual}</p>

                        </div>

                        <div class="col-md-4">

                            <strong>Stock Mínimo:</strong>

                            <p>${producto.stock_minimo}</p>

                        </div>

                        <div class="col-md-4">

                            <strong>Precio Unitario:</strong>

                            <p>$${producto.costo_unitario.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}</p>

                        </div>

                    </div>

                    <div class="row mb-3">

                        <div class="col-12">

                            <strong>Valor Total en Inventario:</strong>

                            <p class="text-success" style="font-size: 1.2rem;">$${(producto.stock_actual * producto.costo_unitario).toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}</p>

                        </div>

                    </div>

                </div>

                

                <!-- TAB 2: TRAZABILIDAD -->

                <div class="tab-pane fade" id="trazabilidad" role="tabpanel">

                    <div id="trazabilidadCargando" class="text-center py-4">

                        <span class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>

                        Cargando trazabilidad...

                    </div>

                    <div id="trazabilidadContenido" style="display: none;"></div>

                </div>

            </div>

        `;

        

        document.getElementById('detallesContenido').innerHTML = contenido;

        const modal = new bootstrap.Modal(document.getElementById('modalDetalles'));

        modal.show();

        

        // Agregar evento para cargar trazabilidad cuando se hace clic en la pestaña

        const tabTrazabilidad = document.getElementById('tab-trazabilidad');

        if (tabTrazabilidad) {

            // Remover listeners anteriores para evitar múltiples eventos

            const newTab = tabTrazabilidad.cloneNode(true);

            tabTrazabilidad.parentNode.replaceChild(newTab, tabTrazabilidad);

            

            // Agregar el nuevo listener

            newTab.addEventListener('click', () => cargarTrazabilidadProducto(id));

        }

        

    } catch (error) {

        console.error('Error viendo producto:', error);

        mostrarError('Error al cargar los detalles');

    }

}



/**

 * Cargar trazabilidad del producto

 */

async function cargarTrazabilidadProducto(productoId) {

    try {

        const token = localStorage.getItem('token');

        const response = await fetch(`/api/inventario/productos/${productoId}/trazabilidad`, {

            method: 'GET',

            headers: {

                'Authorization': `Bearer ${token}`,

                'Content-Type': 'application/json'

            }

        });

        

        const data = await response.json();

        

        if (!response.ok) {

            throw new Error(data.error || 'Error al cargar trazabilidad');

        }

        

        const trazabilidadContenido = document.getElementById('trazabilidadContenido');

        const trazabilidadCargando = document.getElementById('trazabilidadCargando');

        

        if (data.trazabilidad.length === 0) {

            trazabilidadContenido.innerHTML = `

                <div class="alert alert-info" role="alert">

                    <i class="fas fa-info-circle me-2"></i>

                    Este producto aún no ha sido entregado en ninguna requisición.

                </div>

            `;

        } else {

            let html = `

                <div class="row mb-3">

                    <div class="col-12">

                        <h6 class="text-primary">

                            <i class="fas fa-box-open me-2"></i>Total Entregado: <strong>${data.total_entregado.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})} unidades</strong>

                        </h6>

                        <small class="text-muted">En ${data.cantidad_requisiciones} requisición(es)</small>

                    </div>

                </div>

                

                <div class="table-responsive">

                    <table class="table table-sm table-hover" style="border: 1px solid #dee2e6; border-radius: 4px;">

                        <thead style="background-color: #f8f9fa; border-bottom: 2px solid #dee2e6;">

                            <tr>

                                <th style="padding: 10px; width: 15%;">Requisición</th>

                                <th style="padding: 10px; width: 20%;">Fecha</th>

                                <th style="padding: 10px; width: 15%; text-align: right;">Solicitado</th>

                                <th style="padding: 10px; width: 15%; text-align: right;">Entregado</th>

                                <th style="padding: 10px; width: 15%;">Estado</th>

                            </tr>

                        </thead>

                        <tbody>

            `;

            

            data.trazabilidad.forEach(req => {

                const estadoBadge = req.estado === 'ENTREGADA' || req.estado === 'Entregada' 

                    ? '<span class="badge bg-success">Entregada</span>'

                    : '<span class="badge bg-warning text-dark">Completada</span>';

                    

                html += `

                    <tr style="border-bottom: 1px solid #dee2e6;">

                        <td style="padding: 10px;">

                            <a href="/requisiciones?id=${req.requisicion_id}" 

                               style="color: #0066CC; text-decoration: none; font-weight: bold; cursor: pointer;"

                               class="requisicion-link"

                               onclick="irARequisicion(${req.requisicion_id}); return false;">

                                ${req.numero_requisicion}

                                <i class="fas fa-external-link-alt" style="font-size: 0.85rem; margin-left: 5px;"></i>

                            </a>

                        </td>

                        <td style="padding: 10px;">${new Date(req.fecha).toLocaleDateString('es-MX')}</td>

                        <td style="padding: 10px; text-align: right;">${req.cantidad_solicitada.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}</td>

                        <td style="padding: 10px; text-align: right; font-weight: bold; color: #0066CC;">${req.cantidad_entregada.toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}</td>

                        <td style="padding: 10px;">${estadoBadge}</td>

                    </tr>

                `;

            });

            

            html += `

                        </tbody>

                    </table>

                </div>

            `;

            

            trazabilidadContenido.innerHTML = html;

        }

        

        trazabilidadCargando.style.display = 'none';

        trazabilidadContenido.style.display = 'block';

        

    } catch (error) {

        console.error('Error cargando trazabilidad:', error);

        const trazabilidadCargando = document.getElementById('trazabilidadCargando');

        const trazabilidadContenido = document.getElementById('trazabilidadContenido');

        

        trazabilidadCargando.style.display = 'none';

        trazabilidadContenido.innerHTML = `

            <div class="alert alert-danger" role="alert">

                <i class="fas fa-exclamation-circle me-2"></i>

                Error al cargar la trazabilidad: ${error.message}

            </div>

        `;

        trazabilidadContenido.style.display = 'block';

    }

}


/**

 * Abrir requisición específica directamente desde trazabilidad

 */

async function irARequisicion(requisicionId) {

    try {

        // Cerrar el modal de detalles del producto

        const modalProducto = document.getElementById('detallesProductoModal');

        if (modalProducto) {

            const bsModalProducto = bootstrap.Modal.getInstance(modalProducto);

            if (bsModalProducto) {

                bsModalProducto.hide();

            }

        }

        

        // Esperar a que se cierre el modal anterior

        setTimeout(async () => {

            // Obtener los detalles de la requisición

            const token = localStorage.getItem('token');

            const response = await fetch(`/api/requisiciones/requisiciones/${requisicionId}`, {

                method: 'GET',

                headers: {

                    'Authorization': `Bearer ${token}`,

                    'Content-Type': 'application/json'

                }

            });

            

            if (!response.ok) {

                mostrarError('No se pudieron cargar los detalles de la requisición');

                return;

            }

            

            const requisicion = await response.json();

            

            // Mostrar los detalles en un modal flotante

            mostrarDetallesRequisicionDesdeTrazabilidad(requisicion);

            

        }, 300);

        

    } catch (error) {

        console.error('Error al abrir requisición:', error);

        mostrarError('Error al cargar la requisición');

    }

}


/**

 * Mostrar detalles completos de la requisición en un modal desde trazabilidad

 */

function mostrarDetallesRequisicionDesdeTrazabilidad(requisicion) {

    // Construir tabla de productos

    let tablaProductos = `

        <table class="table table-sm table-bordered">

            <thead style="background-color: #f8f9fa;">

                <tr>

                    <th style="width: 5%;">#</th>

                    <th>Producto</th>

                    <th style="width: 15%; text-align: center;">Cantidad</th>

                    <th>Descripción</th>

                </tr>

            </thead>

            <tbody>

    `;

    

    if (requisicion.detalles && requisicion.detalles.length > 0) {

        requisicion.detalles.forEach((detalle, index) => {

            tablaProductos += `

                <tr>

                    <td style="text-align: center;">${index + 1}</td>

                    <td><strong>${detalle.producto}</strong></td>

                    <td style="text-align: center;">${detalle.cantidad_solicitada}</td>

                    <td>${detalle.descripcion || '-'}</td>

                </tr>

            `;

        });

    } else {

        tablaProductos += '<tr><td colspan="4" class="text-center text-muted">Sin detalles de productos</td></tr>';

    }

    

    tablaProductos += `

            </tbody>

        </table>

    `;

    

    // Determinar badge de estado

    let estadoBadge = 'bg-secondary';

    if (requisicion.estado === 'Entregada') {

        estadoBadge = 'bg-success';

    } else if (requisicion.estado === 'Completada') {

        estadoBadge = 'bg-info';

    } else if (requisicion.estado === 'Rechazada') {

        estadoBadge = 'bg-danger';

    } else if (requisicion.estado === 'Pendiente' || requisicion.estado === 'Borrador') {

        estadoBadge = 'bg-warning text-dark';

    } else if (requisicion.estado === 'Aprobada' || requisicion.estado === 'Validada') {

        estadoBadge = 'bg-primary';

    }

    

    // Crear modal con detalles completos

    let html = `

        <div class="modal fade" id="modalRequisicionDesdeTrazabilidad" tabindex="-1">

            <div class="modal-dialog modal-lg">

                <div class="modal-content">

                    <div class="modal-header" style="background-color: #003366; color: white; border-bottom: 3px solid #0066CC;">

                        <div>

                            <h5 class="modal-title mb-1">

                                <i class="fas fa-file-contract me-2"></i>Detalles de Requisición

                            </h5>

                            <small style="color: #ccc; font-size: 0.9rem;">Requisición: <strong>${requisicion.numero}</strong></small>

                        </div>

                        <button type="button" class="btn-close btn-close-white" data-bs-dismiss="modal"></button>

                    </div>

                    <div class="modal-body">

                        <div class="row mb-4">

                            <div class="col-md-6">

                                <p><strong><i class="fas fa-hash me-2" style="color: #003366;"></i>ID:</strong> ${requisicion.id}</p>

                                <p><strong><i class="fas fa-barcode me-2" style="color: #003366;"></i>Folio:</strong> ${requisicion.numero}</p>

                                <p><strong><i class="fas fa-calendar me-2" style="color: #003366;"></i>Fecha:</strong> ${requisicion.fecha || '-'}</p>

                            </div>

                            <div class="col-md-6">

                                <p><strong><i class="fas fa-user me-2" style="color: #003366;"></i>Solicitante:</strong> ${requisicion.usuario || '-'}</p>

                                <p><strong><i class="fas fa-check-circle me-2" style="color: #003366;"></i>Estado:</strong> 

                                    <span class="badge ${estadoBadge}" style="font-size: 0.9rem;">

                                        ${requisicion.estado}

                                    </span>

                                </p>

                            </div>

                        </div>

                        <hr>

                        <h6 style="color: #003366; font-weight: bold; margin-bottom: 15px;">

                            <i class="fas fa-boxes me-2"></i>Detalles de Productos:

                        </h6>

                        ${tablaProductos}

                    </div>

                    <div class="modal-footer" style="background-color: #f8f9fa; border-top: 1px solid #dee2e6;">

                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">

                            <i class="fas fa-times me-2"></i>Cerrar

                        </button>

                    </div>

                </div>

            </div>

        </div>

    `;

    

    // Remover modal anterior si existe

    const existente = document.getElementById('modalRequisicionDesdeTrazabilidad');

    if (existente) {

        existente.remove();

    }

    

    // Agregar el nuevo modal al DOM

    document.body.insertAdjacentHTML('beforeend', html);

    

    // Mostrar el modal

    const modal = new bootstrap.Modal(document.getElementById('modalRequisicionDesdeTrazabilidad'));

    modal.show();

}


/**

 * Configurar búsqueda rápida

 */

function configurarBusqueda() {

    // Evento para campo de búsqueda

    const campoBusqueda = document.getElementById('campoBusqueda');

    if (campoBusqueda) {

        campoBusqueda.addEventListener('input', (e) => {

            busquedaActual = e.target.value.trim();

            paginaActual = 1;

            cargarProductos(paginaActual, busquedaActual);

        });

    }

    

    // Evento para botón de limpiar búsqueda

    const btnLimpiar = document.getElementById('btnLimpiarBusqueda');

    if (btnLimpiar) {

        btnLimpiar.addEventListener('click', () => {

            busquedaActual = "";

            paginaActual = 1;

            if (campoBusqueda) campoBusqueda.value = "";

            cargarProductos(paginaActual, busquedaActual);

        });

    }

}


