/**
 * Módulo Usuarios - Funciones del Frontend
 */

document.addEventListener('DOMContentLoaded', async () => {
    await cargarRoles();
    await cargarUsuarios();
    await cargarEstadisticas();
    configurarFormUsuario();
});

let paginaActual = 1;
const porPagina = 10;
let usuarioEnEdicion = null;

/**
 * Cargar lista de usuarios
 */
async function cargarUsuarios(pagina = 1) {
    try {
        const resultado = await Usuarios.getUsuarios(pagina, porPagina);
        
        if (resultado.error) {
            mostrarError(resultado.error);
            return;
        }
        
        const tbody = document.querySelector('#usuariosTable tbody');
        if (!tbody) return;
        
        tbody.innerHTML = '';
        
        resultado.data.forEach(usuario => {
            const estadoEmoji = usuario.activo ? '✅ Activo' : '⛔ Inactivo';
            const rolLabel = usuario.rol ? usuario.rol.charAt(0).toUpperCase() + usuario.rol.slice(1) : '-';
            
            const fila = `
                <tr>
                    <td>${usuario.id}</td>
                    <td>${usuario.nombre}</td>
                    <td>${usuario.username}</td>
                    <td>${usuario.email}</td>
                    <td><span class="badge bg-info">${rolLabel}</span></td>
                    <td>${estadoEmoji}</td>
                    <td style="text-align: center; white-space: nowrap;">
                        <button class="btn btn-sm btn-link" type="button" title="Ver detalles" style="padding: 0; margin: 0 5px; font-size: 1.2em;" onclick="verUsuario(${usuario.id})">🔍</button>
                        <button class="btn btn-sm btn-link" type="button" title="Editar" style="padding: 0; margin: 0 5px; font-size: 1.2em;" onclick="editarUsuario(${usuario.id})">🖊</button>
                        <button class="btn btn-sm btn-link" type="button" title="Eliminar" style="padding: 0; margin: 0 5px; font-size: 1.2em; color: #dc3545;" onclick="eliminarUsuario(${usuario.id})">🗑</button>
                    </td>
                </tr>
            `;
            tbody.innerHTML += fila;
        });
        
        paginaActual = pagina;
        
        // Actualizar paginación
        actualizarPaginacionUsuarios(resultado.pages, pagina);
    } catch (error) {
        console.error('Error:', error);
        mostrarError('Error al cargar usuarios');
    }
}

/**
 * Actualizar controles de paginación
 */
function actualizarPaginacionUsuarios(totalPages, paginaActual) {
    const container = document.getElementById('paginacionUsuarios');
    if (!container) return;
    
    let html = '';
    
    // Botón Anterior
    if (paginaActual > 1) {
        html += `<li class="page-item"><a class="page-link" href="#" onclick="cargarUsuarios(${paginaActual - 1}); return false;">← Anterior</a></li>`;
    } else {
        html += `<li class="page-item disabled"><a class="page-link" href="#">← Anterior</a></li>`;
    }
    
    // Números de página
    for (let i = 1; i <= totalPages; i++) {
        if (i === paginaActual) {
            html += `<li class="page-item active"><a class="page-link" href="#">${i}</a></li>`;
        } else {
            html += `<li class="page-item"><a class="page-link" href="#" onclick="cargarUsuarios(${i}); return false;">${i}</a></li>`;
        }
    }
    
    // Botón Siguiente
    if (paginaActual < totalPages) {
        html += `<li class="page-item"><a class="page-link" href="#" onclick="cargarUsuarios(${paginaActual + 1}); return false;">Siguiente →</a></li>`;
    } else {
        html += `<li class="page-item disabled"><a class="page-link" href="#">Siguiente →</a></li>`;
    }
    
    container.innerHTML = html;
}

/**
 * Cargar estadísticas
 */
async function cargarEstadisticas() {
    try {
        const resultado = await Usuarios.getUsuarios(1, 1000);
        if (!resultado.error && resultado.data) {
            const total = resultado.data.length;
            const activos = resultado.data.filter(u => u.activo).length;
            const inactivos = resultado.data.filter(u => !u.activo).length;
            
            const totalEl = document.getElementById('totalUsuarios');
            const activosEl = document.getElementById('usuariosActivos');
            const inactivosEl = document.getElementById('usuariosInactivos');
            
            if (totalEl) totalEl.textContent = total;
            if (activosEl) activosEl.textContent = activos;
            if (inactivosEl) inactivosEl.textContent = inactivos;
        }
    } catch (error) {
        console.error('Error al cargar estadísticas:', error);
    }
}

