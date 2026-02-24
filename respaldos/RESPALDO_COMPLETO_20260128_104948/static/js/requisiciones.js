/**

 * Módulo Requisiciones - Funciones del Frontend

 */



/**

 * Navegar a la página de nueva requisición con token

 */

function irANuevaRequisicion(event) {

    event.preventDefault();

    const token = localStorage.getItem('token');

    if (token) {

        window.location.href = `/requisiciones/nueva?token=${token}`;

    } else {

        mostrarError('Sesión expirada. Por favor inicie sesión nuevamente.');

        window.location.href = '/login';

    }

}



document.addEventListener('DOMContentLoaded', async () => {

    await cargarRequisiciones();

    await cargarEstadisticas();

    await cargarUsuarios();

    await cargarTurnos();

    await cargarProductos();

    configurarFormRequisicion();

    
    // === Configurar búsqueda ===

    configurarBusquedaRequisiciones();

});



let paginaActual = 1;

const porPagina = 10;

let requisicionEnEdicion = null;



/**

 * Cargar lista de requisiciones

 */

async function cargarRequisiciones(pagina = 1) {

    try {

        const resultado = await Requisiciones.getRequisiciones(pagina, porPagina);

        if (resultado.error) {

            mostrarError(resultado.error);

            return;

        }

        const tbody = document.querySelector('#requisicionesTable tbody');

        if (!tbody) return;

        tbody.innerHTML = '';

        // Obtener rol e ID del usuario para mostrar/ocultar acciones

        const rolUsuario = getRolUsuario ? getRolUsuario() : 'Auxiliar';

        const rolesLimitados = ['Auxiliar de Intendencia', 'Mantenimiento', 'Auxiliar'];

        const esRolLimitado = rolesLimitados.includes(rolUsuario);

        

        // === CONTROL DE PERMISOS POR ROL ===

        // Solo Coordinador puede aprobar/rechazar

        const puedeAprobarRechazar = (rolUsuario === 'Coordinador' || rolUsuario === 'Administrador');

        // Solo Almacén puede marcar como Entregada

        const puedeEntregarProductos = (rolUsuario === 'Almacén' || rolUsuario === 'Administrador');

        // Solo Admin puede eliminar (Supervisor NO puede)

        const puedeEliminar = (rolUsuario === 'Administrador');

        // Supervisor puede ver y editar, pero NO cambiar estado ni eliminar

        const esSupervisor = (rolUsuario === 'Supervisor de Intendencia');

        // Obtener ID del usuario actual

        let usuarioActualId = null;

        try {

            const usuarioStr = localStorage.getItem('usuario');

            if (usuarioStr) {

                const usuario = JSON.parse(usuarioStr);

                usuarioActualId = usuario.id;

            }

        } catch(e) { console.error('Error obteniendo usuario:', e); }

        resultado.data.forEach(req => {

            const estadoEmoji = {

                'Pendiente': '⏳ Pendiente',

                'Aprobado': '✅ Aprobado',

                'Rechazado': '⛔ Rechazado'

            }[req.estado] || req.estado;

            // Verificar si la requisición pertenece al usuario actual

            const esSuRequisicion = req.usuario_id === usuarioActualId;

            // Construir botones de acción según permisos

            let botonesAccion = '';

            

            // Ver detalles y Editar según permisos

            // Roles limitados (Auxiliar de Intendencia, Mantenimiento, Auxiliar) SOLO pueden ver detalles

            if (esRolLimitado) {

                // Roles limitados: SOLO ver detalles, sin editar

                botonesAccion += `

                    <button class="btn btn-sm btn-link" type="button" title="Ver detalles" style="padding: 0; margin: 0 3px; font-size: 1.2em;" onclick="verRequisicion(${req.id})">🔍</button>

                `;

            } else if (esSupervisor || !esRolLimitado) {

                // Supervisor y otros roles: ver detalles + editar

                botonesAccion += `

                    <button class="btn btn-sm btn-link" type="button" title="Ver detalles" style="padding: 0; margin: 0 3px; font-size: 1.2em;" onclick="verRequisicion(${req.id})">🔍</button>

                    <button class="btn btn-sm btn-link" type="button" title="Editar" style="padding: 0; margin: 0 3px; font-size: 1.2em;" onclick="editarRequisicion(${req.id})">🖊</button>

                `;

            }

            

            // Aprobar/Rechazar: SOLO Coordinador o Admin (NO Supervisor)

            if (req.estado === 'Pendiente' && puedeAprobarRechazar) {

                botonesAccion += `

                    <button class="btn btn-sm btn-link" type="button" title="Aprobar" style="padding: 0; margin: 0 3px; font-size: 1.2em;" onclick="cambiarEstadoRequisicion(${req.id}, 'Aprobado')">✅</button>

                    <button class="btn btn-sm btn-link" type="button" title="Rechazar" style="padding: 0; margin: 0 3px; font-size: 1.2em; color: #dc3545;" onclick="cambiarEstadoRequisicion(${req.id}, 'Rechazado')">⛔</button>

                `;

            }

            

            // Entregar: SOLO Almacén o Admin cuando está Aprobada

            if (req.estado === 'Aprobada' && puedeEntregarProductos) {

                botonesAccion += `

                    <button class="btn btn-sm btn-link" type="button" title="Marcar como Entregada" style="padding: 0; margin: 0 3px; font-size: 1.2em; color: #28a745;" onclick="cambiarEstadoRequisicion(${req.id}, 'Entregada')">📦</button>

                `;

            }

            

            // Eliminar: SOLO Admin (NO Supervisor, NO otros roles)

            if (puedeEliminar) {

                botonesAccion += `

                    <button class="btn btn-sm btn-link" type="button" title="Eliminar" style="padding: 0; margin: 0 3px; font-size: 1.2em; color: #dc3545;" onclick="eliminarRequisicion(${req.id})">🗑</button>

                `;

            }

            const fila = `

                <tr>

                    <td>${req.id}</td>

                    <td>${req.folio}</td>

                    <td>${req.usuario || '-'}</td>

                    <td>${req.fecha}</td>

                    <td>${estadoEmoji}</td>

                    <td style="text-align: center; white-space: nowrap;">

                        ${botonesAccion}

                    </td>

                </tr>

            `;

            tbody.innerHTML += fila;

        });

        paginaActual = pagina;



        // Renderizar paginación

        if (resultado.pages && resultado.pages > 1) {

            renderizarPaginacion(resultado.current_page, resultado.pages);

        } else {

            const paginacion = document.getElementById('paginacionRequisiciones');

            if (paginacion) paginacion.innerHTML = '';

        }

    } catch (error) {

        console.error('Error:', error);

        mostrarError('Error al cargar requisiciones');

    }

}



