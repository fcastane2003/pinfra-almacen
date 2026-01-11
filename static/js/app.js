// Script principal de la aplicación
console.log('✓ Almacén PINFRA v2.0 - Aplicación iniciada');

/**
 * Extraer token de la URL y guardarlo en localStorage si existe
 * Esto permite que el token pasado como ?token=... funcione correctamente
 */
(function() {
    const urlParams = new URLSearchParams(window.location.search);
    const tokenFromUrl = urlParams.get('token');
    
    if (tokenFromUrl) {
        // Guardar token en localStorage
        localStorage.setItem('token', tokenFromUrl);
        console.log('🔑 Token extraído de URL y guardado en localStorage');
        
        // Si no hay datos de usuario, intentar decodificar del token (JWT payload)
        if (!localStorage.getItem('usuario')) {
            try {
                // Decodificar payload del JWT (parte central entre los dos puntos)
                const payload = JSON.parse(atob(tokenFromUrl.split('.')[1]));
                console.log('📋 Payload JWT:', payload);
                
                // Obtener información del usuario desde el backend
                fetch('/api/auth/me', {
                    headers: {
                        'Authorization': `Bearer ${tokenFromUrl}`,
                        'Content-Type': 'application/json'
                    }
                })
                .then(response => response.json())
                .then(data => {
                    if (data && !data.error) {
                        // El endpoint devuelve { usuario: {...} }
                        const usuario = data.usuario || data;
                        localStorage.setItem('usuario', JSON.stringify(usuario));
                        console.log('👤 Usuario cargado desde API:', usuario);
                        // Recargar para aplicar permisos correctamente
                        window.location.reload();
                    }
                })
                .catch(err => console.error('Error obteniendo usuario:', err));
            } catch (e) {
                console.error('Error decodificando token:', e);
            }
        }
        
        // Limpiar token de la URL para que no sea visible
        // window.history.replaceState({}, document.title, window.location.pathname);
    }
})();

/**
 * Función global para obtener headers de autenticación
 * Asegura que todas las llamadas API incluyan el token JWT
 */
function getAuthHeaders() {
    const token = localStorage.getItem('token');
    return {
        'Content-Type': 'application/json',
        'Authorization': token ? `Bearer ${token}` : ''
    };
}

/**
 * Función global para hacer fetch con autenticación
 * Uso: apiFetch('/api/endpoint').then(data => ...)
 */
async function apiFetch(url, options = {}) {
    const headers = {
        'Content-Type': 'application/json',
        ...options.headers
    };
    
    const token = localStorage.getItem('token');
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }
    
    return fetch(url, {
        ...options,
        headers
    });
}

/**
 * Función global de logout
 * Disponible en toda la aplicación
 */
function logout() {
    // Remover tokens y datos de sesión
    localStorage.removeItem('token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('usuario');
    sessionStorage.clear();
    
    // Redirigir a página de login
    window.location.href = '/';
}
