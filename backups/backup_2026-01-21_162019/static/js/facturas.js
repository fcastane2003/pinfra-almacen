/**
 * Módulo Facturas - Funciones del Frontend
 */

document.addEventListener('DOMContentLoaded', async () => {
    await cargarFacturas();
    await cargarProveedoresFactura();
    configurarFormFactura();
});

let paginaActualFacturas = 1;
const porPaginaFacturas = 10;

/**
 * Cargar lista de facturas
 */
async function cargarFacturas(pagina = 1) {
    try {
        const resultado = await Facturas.getFacturas(pagina, porPaginaFacturas);
        
        if (resultado.error) {
            mostrarError(resultado.error);
            return;
        }
        
        const tbody = document.querySelector('#facturasTable tbody');
        if (!tbody) return;
        
        tbody.innerHTML = '';
        
        resultado.data.forEach(factura => {
            const badge = {
                'Recibida': 'bg-success',
                'Parcial': 'bg-warning',
                'Vencida': 'bg-danger'
            }[factura.estado] || 'bg-secondary';
            
            const fila = `
                <tr>
                    <td>${factura.id}</td>
                    <td>${factura.numero_factura}</td>
                    <td>${factura.proveedor || '-'}</td>
                    <td>${factura.fecha}</td>
                    <td>$${parseFloat(factura.total).toLocaleString('es-MX', {minimumFractionDigits: 2, maximumFractionDigits: 2})}</td>
                    <td><span class="badge ${badge}">${factura.estado}</span></td>
                    <td>
                        <button type="button" class="btn btn-sm btn-info" onclick="verFactura(${factura.id})">Ver</button>
                        <button type="button" class="btn btn-sm btn-danger" onclick="eliminarFactura(${factura.id})">Eliminar</button>
                    </td>
                </tr>
            `;
            tbody.innerHTML += fila;
        });
        
        paginaActualFacturas = pagina;
    } catch (error) {
        console.error('Error:', error);
        mostrarError('Error al cargar facturas');
    }
}

/**
 * Cargar proveedores para el dropdown
 */
async function cargarProveedoresFactura() {
    try {
        const proveedores = await Compras.getProveedores(1, 100);
        if (proveedores.data) {
            const select = document.getElementById('facturaProveedor');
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
 * Configurar listeners del formulario
 */
function configurarFormFactura() {
    const form = document.getElementById('formFactura');
    if (form) {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            guardarFactura();
        });
    }
}

/**
 * Abrir modal para nueva factura
 */
function abrirModalNuevaFactura() {
    document.getElementById('formFactura').reset();
    document.getElementById('facturaFecha').valueAsDate = new Date();
    document.getElementById('facturaTotal').value = '0.00';
}

/**
 * Guardar factura (crear)
 */
async function guardarFactura() {
    try {
        const numeroSerie = document.getElementById('facturaNúmeroSerie').value;
        const numeroManual = document.getElementById('facturaNumeroManual').value;
        const proveedorId = document.getElementById('facturaProveedor').value;
        const fecha = document.getElementById('facturaFecha').value;
        const total = document.getElementById('facturaTotal').value;
        const observaciones = document.getElementById('facturaObservaciones').value;
        
        if (!proveedorId) {
            mostrarError('Debe seleccionar un proveedor');
            return;
        }
        
        const datos = {
            numero_serie: numeroSerie,
            numero_manual: numeroManual,
            proveedor_id: parseInt(proveedorId),
            fecha_recepcion: fecha,
            total: parseFloat(total),
            observaciones: observaciones,
            detalles: [],
            usuario_id: 1
        };
        
        const resultado = await Facturas.crearFactura(datos);
        
        if (resultado.error) {
            mostrarError(resultado.error);
        } else {
            mostrarExito('Factura creada correctamente');
            const modal = bootstrap.Modal.getInstance(document.getElementById('modalFactura'));
            modal.hide();
            await cargarFacturas();
        }
    } catch (error) {
        console.error('Error guardando factura:', error);
        mostrarError('Error al guardar factura');
    }
}

/**
 * Ver detalles de factura
 */
async function verFactura(id) {
    try {
        const factura = await Facturas.getFactura(id);
        if (factura.error) {
            mostrarError(factura.error);
            return;
        }
        
        alert(`Factura #${factura.numero_factura}\nProveedor: ${factura.proveedor}\nFecha: ${factura.fecha_factura}\nTotal: $${factura.total}`);
    } catch (error) {
        console.error('Error:', error);
        mostrarError('Error al obtener factura');
    }
}

/**
 * Eliminar factura
 */
async function eliminarFactura(id) {
    if (!confirm('¿Estás seguro de que deseas eliminar esta factura?')) {
        return;
    }
    
    try {
        const resultado = await Facturas.eliminarFactura(id);
        
        if (resultado.error) {
            mostrarError(resultado.error);
        } else {
            mostrarExito('Factura eliminada correctamente');
            await cargarFacturas();
        }
    } catch (error) {
        console.error('Error:', error);
        mostrarError('Error al eliminar factura');
    }
}

/**
 * Mostrar error con toast
 */
function mostrarError(mensaje) {
    const toastHTML = `
        <div class="toast align-items-center text-white bg-danger border-0" role="alert">
            <div class="d-flex">
                <div class="toast-body">
                    ${mensaje}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        </div>
    `;
    
    const container = document.getElementById('toastContainer');
    const toastEl = document.createElement('div');
    toastEl.innerHTML = toastHTML;
    container.appendChild(toastEl);
    
    const toast = new bootstrap.Toast(toastEl.querySelector('.toast'));
    toast.show();
}

/**
 * Mostrar éxito con toast
 */
function mostrarExito(mensaje) {
    const toastHTML = `
        <div class="toast align-items-center text-white bg-success border-0" role="alert">
            <div class="d-flex">
                <div class="toast-body">
                    ${mensaje}
                </div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        </div>
    `;
    
    const container = document.getElementById('toastContainer');
    const toastEl = document.createElement('div');
    toastEl.innerHTML = toastHTML;
    container.appendChild(toastEl);
    
    const toast = new bootstrap.Toast(toastEl.querySelector('.toast'));
    toast.show();
}
