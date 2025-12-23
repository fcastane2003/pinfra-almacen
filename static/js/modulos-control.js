/**
 * Control de Módulos por Rol - Frontend
 * Almacén PINFRA v2.0
 * 
 * Filtra y oculta módulos basado en el rol del usuario
 */

// ===== MAPEO DE MÓDULOS Y ROLES PERMITIDOS =====
const MODULOS_POR_ROL = {
    // ===== ROLES ACTUALES DEL SISTEMA =====
    'Administrador': [
        'inventario', 'requisiciones', 'compras', 'proveedores', 'reportes', 
        'usuarios', 'permisos', 'configuracion', 'ia', 'alertas'
    ],
    'Coordinador': [
        'inventario', 'requisiciones', 'compras', 'proveedores', 'reportes', 'ia', 'alertas'
    ],
    'Almacén': [
        'inventario', 'requisiciones', 'compras', 'proveedores', 'reportes', 'alertas'
    ],
    'Supervisor de Intendencia': [
        'inventario', 'requisiciones', 'reportes'
    ],
    'Auxiliar de Intendencia': [
        'requisiciones'
    ],
    'Mantenimiento': [
        'requisiciones'
    ],
    'Compras': [
        'inventario', 'compras', 'proveedores', 'reportes'
    ],
    
    // ===== ALIAS Y COMPATIBILIDAD =====
    'Administrador del Sistema': [
        'inventario', 'requisiciones', 'compras', 'proveedores', 'reportes', 
        'usuarios', 'permisos', 'configuracion', 'ia', 'alertas'
    ],
    'Coordinador de Compras': [
        'inventario', 'requisiciones', 'compras', 'proveedores', 'reportes', 'ia', 'alertas'
    ],
    'Supervisor de Almacén': [
        'inventario', 'requisiciones', 'reportes', 'ia', 'alertas'
    ],
    'Responsable de Almacén': [
        'inventario', 'requisiciones', 'alertas'
    ],
    'Técnico de Mantenimiento': [
        'inventario', 'requisiciones'
    ],
    'Auxiliar Administrativo': [
        'inventario', 'requisiciones'
    ],
    'Supervisor': [
        'inventario', 'requisiciones', 'reportes', 'ia', 'alertas'
    ],
    'Almacenero': [
        'inventario', 'requisiciones', 'alertas'
    ],
    'Auxiliar': [
        'requisiciones'
    ]
};

/**
 * Obtener rol del usuario actual
 */
function getRolUsuario() {
    try {
        const usuario = localStorage.getItem('usuario');
        if (usuario) {
            const usuarioObj = JSON.parse(usuario);
            return usuarioObj.rol || 'Auxiliar';
        }
    } catch (e) {
        console.error('Error obteniendo rol:', e);
    }
    return 'Auxiliar';
}

/**
 * Obtener nombre del usuario actual
 */
function getNombreUsuario() {
    try {
        const usuario = localStorage.getItem('usuario');
        if (usuario) {
            const usuarioObj = JSON.parse(usuario);
            return usuarioObj.nombre || usuarioObj.username || 'Usuario';
        }
    } catch (e) {
        console.error('Error obteniendo nombre:', e);
    }
    return 'Usuario';
}

/**
 * Verificar si usuario tiene acceso a módulo
 */
function tieneAccesoAModulo(moduloId) {
    const rol = getRolUsuario();
    const modulosPermitidos = MODULOS_POR_ROL[rol] || [];
    return modulosPermitidos.includes(moduloId);
}

/**
 * Obtener el primer módulo permitido para el rol actual
 */
function getPrimerModuloPermitido() {
    const rol = getRolUsuario();
    const modulosPermitidos = MODULOS_POR_ROL[rol] || [];
    return modulosPermitidos.length > 0 ? modulosPermitidos[0] : 'requisiciones';
}

/**
 * Filtrar módulos en el sidebar y dashboard
 * Los módulos están ocultos por defecto (CSS: display:none !important)
 * Esta función usa setProperty con 'important' para sobrescribir el CSS
 */
