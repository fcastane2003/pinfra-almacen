// INYECTOR DE DATOS REALES EN EL PROTOTIPO
// Este script carga datos extraídos de la BD en el prototipo HTML

(function() {
    'use strict';

    // Obtener datos del archivo JSON
    async function cargarDatosReales() {
        try {
            const response = await fetch('datos_prototipo.json');
            if (!response.ok) throw new Error('Error cargando datos');
            
            const datos = await response.json();
            
            // Inyectar en DATOS_SISTEMA
            if (window.DATOS_SISTEMA) {
                window.DATOS_SISTEMA.productos = datos.productos || [];
                window.DATOS_SISTEMA.requisiciones = datos.requisiciones || [];
                window.DATOS_SISTEMA.compras = datos.compras || [];
                window.DATOS_SISTEMA.usuarios = datos.usuarios || [];
                
                console.log('[OK] Datos reales cargados desde BD');
                console.log('Productos:', window.DATOS_SISTEMA.productos.length);
                console.log('Requisiciones:', window.DATOS_SISTEMA.requisiciones.length);
                console.log('Compras:', window.DATOS_SISTEMA.compras.length);
                console.log('Usuarios:', window.DATOS_SISTEMA.usuarios.length);
                
                // Recrear las tablas con datos reales
                if (window.crearTablas) {
                    window.crearTablas();
                }
            }
        } catch (error) {
            console.warn('[NOTA] No se pudieron cargar datos reales desde BD');
            console.warn('El prototipo funcionará con datos de ejemplo');
        }
    }

    // Esperar a que DOM esté listo y cargar datos
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', cargarDatosReales);
    } else {
        cargarDatosReales();
    }
})();