/**
 * Configurar listeners del formulario
 */
function configurarFormUsuario() {
    const form = document.getElementById('formUsuario');
    if (form) {
        form.addEventListener('submit', function(e) {
            e.preventDefault();
            guardarUsuario();
        });
    }
    
    // Mostrar/ocultar campos de contraseña según si es nuevo o edición
    const usuarioId = document.getElementById('usuarioId');
    const seccionContrasena = document.getElementById('seccionContrasena');
    if (!usuarioId.value && seccionContrasena) {
        const passwordInputs = seccionContrasena.querySelectorAll('input[type="password"]');
        passwordInputs.forEach(input => input.required = true);
    }
}

/**
 * Cargar roles dinámicamente desde la API
 */
async function cargarRoles() {
    try {
        const response = await fetch('/api/usuarios/roles', {
            headers: { 'Authorization': `Bearer ${localStorage.getItem('token')}` }
        });
        
        if (!response.ok) throw new Error('Error cargando roles');
        
        let roles = await response.json();
        
        // Manejar si la respuesta es un objeto con propiedad 'data'
        if (roles.data && Array.isArray(roles.data)) {
            roles = roles.data;
        }
        
        // Asegurar que roles es un array
        if (!Array.isArray(roles)) {
            roles = [];
        }
        
        // Filtrar roles permitidos - mapear nombres de BD a nombres para mostrar
        const rolesPermitidos = {
            'Administrador': true,
            'Coordinador': true,
            'Supervisor de Intendencia': true,
            'Auxiliar de Intendencia': true,
            'Mantenimiento': true,
            'Almacén': true,
            'Supervisor de Mantenimiento': true,
            'Supervisor': true // Supervisor genérico
        };
        roles = roles.filter(r => rolesPermitidos[r.nombre]);
        
        const selectRol = document.getElementById('usuarioRol');
        
        if (selectRol) {
            selectRol.innerHTML = '<option value="">Seleccionar rol...</option>';
            
            roles.forEach(rol => {
                const option = document.createElement('option');
                option.value = rol.codigo;
                option.textContent = rol.nombre;
                selectRol.appendChild(option);
            });
        }
        
        // Actualizar total de roles
        const totalRolesEl = document.getElementById('totalRoles');
        if (totalRolesEl) totalRolesEl.textContent = roles.length;
    } catch (error) {
        console.error('Error cargando roles:', error);
        // Fallback a roles básicos si hay error
        const selectRol = document.getElementById('usuarioRol');
        if (selectRol) {
            selectRol.innerHTML = `
                <option value="">Seleccionar rol...</option>
                <option value="ADMIN">Administrador</option>
                <option value="CSG">Coordinador de Servicios Generales</option>
                <option value="SUPERVISOR">Supervisor de Intendencia</option>
                <option value="ALMACENERO">Responsable de Almacén</option>
                <option value="VENDEDOR">Responsable de Mantenimiento / Auxiliar</option>
                <option value="COMPRADOR">Comprador</option>
                <option value="AUDITOR">Auditor</option>
            `;
        }
    }
}

/**
 * Abrir modal para nuevo usuario
 */
function abrirModalNuevoUsuario() {
    document.getElementById('usuarioId').value = '';
    document.getElementById('formUsuario').reset();
    document.getElementById('modalUsuarioTitulo').textContent = 'Nuevo Usuario';
    document.getElementById('textoContrasena').textContent = 'Requerida para nuevos usuarios';
    
    // Hacer contraseña requerida para nuevos usuarios
    const passwordInputs = document.querySelectorAll('#seccionContrasena input[type="password"]');
    passwordInputs.forEach(input => input.required = true);
    
    usuarioEnEdicion = null;
}

/**
 * Guardar usuario (crear o editar)
 */