/**

 * Configurar búsqueda de requisiciones

 */

function configurarBusquedaRequisiciones() {

    // Evento para campo de búsqueda - busca en tiempo real

    const campoBusqueda = document.getElementById('campoBusquedaRequisicion');

    if (campoBusqueda) {

        campoBusqueda.addEventListener('input', (e) => {

            let terminoBusqueda = e.target.value.trim().toUpperCase();

            paginaActual = 1;

            

            if (terminoBusqueda === '') {

                // Si está vacío, cargar todas

                cargarRequisiciones();

            } else {

                // Si tiene texto, buscar

                buscarRequisicionPorNumero(terminoBusqueda);

            }

        });

    }

    

    // Evento para botón de limpiar búsqueda

    const btnLimpiar = document.getElementById('btnLimpiarBusquedaRequisicion');

    if (btnLimpiar) {

        btnLimpiar.addEventListener('click', () => {

            if (campoBusqueda) campoBusqueda.value = '';

            paginaActual = 1;

            cargarRequisiciones();

        });

    }

}



/**

 * Buscar requisición por número (ej: REQ-061025-001)

 */

async function buscarRequisicionPorNumero(numeroRequisicion) {

    try {

        const token = localStorage.getItem('token');
        
        console.log('Buscando requisición:', numeroRequisicion);

        const response = await fetch(`/api/requisiciones/busqueda/requisiciones?texto=${encodeURIComponent(numeroRequisicion)}`, {

            method: 'GET',

            headers: {

                'Authorization': `Bearer ${token}`,

                'Content-Type': 'application/json'

            }

        });

        

        if (!response.ok) {

            console.error('Error en búsqueda:', response.status);

            return;

        }

        

        const resultado = await response.json();
        
        console.log('Resultado de búsqueda:', resultado);

        

        // Procesar resultados de búsqueda

        const tbody = document.querySelector('#requisicionesTable tbody');

        if (!tbody) return;

        

        if (!resultado.data || resultado.data.length === 0) {

            tbody.innerHTML = `<tr><td colspan="6" class="text-center text-muted">

                No se encontraron requisiciones con el número: <strong>${numeroRequisicion}</strong>

            </td></tr>`;

            

            // Ocultar paginación si no hay resultados

            const paginacion = document.getElementById('paginacionRequisiciones');

            if (paginacion) {

                paginacion.innerHTML = '';

            }

            return;

        }

        

        // Limpiar tabla

        tbody.innerHTML = '';

        

        // Obtener rol e ID del usuario para mostrar/ocultar acciones

        const rolUsuario = getRolUsuario ? getRolUsuario() : 'Auxiliar';

        const rolesLimitados = ['Auxiliar de Intendencia', 'Mantenimiento', 'Auxiliar'];

        const esRolLimitado = rolesLimitados.includes(rolUsuario);

        const puedeAprobarRechazar = (rolUsuario === 'Coordinador' || rolUsuario === 'Administrador');

        const puedeEntregarProductos = (rolUsuario === 'Almacén' || rolUsuario === 'Administrador');

        const puedeEliminar = (rolUsuario === 'Administrador');

        const esSupervisor = (rolUsuario === 'Supervisor de Intendencia');

        

        // Llenar tabla con resultados

        resultado.data.forEach(requisicion => {

            const row = tbody.insertRow();

            

            // ID

            const cellId = row.insertCell(0);

            cellId.textContent = requisicion.id || '-';

            cellId.style.fontSize = '0.85rem';

            

            // Número

            const cellNumero = row.insertCell(1);

            cellNumero.innerHTML = `<a href="#" onclick="verRequisicion(${requisicion.id}); return false;" 

                style="color: #2a5298; text-decoration: none; font-weight: 500;">

                ${requisicion.numero_requisicion || requisicion.folio || '-'}

            </a>`;

            

            // Solicitante

            const cellSolicitante = row.insertCell(2);

            cellSolicitante.textContent = requisicion.solicitante || requisicion.usuario || '-';

            

            // Fecha

            const cellFecha = row.insertCell(3);

            cellFecha.textContent = requisicion.fecha || requisicion.fecha_solicitud || '-';

            

            // Estado

            const cellEstado = row.insertCell(4);

            let badgeClass = 'bg-secondary';

            switch(requisicion.estado) {

                case 'Pendiente': badgeClass = 'bg-warning'; break;

                case 'Aprobada': badgeClass = 'bg-success'; break;

                case 'Rechazada': badgeClass = 'bg-danger'; break;

                case 'En Compra': badgeClass = 'bg-info'; break;

                case 'Entregada': badgeClass = 'bg-primary'; break;

            }

            cellEstado.innerHTML = `<span class="badge ${badgeClass}">${requisicion.estado || 'Pendiente'}</span>`;

            

            // Acciones (mismo patrón que tabla principal)

            const cellAcciones = row.insertCell(5);

            let botonesAccion = '';

            

            if (esRolLimitado) {

                // Roles limitados: SOLO ver detalles, sin editar

                botonesAccion += `

                    <button class="btn btn-sm btn-link" type="button" title="Ver detalles" style="padding: 0; margin: 0 3px; font-size: 1.2em;" onclick="verRequisicion(${requisicion.id})">🔍</button>

                `;

            } else if (esSupervisor || !esRolLimitado) {

                // Supervisor y otros roles: ver detalles + editar

                botonesAccion += `

                    <button class="btn btn-sm btn-link" type="button" title="Ver detalles" style="padding: 0; margin: 0 3px; font-size: 1.2em;" onclick="verRequisicion(${requisicion.id})">🔍</button>

                    <button class="btn btn-sm btn-link" type="button" title="Editar" style="padding: 0; margin: 0 3px; font-size: 1.2em;" onclick="editarRequisicion(${requisicion.id})">🖊</button>

                `;

            }

            

            // Aprobar/Rechazar: SOLO Coordinador o Admin (NO Supervisor)

            if (requisicion.estado === 'Pendiente' && puedeAprobarRechazar) {

                botonesAccion += `

                    <button class="btn btn-sm btn-link" type="button" title="Aprobar" style="padding: 0; margin: 0 3px; font-size: 1.2em;" onclick="cambiarEstadoRequisicion(${requisicion.id}, 'Aprobado')">✅</button>

                    <button class="btn btn-sm btn-link" type="button" title="Rechazar" style="padding: 0; margin: 0 3px; font-size: 1.2em; color: #dc3545;" onclick="cambiarEstadoRequisicion(${requisicion.id}, 'Rechazado')">⛔</button>

                `;

            }

            

            // Entregar: SOLO Almacén o Admin cuando está Aprobada

            if (requisicion.estado === 'Aprobada' && puedeEntregarProductos) {

                botonesAccion += `

                    <button class="btn btn-sm btn-link" type="button" title="Marcar como Entregada" style="padding: 0; margin: 0 3px; font-size: 1.2em; color: #28a745;" onclick="cambiarEstadoRequisicion(${requisicion.id}, 'Entregada')">📦</button>

                `;

            }

            

            // Eliminar: SOLO Admin

            if (puedeEliminar) {

                botonesAccion += `

                    <button class="btn btn-sm btn-link" type="button" title="Eliminar" style="padding: 0; margin: 0 3px; font-size: 1.2em; color: #dc3545;" onclick="eliminarRequisicion(${requisicion.id})">🗑</button>

                `;

            }

            

            cellAcciones.innerHTML = botonesAccion;

        });

        

        // Ocultar paginación en resultados de búsqueda

        const paginacion = document.getElementById('paginacionRequisiciones');

        if (paginacion) {

            paginacion.innerHTML = '';

        }

        

    } catch (error) {

        console.error('Error en búsqueda:', error);

    }

}



