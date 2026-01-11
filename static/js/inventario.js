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
});

// Variables globales
let paginaActual = 1;
const porPagina = 10;
let productoEnEdicion = null;
let categoriasDisponibles = [];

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
async function cargarProductos(pagina = 1) {
    try {
        const resultado = await Inventario.getProductos(pagina, porPagina);
        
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
            cargarProductos(paginaActual);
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
            cargarProductos(paginaActual);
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
        html += `<button class="btn btn-sm btn-outline-primary" onclick="cargarProductos(${paginaActual - 1})">← Anterior</button>`;
    }
    
    for (let i = 1; i <= totalPages; i++) {
        if (i === paginaActual) {
            html += `<button class="btn btn-sm btn-primary">${i}</button>`;
        } else {
            html += `<button class="btn btn-sm btn-outline-primary" onclick="cargarProductos(${i})">${i}</button>`;
        }
    }
    
    if (paginaActual < totalPages) {
        html += `<button class="btn btn-sm btn-outline-primary" onclick="cargarProductos(${paginaActual + 1})">Siguiente →</button>`;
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
            await cargarProductos();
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
            await cargarProductos();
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
        
        const contenido = `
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
        `;
        
        document.getElementById('detallesContenido').innerHTML = contenido;
        const modal = new bootstrap.Modal(document.getElementById('modalDetalles'));
        modal.show();
        
    } catch (error) {
        console.error('Error viendo producto:', error);
        mostrarError('Error al cargar los detalles');
    }
}