async function guardarUsuario() {
    try {
        // Obtener elementos dentro del formulario específicamente
        const form = document.getElementById('formUsuario');
        
        const id = form.querySelector('#usuarioId').value;
        const nombre = form.querySelector('#usuarioNombre').value;
        const username = form.querySelector('#usuarioUsername').value;
        const email = form.querySelector('#usuarioEmail').value;
        const rol = form.querySelector('#usuarioRol').value;
        const activo = form.querySelector('#usuarioActivo').value === 'true';
        const password = form.querySelector('#usuarioPassword').value;
        const password2 = form.querySelector('#usuarioPassword2').value;
        
        // Validaciones
        if (!nombre || !username || !email || !rol) {
            mostrarError('Por favor completa todos los campos requeridos');
            return;
        }
        
        if (!id && !password) {
            mostrarError('La contraseña es requerida para nuevos usuarios');
            return;
        }
        
        if (password && password !== password2) {
            mostrarError('Las contraseñas no coinciden');
            return;
        }
        
        const datos = {
            nombre,
            username,
            email,
            rol,
            activo
        };
        
        if (password) {
            datos.password = password;
        }
        
        let resultado;
        if (id) {
            resultado = await Usuarios.actualizarUsuario(id, datos);
            mostrarExito('Usuario actualizado correctamente');
        } else {
            resultado = await Usuarios.crearUsuario(datos);
            mostrarExito('Usuario creado correctamente');
        }
        
        // Cerrar modal y recargar datos
        const modal = bootstrap.Modal.getInstance(document.getElementById('modalUsuario'));
        modal.hide();
        
        await cargarUsuarios();
        await cargarEstadisticas();
        
    } catch (error) {
        console.error('Error guardando usuario:', error);
        mostrarError('Error al guardar usuario');
    }
}

/**
 * Editar usuario
 */
async function editarUsuario(id) {
    try {
        const usuario = await Usuarios.getUsuario(id);
        
        if (usuario.error) {
            mostrarError(usuario.error);
            return;
        }
        
        usuarioEnEdicion = usuario;
        
        document.getElementById('usuarioId').value = usuario.id;
        document.getElementById('usuarioNombre').value = usuario.nombre;
        document.getElementById('usuarioUsername').value = usuario.username;
        document.getElementById('usuarioEmail').value = usuario.email;
        document.getElementById('usuarioRol').value = usuario.rol || '';
        document.getElementById('usuarioActivo').value = usuario.activo ? 'true' : 'false';
        
        // Limpiar campos de contraseña
        document.getElementById('usuarioPassword').value = '';
        document.getElementById('usuarioPassword2').value = '';
        document.getElementById('textoContrasena').textContent = 'Dejar en blanco para mantener la contraseña actual';
        
        // Hacer contraseña no requerida para edición
        const passwordInputs = document.querySelectorAll('#seccionContrasena input[type="password"]');
        passwordInputs.forEach(input => input.required = false);
        
        document.getElementById('modalUsuarioTitulo').textContent = 'Editar Usuario';
        
        const modal = new bootstrap.Modal(document.getElementById('modalUsuario'));
        modal.show();
        
    } catch (error) {
        console.error('Error editando usuario:', error);
        mostrarError('Error al cargar usuario');
    }
}

/**
 * Eliminar usuario
 */
async function eliminarUsuario(id) {
    if (!confirm('¿Estás seguro de que deseas eliminar este usuario?')) return;
    
    try {
        const resultado = await Usuarios.eliminarUsuario(id);
        mostrarExito('Usuario eliminado correctamente');
        
        await cargarUsuarios();
        await cargarEstadisticas();
    } catch (error) {
        console.error('Error eliminando usuario:', error);
        mostrarError('Error al eliminar usuario');
    }
}

/**
 * Ver detalles de usuario
 */
async function verUsuario(id) {
    try {
        const usuario = await Usuarios.getUsuario(id);
        
        if (usuario.error) {
            mostrarError(usuario.error);
            return;
        }
        
        const estadoBadge = usuario.activo ? '<span class="badge bg-success">Activo</span>' : '<span class="badge bg-danger">Inactivo</span>';
        const rolLabel = usuario.rol ? usuario.rol.charAt(0).toUpperCase() + usuario.rol.slice(1) : '-';
        
        const html = `
            <div class="row">
                <div class="col-md-6">
                    <p><strong>ID:</strong> ${usuario.id}</p>
                    <p><strong>Nombre:</strong> ${usuario.nombre}</p>
                    <p><strong>Usuario:</strong> ${usuario.username}</p>
                </div>
                <div class="col-md-6">
                    <p><strong>Email:</strong> ${usuario.email}</p>
                    <p><strong>Rol:</strong> <span class="badge bg-info">${rolLabel}</span></p>
                    <p><strong>Estado:</strong> ${estadoBadge}</p>
                </div>
            </div>
        `;
        
        document.getElementById('detallesUsuarioContent').innerHTML = html;
        const modal = new bootstrap.Modal(document.getElementById('modalDetallesUsuario'));
        modal.show();
        
    } catch (error) {
        console.error('Error viendo usuario:', error);
        mostrarError('Error al cargar detalles');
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