// Renderiza la barra de paginación Bootstrap

function renderizarPaginacion(paginaActual, totalPaginas) {

    const paginacion = document.getElementById('paginacionRequisiciones');

    if (!paginacion) return;

    let html = '';

    // Botón Anterior

    html += `<li class="page-item${paginaActual === 1 ? ' disabled' : ''}"><a class="page-link" href="#" onclick="cargarRequisiciones(${paginaActual - 1}); return false;">Anterior</a></li>`;

    // Números de página (máximo 5 visibles)

    let start = Math.max(1, paginaActual - 2);

    let end = Math.min(totalPaginas, paginaActual + 2);

    if (paginaActual <= 3) end = Math.min(5, totalPaginas);

    if (paginaActual >= totalPaginas - 2) start = Math.max(1, totalPaginas - 4);

    for (let i = start; i <= end; i++) {

        html += `<li class="page-item${i === paginaActual ? ' active' : ''}"><a class="page-link" href="#" onclick="cargarRequisiciones(${i}); return false;">${i}</a></li>`;

    }

    // Botón Siguiente

    html += `<li class="page-item${paginaActual === totalPaginas ? ' disabled' : ''}"><a class="page-link" href="#" onclick="cargarRequisiciones(${paginaActual + 1}); return false;">Siguiente</a></li>`;

    paginacion.innerHTML = html;

}