function filtrarModulosPorRol() {
    const rol = getRolUsuario();
    const modulosPermitidos = MODULOS_POR_ROL[rol] || [];
    
    console.log(`🔐 Filtrando módulos para rol: ${rol}`);
    console.log(`📍 Módulos permitidos: ${modulosPermitidos.join(', ')}`);
    
    // Buscar todos los elementos con data-modulo (sidebar y otros)
    const moduloElements = document.querySelectorAll('[data-modulo]');
    console.log(`📊 Encontrados ${moduloElements.length} elementos con data-modulo`);
    
    moduloElements.forEach(element => {
        const moduloId = element.getAttribute('data-modulo');
        if (modulosPermitidos.includes(moduloId)) {
            // Usar setProperty con 'important' para sobrescribir CSS !important
            element.style.setProperty('display', 'block', 'important');
            element.classList.add('modulo-visible');
            console.log(`✅ ${moduloId}: Visible`);
        } else {
            element.style.setProperty('display', 'none', 'important');
            element.classList.remove('modulo-visible');
            console.log(`🔒 ${moduloId}: Oculto`);
        }
    });
    
    // También buscar en modulesContainer si existe (dashboard)
    const modulesContainer = document.getElementById('modulesContainer');
    if (modulesContainer) {
        const modulos = modulesContainer.querySelectorAll('.module-card, .col-lg-4, .col-md-6');
        console.log(`📊 Encontrados ${modulos.length} módulos en container`);
        
        modulos.forEach(modulo => {
            let moduloId = modulo.getAttribute('data-modulo');
            
            if (!moduloId) {
                const link = modulo.querySelector('a');
                if (link) {
                    const href = link.getAttribute('href');
                    if (href) {
                        moduloId = href.substring(1);
                    }
                }
            }
            
            if (moduloId) {
                if (modulosPermitidos.includes(moduloId)) {
                    modulo.style.setProperty('display', 'block', 'important');
                    modulo.classList.add('modulo-visible');
                } else {
                    modulo.style.setProperty('display', 'none', 'important');
                    modulo.classList.remove('modulo-visible');
                }
            }
        });
    }
}

/**
 * Actualizar información del usuario en navbar
 */
function actualizarInfoUsuario() {
    const nombre = getNombreUsuario();
    const rol = getRolUsuario();
    
    // Actualizar nombre en navbar
    const usuarioNombre = document.getElementById('usuarioNombre');
    if (usuarioNombre) {
        usuarioNombre.textContent = nombre;
    }
    
    // Actualizar rol si existe el elemento
    const usuarioRol = document.getElementById('usuarioRol');
    if (usuarioRol) {
        usuarioRol.textContent = rol;
    }
    
    console.log(`👤 Usuario: ${nombre} (${rol})`);
}

/**
 * Prevenir acceso directo a módulos sin permiso
 */
function verificarAccesoActual() {
    const ruta = window.location.pathname;
    const moduloId = ruta.substring(1); // Quitar el /
    
    // Casos especiales para rutas
    const rutasEspeciales = {
        'dashboard': 'dashboard',  // Dashboard es especial, redirige según rol
        'alertas-recomendaciones': 'alertas',
        'reportes-avanzado': 'reportes'
    };
    
    const moduloVerificar = rutasEspeciales[moduloId] || moduloId;
    
    // Si estamos en dashboard, redirigir al primer módulo permitido
    if (moduloVerificar === 'dashboard') {
        const primerModulo = getPrimerModuloPermitido();
        console.log(`📍 Dashboard detectado, redirigiendo a: ${primerModulo}`);
        const token = localStorage.getItem('token');
        window.location.href = `/${primerModulo}?token=${token}`;
        return;
    }
    
    if (moduloVerificar && !tieneAccesoAModulo(moduloVerificar)) {
        console.warn(`❌ Acceso denegado a ${moduloVerificar} para ${getRolUsuario()}`);
        const primerModulo = getPrimerModuloPermitido();
        alert(`No tienes acceso a este módulo. Serás redirigido a ${primerModulo}.`);
        const token = localStorage.getItem('token');
        window.location.href = `/${primerModulo}?token=${token}`;
    }
}

/**
 * Ejecutar filtrado al cargar página
 */
document.addEventListener('DOMContentLoaded', function() {
    console.log('🔐 Inicializando control de módulos por rol...');
    
    // Actualizar información del usuario
    actualizarInfoUsuario();
    
    // Filtrar módulos
    filtrarModulosPorRol();
    
    // Verificar acceso a la ruta actual
    verificarAccesoActual();
    
    // Agregar token a los enlaces de módulos
    agregarTokenAEnlacesModulos();
    
    console.log('✅ Control de módulos inicializado');
});

/**
 * Agregar token JWT como parámetro query a los enlaces de módulos
 */
function agregarTokenAEnlacesModulos() {
    const token = localStorage.getItem('token');
    
    if (!token) {
        console.warn('⚠️ Token no encontrado en localStorage');
        return;
    }
    
    // Buscar todos los enlaces a módulos
    const enlaces = document.querySelectorAll('a[href^="/"]');
    
    enlaces.forEach(enlace => {
        const href = enlace.getAttribute('href');
        
        // Rutas de módulos a las que agregar token
        const rutasModulos = [
            '/inventario', '/requisiciones', '/compras', '/proveedores',
            '/reportes', '/usuarios', '/permisos', '/configuracion', '/ia',
            '/alertas-recomendaciones'
        ];
        
        // Si el enlace es a una ruta de módulo, agregar token
        if (rutasModulos.includes(href)) {
            const nuevoHref = href.includes('?') 
                ? `${href}&token=${token}`
                : `${href}?token=${token}`;
            
            enlace.setAttribute('href', nuevoHref);
            console.log(`📌 Token agregado a enlace: ${href}`);
        }
    });
}

// Exportar funciones
window.tieneAccesoAModulo = tieneAccesoAModulo;
window.filtrarModulosPorRol = filtrarModulosPorRol;
window.getRolUsuario = getRolUsuario;