/**

 * Cargar estadísticas

 */

async function cargarEstadisticas() {

    try {

        const resultado = await Requisiciones.getRequisiciones(1, 1000);

        if (!resultado.error && resultado.data) {

            const total = resultado.data.length;

            const pendientes = resultado.data.filter(r => r.estado === 'Pendiente').length;

            const aprobadas = resultado.data.filter(r => r.estado === 'Aprobada').length;

            const rechazadas = resultado.data.filter(r => r.estado === 'Rechazado').length;

            

            const totalEl = document.getElementById('totalRequisiciones');

            const pendientesEl = document.getElementById('requisionesPendientes');

            const aprobadasEl = document.getElementById('requisicionesAprobadas');

            const rechazadasEl = document.getElementById('requisicionesRechazadas');

            

            if (totalEl) totalEl.textContent = total;

            if (pendientesEl) pendientesEl.textContent = pendientes;

            if (aprobadasEl) aprobadasEl.textContent = aprobadas;

            if (rechazadasEl) rechazadasEl.textContent = rechazadas;

        }

    } catch (error) {

        console.error('Error al cargar estadísticas:', error);

    }

}



/**

 * Cargar usuario autenticado y asignarlo automáticamente

 */

async function cargarUsuarios() {

    // Ya no es necesario cargar usuarios desde la API

    // El usuario se asigna automáticamente en abrirModalNuevaRequisicion()

    return;

}



/**

 * Cargar turnos para el dropdown

 */

async function cargarTurnos() {

    try {

        // Datos de turnos predefinidos

        const turnos = [

            { id: 1, nombre: 'Matutino' },

            { id: 2, nombre: 'Vespertino' },

            { id: 3, nombre: 'Nocturno' }

        ];

        

        const select = document.getElementById('requisicionTurno');

        if (select) {

            select.innerHTML = '<option value="">Seleccionar turno...</option>';

            turnos.forEach(turno => {

                const option = document.createElement('option');

                option.value = turno.id;

                option.textContent = turno.nombre;

                select.appendChild(option);

            });

        }

    } catch (error) {

        console.error('Error al cargar turnos:', error);

    }

}



/**

 * Cargar productos para los dropdowns

 */

async function cargarProductos() {

    try {

        const productos = await Inventario.getProductos(1, 100);

        if (productos.data) {

            const selects = document.querySelectorAll('.producto-select');

            selects.forEach(select => {

                select.innerHTML = '<option value="">Seleccionar producto...</option>';

                productos.data.forEach(prod => {

                    const option = document.createElement('option');

                    option.value = prod.id;

                    option.textContent = prod.nombre;

                    // Guardar todos los datos del producto para auto-llenar al seleccionar

                    option.dataset.sku = prod.sku || '';

                    option.dataset.descripcion = prod.descripcion || '';

                    option.dataset.stock = prod.stock_actual || 0;

                    option.dataset.unidad = prod.unidad_medida || 'Un';

                    select.appendChild(option);

                });

            });

        }

    } catch (error) {

        console.error('Error al cargar productos:', error);

    }

}



/**

 * Cargar opciones de productos en un select específico

 */

async function cargarProductosEnSelect(selectElement) {

    try {

        const productos = await Inventario.getProductos(1, 100);

        if (productos.data) {

            selectElement.innerHTML = '<option value="">Seleccionar producto...</option>';

            productos.data.forEach(prod => {

                const option = document.createElement('option');

                option.value = prod.id;

                option.textContent = prod.nombre;

                // Guardar todos los datos del producto para auto-llenar al seleccionar

                option.dataset.sku = prod.sku || '';

                option.dataset.descripcion = prod.descripcion || '';

                option.dataset.stock = prod.stock_actual || 0;

                option.dataset.unidad = prod.unidad_medida || 'Un';

                selectElement.appendChild(option);

            });

        }

    } catch (error) {

        console.error('Error al cargar productos:', error);

    }

}



/**

 * Configurar listeners del formulario

 */

function configurarFormRequisicion() {

    const form = document.getElementById('formRequisicion');

    if (form) {

        form.addEventListener('submit', function(e) {

            e.preventDefault();

            guardarRequisicion();

        });

    }

}



/**

 * Abrir modal para nueva requisición

 */

function abrirModalNuevaRequisicion() {

    document.getElementById('requisicionId').value = '';

    document.getElementById('formRequisicion').reset();

    document.getElementById('modalRequisicionTitulo').textContent = 'Solicitud de Requisición';

    document.getElementById('requisicionObservaciones').value = '';

    requisicionEnEdicion = null;

    

    // Asignar usuario autenticado como solicitante

    const usuario = JSON.parse(localStorage.getItem('usuario'));

    if (usuario) {

        const solicitanteIdInput = document.getElementById('requisicionSolicitanteId');

        const subtitleEl = document.getElementById('modalRequisicionSubtitle');

        

        if (solicitanteIdInput) {

            solicitanteIdInput.value = usuario.id;

        }

        

        if (subtitleEl) {

            subtitleEl.textContent = `Solicitante: ${usuario.nombre}`;

        }

    }

    

    // Limpiar completamente el contenedor de productos

    const container = document.getElementById('productosContainer');

    container.innerHTML = '';

    

    // Agregar la primera fila de producto

    agregarProductoRequisicion();

    

    // Cargar productos en los selects

    cargarProductos();

    

    // Fecha actual

    const hoy = new Date();

    document.getElementById('requisicionFecha').valueAsDate = hoy;

    

    // Calcular y mostrar semana

    const semana = calcularSemanaDelAno(hoy);

    document.getElementById('requisicionSemana').value = semana;

}



/**

 * Guardar requisición (crear o editar)



 */

    window.abrirModalNuevaRequisicion = abrirModalNuevaRequisicion;

async function guardarRequisicion() {

    try {

        const id = document.getElementById('requisicionId').value;

        const solicitanteId = document.getElementById('requisicionSolicitanteId').value;

        const fecha = document.getElementById('requisicionFecha').value;

        const semana = document.getElementById('requisicionSemana').value;

        const turnoId = document.getElementById('requisicionTurno').value;

        const destino = document.getElementById('requisicionDestino').value;

        const estado = document.getElementById('requisicionEstado').value;

        

        // Obtener productos

        const productosContainer = document.getElementById('productosContainer');

        const productosRows = productosContainer.querySelectorAll('.row-producto');

        

        console.log('Contenedor:', productosContainer);

        console.log('Filas encontradas:', productosRows.length);

        

        const detalles = [];

        

        productosRows.forEach((row, index) => {

            const productoSelect = row.querySelector('.producto-select');

            const cantidadInput = row.querySelector('.cantidad-input');

            const skuInput = row.querySelector('.sku-input');

            

            console.log(`Fila ${index}:`, {

                select: productoSelect,

                selectValue: productoSelect?.value,

                selectValueType: typeof productoSelect?.value,

                cantidad: cantidadInput,

                cantidadValue: cantidadInput?.value,

                sku: skuInput?.value

            });

            

            // Cambiar lógica: si hay SKU y cantidad, agregar

            if (skuInput && skuInput.value && cantidadInput && cantidadInput.value) {

                detalles.push({

                    producto_id: productoSelect.value,

                    cantidad_solicitada: cantidadInput.value

                });

                console.log(`✓ Producto agregado: SKU=${skuInput.value}, Cantidad=${cantidadInput.value}`);

            }

        });

        

        if (detalles.length === 0) {

            console.error('No se encontraron detalles. Depuración:');

            console.log('productosContainer HTML:', productosContainer.innerHTML);

            console.log('Todas las filas en el DOM:', document.querySelectorAll('.row-producto'));

            mostrarError('Debe agregar al menos un producto');

            return;

        }

        

        const observacionesGenerales = document.getElementById('requisicionObservaciones').value;

        

        const datos = {

            usuario_id: solicitanteId,

            fecha_solicitud: fecha,

            semana: semana,

            turno_id: turnoId,

            destino: destino,

            estado: estado,

            observaciones: observacionesGenerales,

            detalles: detalles

        };

        

        let resultado;

        if (id) {

            resultado = await Requisiciones.actualizarRequisicion(id, datos);

            mostrarExito('Requisición actualizada correctamente');

        } else {

            resultado = await Requisiciones.crearRequisicion(datos);

            mostrarExito('Requisición creada correctamente');

        }

        

        // Cerrar modal y recargar datos

        const modal = bootstrap.Modal.getInstance(document.getElementById('modalRequisicion'));

        modal.hide();

        

        await cargarRequisiciones();

        await cargarEstadisticas();

        

    } catch (error) {

        console.error('Error guardando requisición:', error);

        mostrarError('Error al guardar requisición');

    }

}



/**

 * Editar requisición

 */

async function editarRequisicion(id) {

    try {

        const requisicion = await Requisiciones.getRequisicion(id);

        

        if (requisicion.error) {

            mostrarError(requisicion.error);

            return;

        }

        

        requisicionEnEdicion = requisicion;

        

        document.getElementById('requisicionId').value = requisicion.id;

        document.getElementById('requisicionSolicitanteId').value = requisicion.usuario_id || '';

        document.getElementById('requisicionFecha').value = requisicion.fecha.substring(0, 10);

        document.getElementById('requisicionEstado').value = requisicion.estado;

        document.getElementById('requisicionDestino').value = requisicion.destino || '';

        document.getElementById('requisicionTurno').value = requisicion.turno_id || '';

        

        // Cargar observaciones si existen

        const obsField = document.getElementById('requisicionObservaciones');

        if (obsField && requisicion.observaciones) {

            obsField.value = requisicion.observaciones;

        }

        

        document.getElementById('modalRequisicionTitulo').textContent = 'Editar Requisición';

        

        const subtitleEl = document.getElementById('modalRequisicionSubtitle');

        if (subtitleEl) {

            subtitleEl.textContent = `Solicitante: ${requisicion.usuario || 'Desconocido'}`;

        }

        

        // Cargar detalles usando la misma estructura que agregarProductoRequisicion()

        const container = document.getElementById('productosContainer');

        container.innerHTML = '';

        

        // Primero cargar los productos disponibles para el select

        const productosDisponibles = await cargarProductosParaEdicion();

        

        if (requisicion.detalles && requisicion.detalles.length > 0) {

            requisicion.detalles.forEach(detalle => {

                const row = document.createElement('div');

                row.className = 'row-producto';

                row.innerHTML = `

                    <input type="text" class="sku-input" placeholder="SKU" readonly value="${detalle.producto_sku || ''}">

                    <select class="producto-select" required>

                        <option value="">Seleccionar producto...</option>

                    </select>

                    <input type="text" class="descripcion-input" placeholder="Descripción" readonly value="${detalle.producto_descripcion || detalle.descripcion || ''}">

                    <input type="number" class="stock-input" placeholder="Stock" readonly value="${detalle.stock_disponible || 0}">

                    <input type="text" class="unidad-input" placeholder="Unidad" readonly value="${detalle.unidad_medida || ''}">

                    <input type="number" class="cantidad-input" placeholder="0" min="0.5" step="0.5" value="${detalle.cantidad_solicitada}" required>

                    <button type="button" class="btn-eliminar-producto" onclick="eliminarProductoRequisicion(this)">

                        <i class="fas fa-trash"></i>

                    </button>

                `;

                container.appendChild(row);

                

                // Llenar el select con productos y seleccionar el correcto

                const selectProducto = row.querySelector('.producto-select');

                if (productosDisponibles && productosDisponibles.length > 0) {

                    productosDisponibles.forEach(p => {

                        const option = document.createElement('option');

                        option.value = p.id;

                        option.textContent = p.nombre;

                        option.dataset.sku = p.sku || '';

                        option.dataset.descripcion = p.descripcion || '';

                        option.dataset.stock = p.stock_actual || 0;

                        option.dataset.unidad = p.unidad_medida || '';

                        selectProducto.appendChild(option);

                    });

                }

                

                // Seleccionar el producto correcto

                const productoId = detalle.producto_id ? String(detalle.producto_id) : '';

                selectProducto.value = productoId;

                

                // Si no se seleccionó (producto no encontrado en la lista), agregar opción temporal

                if (selectProducto.value !== productoId && detalle.producto) {

                    const optionTemp = document.createElement('option');

                    optionTemp.value = productoId;

                    optionTemp.textContent = detalle.producto;

                    optionTemp.selected = true;

                    selectProducto.appendChild(optionTemp);

                }

                

                console.log(`Producto ID: ${productoId}, Seleccionado: ${selectProducto.value}, Nombre: ${detalle.producto}`);

                

                // Agregar evento change para actualizar datos al cambiar producto

                agregarEventosProductoRow(row);

            });

        } else {

            // Si no hay detalles, agregar una fila vacía

            agregarProductoRequisicion();

        }

        

        const modal = new bootstrap.Modal(document.getElementById('modalRequisicion'));

        modal.show();

        

    } catch (error) {

        console.error('Error editando requisición:', error);

        mostrarError('Error al cargar requisición');

    }

}



/**

 * Eliminar requisición

 */

async function eliminarRequisicion(id) {

    if (!confirm('¿Estás seguro de que deseas eliminar esta requisición?')) return;

    

    try {

        const resultado = await Requisiciones.eliminarRequisicion(id);

        

        // Verificar si hubo error

        if (resultado.error) {

            mostrarError(resultado.error);

            return;

        }

        

        // Verificar si fue rechazado por permisos (403)

        if (resultado.msg && resultado.msg.includes('Acceso denegado')) {

            mostrarError('No tienes permisos para eliminar requisiciones');

            return;

        }

        

        mostrarExito('Requisición eliminada correctamente');

        

        await cargarRequisiciones();

        await cargarEstadisticas();

    } catch (error) {

        console.error('Error eliminando requisición:', error);

        mostrarError('Error al eliminar requisición');

    }

}



/**

 * Cambiar estado de requisición

 */

async function cambiarEstadoRequisicion(id, nuevoEstado) {

    if (!confirm(`¿Cambiar estado a ${nuevoEstado}?`)) return;

    

    try {

        let resultado;

        if (nuevoEstado === 'Aprobado' || nuevoEstado === 'Aprobada') {

            resultado = await Requisiciones.aprobarRequisicion(id);

        } else if (nuevoEstado === 'Rechazado') {

            resultado = await Requisiciones.rechazarRequisicion(id);

        } else if (nuevoEstado === 'Entregada') {

            resultado = await Requisiciones.entregarRequisicion(id);

        } else {

            const requisicion = await Requisiciones.getRequisicion(id);

            const datos = {

                ...requisicion,

                estado: nuevoEstado

            };

            resultado = await Requisiciones.actualizarRequisicion(id, datos);

        }

        

        // Validar si hay error en la respuesta

        if (resultado.error) {

            console.error('Error del servidor:', resultado.error);

            mostrarError(resultado.error || 'Error al cambiar estado');

            return;

        }

        

        mostrarExito(`Requisición ${nuevoEstado.toLowerCase()}`);

        

        // Recargar los datos después de cambiar el estado

        setTimeout(async () => {

            await cargarRequisiciones();

            await cargarEstadisticas();

        }, 500);

    } catch (error) {

        console.error('Error cambiando estado:', error);

        mostrarError('Error al cambiar estado: ' + error.message);

    }

}



/**

 * Ver detalles de requisición

 */

async function verRequisicion(id) {

    try {

        const requisicion = await Requisiciones.getRequisicion(id);

        

        if (requisicion.error) {

            mostrarError(requisicion.error);

            return;

        }

        

        let html = `

            <div class="row mb-3">

                <div class="col-md-6">

                    <p><strong>ID:</strong> ${requisicion.id}</p>

                    <p><strong>Folio:</strong> ${requisicion.folio}</p>

                </div>

                <div class="col-md-6">

                    <p><strong>Fecha:</strong> ${requisicion.fecha}</p>

                    <p><strong>Estado:</strong> <span class="badge bg-info">${requisicion.estado}</span></p>

                </div>

            </div>

            <div class="mb-3">

                <h6>Detalles de Productos:</h6>

                <table class="table table-sm table-bordered">

                    <thead>

                        <tr>

                            <th>#</th>

                            <th>Producto</th>

                            <th>Cantidad</th>

                            <th>Descripción</th>

                        </tr>

                    </thead>

                    <tbody>

        `;

        

        if (requisicion.detalles && requisicion.detalles.length > 0) {

            requisicion.detalles.forEach((detalle, index) => {

                html += `

                    <tr>

                        <td>${index + 1}</td>

                        <td>${detalle.producto}</td>

                        <td>${detalle.cantidad_solicitada}</td>

                        <td>${detalle.descripcion || '-'}</td>

                    </tr>

                `;

            });

        } else {

            html += '<tr><td colspan="4" class="text-center text-muted">Sin detalles</td></tr>';

        }

        

        // Verificar rol para mostrar/ocultar botones de exportación

        const rolUsuarioExport = getRolUsuario ? getRolUsuario() : '';

        const rolesRestringidosExport = ['Auxiliar de Intendencia', 'Mantenimiento', 'Auxiliar', 'Supervisor de Intendencia', 'Supervisor'];

        const puedeExportar = !rolesRestringidosExport.includes(rolUsuarioExport);

        

        html += `

                    </tbody>

                </table>

            </div>

            ${puedeExportar ? `

            <div class="mt-3 d-flex gap-2">

                <button type="button" class="btn btn-warning btn-sm" onclick="exportarRequisicionPDF(${requisicion.id})">

                    <i class="fas fa-file-pdf me-2"></i>Exportar PDF

                </button>

                <button type="button" class="btn btn-success btn-sm" onclick="exportarRequisicionExcel(${requisicion.id})">

                    <i class="fas fa-file-excel me-2"></i>Exportar Excel

                </button>

            </div>

            ` : ''}

        `;

        

        document.getElementById('detallesRequisicionContent').innerHTML = html;

        const modal = new bootstrap.Modal(document.getElementById('modalDetallesRequisicion'));

        modal.show();

        

    } catch (error) {

        console.error('Error viendo requisición:', error);

        mostrarError('Error al cargar detalles');

    }

}



/**

 * Cargar productos para edición (retorna array de productos)

 */

async function cargarProductosParaEdicion() {

    try {

        const resultado = await Inventario.getProductos(1, 1000);

        if (resultado && resultado.items) {

            return resultado.items;

        }

        return [];

    } catch (error) {

        console.error('Error cargando productos para edición:', error);

        return [];

    }

}



/**

 * Agregar eventos a una fila de producto (change y validación)

 */

function agregarEventosProductoRow(row) {

    const selectProducto = row.querySelector('.producto-select');

    

    // Evento para autocompletar datos al cambiar producto

    selectProducto.addEventListener('change', function() {

        const skuInput = row.querySelector('.sku-input');

        const descripcionInput = row.querySelector('.descripcion-input');

        const stockInput = row.querySelector('.stock-input');

        const unidadInput = row.querySelector('.unidad-input');

        const cantidadInput = row.querySelector('.cantidad-input');

        

        if (this.value) {

            const selectedOption = this.options[this.selectedIndex];

            if (selectedOption) {

                skuInput.value = selectedOption.dataset.sku || '';

                descripcionInput.value = selectedOption.dataset.descripcion || '';

                stockInput.value = selectedOption.dataset.stock || 0;

                unidadInput.value = selectedOption.dataset.unidad || '';

            }

        } else {

            skuInput.value = '';

            descripcionInput.value = '';

            stockInput.value = '';

            unidadInput.value = '';

            cantidadInput.value = '';

        }

    });

    

    // Validación de cantidad máxima (comentada por ahora para permitir solicitar más)

    /*

    const cantidadInput = row.querySelector('.cantidad-input');

    cantidadInput.addEventListener('change', function() {

        const maxStock = parseFloat(row.querySelector('.stock-input').value) || 0;

        const cantidad = parseFloat(this.value) || 0;

        

        if (cantidad > maxStock) {

            mostrarError(`No puedes solicitar más de ${maxStock} unidades (stock disponible)`);

            this.value = maxStock;

        }

    });

    */

}



/**

 * Agregar producto a requisición

 */

function agregarProductoRequisicion() {

    const container = document.getElementById('productosContainer');

    const row = document.createElement('div');

    row.className = 'row-producto';

    row.innerHTML = `

        <input type="text" class="sku-input" placeholder="SKU" readonly>

        <select class="producto-select" required>

            <option value="">Seleccionar producto...</option>

        </select>

        <input type="text" class="descripcion-input" placeholder="Descripción" readonly>

        <input type="number" class="stock-input" placeholder="Stock" readonly>

        <input type="text" class="unidad-input" placeholder="Unidad" readonly>

        <input type="number" class="cantidad-input" placeholder="0" min="1" required>

        <button type="button" class="btn-eliminar-producto" onclick="eliminarProductoRequisicion(this)">

            <i class="fas fa-trash"></i>

        </button>

    `;

    container.appendChild(row);

    

    // Cargar opciones de productos en el nuevo select (solo este)

    const selectProducto = row.querySelector('.producto-select');

    cargarProductosEnSelect(selectProducto);

    

    // Agregar evento para autocompletar datos al seleccionar producto

    selectProducto.addEventListener('change', function() {

        const skuInput = row.querySelector('.sku-input');

        const descripcionInput = row.querySelector('.descripcion-input');

        const stockInput = row.querySelector('.stock-input');

        const unidadInput = row.querySelector('.unidad-input');

        const cantidadInput = row.querySelector('.cantidad-input');

        

        if (this.value) {

            // Obtener datos del producto seleccionado

            const options = this.querySelectorAll('option');

            const selectedOption = Array.from(options).find(opt => opt.value === this.value);

            if (selectedOption) {

                skuInput.value = selectedOption.dataset.sku || '';

                descripcionInput.value = selectedOption.dataset.descripcion || '';

                stockInput.value = selectedOption.dataset.stock || 0;

                unidadInput.value = selectedOption.dataset.unidad || '';

                cantidadInput.max = selectedOption.dataset.stock || 0;

                cantidadInput.value = '';

            }

        } else {

            skuInput.value = '';

            descripcionInput.value = '';

            stockInput.value = '';

            unidadInput.value = '';

            cantidadInput.max = '';

            cantidadInput.value = '';

        }

    });

    

    // Agregar validación de cantidad máxima

    const cantidadInput = row.querySelector('.cantidad-input');

    cantidadInput.addEventListener('change', function() {

        const maxStock = parseFloat(row.querySelector('.stock-input').value) || 0;

        const cantidad = parseFloat(this.value) || 0;

        

        if (cantidad > maxStock) {

            mostrarError(`No puedes solicitar más de ${maxStock} unidades (stock disponible)`);

            this.value = maxStock;

        }

    });

}



/**

 * Eliminar producto de requisición

 */

function eliminarProductoRequisicion(button) {

    button.closest('.row-producto').remove();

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



/**

 * Exportar requisición a PDF

 */

function exportarRequisicionPDF(id) {

    try {

        Requisiciones.exportarPDF(id);

        mostrarExito('Descargando PDF...');

    } catch (error) {

        console.error('Error exportando PDF:', error);

        mostrarError('Error al exportar PDF');

    }

}



/**

 * Exportar requisición a Excel

 */

function exportarRequisicionExcel(id) {

    try {

        Requisiciones.exportarExcel(id);

        mostrarExito('Descargando Excel...');

    } catch (error) {

        console.error('Error exportando Excel:', error);

        mostrarError('Error al exportar Excel');

    }

}



/**

 * Calcular semana del año (ISO 8601)

 */

function calcularSemanaDelAno(fecha) {

    const d = new Date(Date.UTC(fecha.getFullYear(), fecha.getMonth(), fecha.getDate()));

    const dayNum = d.getUTCDay() || 7;

    d.setUTCDate(d.getUTCDate() + 4 - dayNum);

    const yearStart = new Date(Date.UTC(d.getUTCFullYear(), 0, 1));

    return Math.ceil((((d - yearStart) / 86400000) + 1) / 7);

}



/**

 * Generar número de requisición en formato REQ/DDMMAA-NNN

 */

function generarNumeroRequisicion() {

    const fecha = new Date(document.getElementById('requisicionFecha').value);

    const dia = String(fecha.getDate()).padStart(2, '0');

    const mes = String(fecha.getMonth() + 1).padStart(2, '0');

    const year = fecha.getFullYear().toString().substr(-2);

    const numero = String(Math.floor(Math.random() * 1000)).padStart(3, '0');

    return `REQ/${dia}${mes}${year}-${numero}`;

}

// Fin del archivo requisiciones.js

// Fin del archivo requisiciones.js











