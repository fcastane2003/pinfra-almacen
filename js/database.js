// js/database.js - SISTEMA DE BASE DE DATOS CORREGIDO
console.log('🗄️ Cargando Sistema de Base de Datos CORREGIDO...');

export class DBManager {
    constructor({ syncWithWindow = false } = {}) {
        this.DB = {
            productos: [],
            proveedores: [],
            solicitantes: [],
            configuracion: { version: '2.3-CORREGIDO', fechaCreacion: new Date().toISOString(), ultimaActualizacion: new Date().toISOString() }
        };
        this.hayCambiosSinGuardar = false;
        this.autoSaveInterval = null;
        this.inicializado = false;
        this.syncWithWindow = !!syncWithWindow;
    }

    async inicializar() {
        if (this.inicializado) {
            console.warn('⚠️ DBManager ya inicializado');
            return;
        }

        console.log('🗄️ Inicializando DBManager...');
        
        try {
            await this.cargarBaseDeDatos();
            this.configurarAutoSave();
            this.inicializado = true;
            console.log('✅ DBManager inicializado correctamente');
        } catch (error) {
            console.error('❌ Error inicializando DBManager:', error);
            throw error;
        }
    }

    async cargarBaseDeDatos() {
        console.log('📦 Cargando base de datos desde localStorage...');
        
        try {
            const datosGuardados = localStorage.getItem('pinfraAlmacenDB');
            
            if (datosGuardados) {
                this.DB = JSON.parse(datosGuardados);
                console.log(`✅ Base de datos cargada: ${this.DB.productos?.length || 0} productos`);
            } else {
                // Crear estructura inicial
                this.DB = {
                    productos: [],
                    proveedores: [],
                    solicitantes: [],
                    configuracion: {
                        version: '2.3-CORREGIDO',
                        fechaCreacion: new Date().toISOString(),
                            ultimaActualizacion: new Date().toISOString() // already present
                    }
                };
                console.log('🆕 Base de datos nueva creada');
                await this.guardarBaseDeDatos();
            }

            // Backward compatibility: only sync with window if enabled
                if (this.syncWithWindow && typeof window !== 'undefined') {
                    this.actualizarReferenciasGlobales();
                }

        } catch (error) {
            console.error('❌ Error cargando base de datos:', error);
            
            // Crear estructura de emergencia
            this.DB = {
                productos: [],
                proveedores: [],
                solicitantes: [],
                configuracion: {
                    version: '2.3-EMERGENCIA',
                    fechaCreacion: new Date().toISOString(),
                    ultimaActualizacion: new Date().toISOString()
                }
            };
            // Asegurar que ultimaActualizacion exista
            if (!this.DB.configuracion.ultimaActualizacion) this.DB.configuracion.ultimaActualizacion = new Date().toISOString();
            
            if (this.syncWithWindow) this.actualizarReferenciasGlobales();
            
            throw error;
        }
    }

    async guardarBaseDeDatos() {
        if (!this.DB) {
            console.warn('⚠️ No hay datos para guardar');
            return false;
        }

        try {
            // Actualizar timestamp
            this.DB.configuracion.ultimaActualizacion = new Date().toISOString();
            
            // Guardar en localStorage
            localStorage.setItem('pinfraAlmacenDB', JSON.stringify(this.DB));
            
            this.hayCambiosSinGuardar = false;
            console.log('💾 Base de datos guardada correctamente');
            
            return true;
        } catch (error) {
            console.error('❌ Error guardando base de datos:', error);
            
            // Intentar guardar con datos reducidos
            try {
                const datosMinimos = {
                    productos: this.DB.productos,
                    proveedores: this.DB.proveedores,
                    solicitantes: this.DB.solicitantes,
                    configuracion: {
                        version: '2.3-MINIMO',
                        ultimaActualizacion: new Date().toISOString()
                    }
                };
                localStorage.setItem('pinfraAlmacenDB', JSON.stringify(datosMinimos));
                console.log('💾 Base de datos guardada (formato mínimo)');
                return true;
            } catch (error2) {
                console.error('❌ Error crítico guardando datos:', error2);
                return false;
            }
        }
    }

    configurarAutoSave() {
        // Guardar automáticamente cada 30 segundos si hay cambios
        this.autoSaveInterval = setInterval(() => {
            if (this.hayCambiosSinGuardar) {
                console.log('⏰ Auto-guardando cambios...');
                this.guardarBaseDeDatos();
            }
        }, 30000);

        // Guardar cuando la página se cierre
        window.addEventListener('beforeunload', () => {
            if (this.hayCambiosSinGuardar) {
                this.guardarBaseDeDatos();
            }
        });
    }

    // Métodos para gestionar productos
    agregarProducto(producto) {
        if (!this.DB.productos) {
            this.DB.productos = [];
        }

        // Verificar ID único
        if (this.DB.productos.find(p => p.id === producto.id)) {
            throw new Error(`El producto con ID ${producto.id} ya existe`);
        }

        this.DB.productos.push({
            ...producto,
            fechaCreacion: new Date().toISOString(),
            fechaModificacion: new Date().toISOString()
        });

        this.hayCambiosSinGuardar = true;
        if (this.syncWithWindow) this.actualizarReferenciasGlobales();
        
        console.log(`✅ Producto agregado: ${producto.nombre}`);
        return producto;
    }

    actualizarProducto(id, datosActualizados) {
        const productoIndex = this.DB.productos.findIndex(p => p.id === id);
        if (productoIndex === -1) {
            throw new Error(`Producto con ID ${id} no encontrado`);
        }

        this.DB.productos[productoIndex] = {
            ...this.DB.productos[productoIndex],
            ...datosActualizados,
            fechaModificacion: new Date().toISOString()
        };

        this.hayCambiosSinGuardar = true;
        if (this.syncWithWindow) this.actualizarReferenciasGlobales();
        
        console.log(`✅ Producto actualizado: ${this.DB.productos[productoIndex].nombre}`);
        return this.DB.productos[productoIndex];
    }

    eliminarProducto(id) {
        const productoIndex = this.DB.productos.findIndex(p => p.id === id);
        if (productoIndex === -1) {
            throw new Error(`Producto con ID ${id} no encontrado`);
        }

        const productoEliminado = this.DB.productos.splice(productoIndex, 1)[0];
        this.hayCambiosSinGuardar = true;
        if (this.syncWithWindow) this.actualizarReferenciasGlobales();
        
        console.log(`✅ Producto eliminado: ${productoEliminado.nombre}`);
        return productoEliminado;
    }

    obtenerProducto(id) {
        return this.DB.productos.find(p => p.id === id);
    }

    obtenerTodosLosProductos() {
        return this.DB.productos || [];
    }

    buscarProductos(termino) {
        if (!termino) return this.DB.productos;
        
        const terminoLower = termino.toLowerCase();
        return this.DB.productos.filter(producto => 
            producto.id.toLowerCase().includes(terminoLower) ||
            producto.nombre.toLowerCase().includes(terminoLower) ||
            (producto.descripcion && producto.descripcion.toLowerCase().includes(terminoLower)) ||
            (producto.marca && producto.marca.toLowerCase().includes(terminoLower)) ||
            (producto.categoria && producto.categoria.toLowerCase().includes(terminoLower))
        );
    }

    // Métodos para estadísticas
    obtenerEstadisticas() {
        const productos = this.DB.productos || [];
        
        const totalProductos = productos.length;
        const productosConStockBajo = productos.filter(p => p.cantidad > 0 && p.cantidad <= (p.stockMinimo || 1)).length;
        const productosAgotados = productos.filter(p => p.cantidad === 0).length;
        const productosConStockOptimo = productos.filter(p => p.cantidad > (p.stockMinimo || 1) * 2).length;
        const ultimaActualizacion = this.DB.configuracion?.ultimaActualizacion;

        return {
            totalProductos,
            productos: totalProductos, // legacy alias
            productosConStockBajo,
            productosStockBajo: productosConStockBajo, // legacy alias
            productosAgotados,
            productosStockCero: productosAgotados, // legacy alias
            productosConStockOptimo,
            ultimaActualizacion
        };
    }

    // Limpieza y validación de productos (helpers para tests y migraciones)
    cleanAndValidateProducts(productos = []) {
        if (!Array.isArray(productos)) return [];
        const cleaned = productos
            .filter(p => p && typeof p === 'object')
            .map(p => {
                const product = { ...p };
                if (typeof product.stock !== 'undefined' && typeof product.cantidad === 'undefined') {
                    product.cantidad = Number(product.stock || 0);
                    delete product.stock;
                }
                if (typeof product.cantidad === 'string') product.cantidad = Number(product.cantidad);
                // Ensure ID and nombre
                if (!product.id || !product.nombre) return null;
                product.cantidad = Number(product.cantidad || 0);
                return product;
            })
            .filter(Boolean);
        return cleaned;
    }

    generarIdUnico(prefix = 'ID') {
        const base = `${prefix}-${Date.now().toString(36)}-${Math.random().toString(36).slice(2,8)}`;
        return base.toUpperCase();
    }

    validateDatabase(datos) {
        const errors = [];
        if (!datos || typeof datos !== 'object') {
            errors.push('DB no es un objeto');
            return { isValid: false, errors };
        }
        const expected = ['productos', 'proveedores', 'solicitantes', 'configuracion'];
        expected.forEach(k => {
            if (!Object.prototype.hasOwnProperty.call(datos, k)) {
                errors.push(`Falta clave: ${k}`);
            } else {
                if ((k === 'productos' || k === 'proveedores' || k === 'solicitantes') && !Array.isArray(datos[k])) {
                    errors.push(`${k} debe ser un array`);
                }
            }
        });

        // Detect deprecated fields like 'stock'
        if (Array.isArray(datos.productos)) {
            datos.productos.forEach((p, i) => {
                if (p && typeof p.stock !== 'undefined') {
                    errors.push(`Producto[${i}] tiene campo 'stock' (obsoleto)`);
                }
            });
        }

        return { isValid: errors.length === 0, errors };
    }

    // Métodos de utilidad
    actualizarReferenciasGlobales() {
        if (this.syncWithWindow && typeof window !== 'undefined') {
            window['productosDB'] = this.DB.productos;
            window['proveedoresDB'] = this.DB.proveedores;
            window['solicitantesDB'] = this.DB.solicitantes;
        }
    }

    limpiarBaseDeDatos() {
        if (!confirm('¿Está seguro de que desea eliminar TODOS los datos? Esta acción no se puede deshacer.')) {
            return false;
        }

        this.DB = {
            productos: [],
            proveedores: [],
            solicitantes: [],
            configuracion: {
                version: '2.3-LIMPIADO',
                fechaCreacion: new Date().toISOString(),
                ultimaActualizacion: new Date().toISOString()
            }
        };

        this.hayCambiosSinGuardar = true;
        this.actualizarReferenciasGlobales();
        this.guardarBaseDeDatos();
        
        console.log('🗑️ Base de datos limpiada');
        return true;
    }

    exportarDatos() {
        const datosExportacion = {
            ...this.DB,
            exportacion: {
                fecha: new Date().toISOString(),
                version: '2.3-EXPORT',
                totalRegistros: this.DB.productos.length + this.DB.proveedores.length + this.DB.solicitantes.length
            }
        };

        const contenido = JSON.stringify(datosExportacion, null, 2);
        const blob = new Blob([contenido], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `pinfra-almacen-backup-${new Date().toISOString().split('T')[0]}.json`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);

        console.log('📤 Datos exportados correctamente');
        return true;
    }

    importarDatos(datos) {
        if (!datos || !datos.productos) {
            throw new Error('Datos de importación inválidos');
        }

        // Hacer copia de seguridad antes de importar
        const backup = { ...this.DB };

        try {
            this.DB = {
                productos: datos.productos || [],
                proveedores: datos.proveedores || [],
                solicitantes: datos.solicitantes || [],
                configuracion: {
                    ...this.DB.configuracion,
                    version: '2.3-IMPORTADO',
                    ultimaActualizacion: new Date().toISOString()
                }
            };

            this.hayCambiosSinGuardar = true;
            this.actualizarReferenciasGlobales();
            this.guardarBaseDeDatos();

            console.log(`✅ Datos importados: ${this.DB.productos.length} productos`);
            return true;

        } catch (error) {
            // Restaurar backup en caso de error
            this.DB = backup;
            this.actualizarReferenciasGlobales();
            throw error;
        }
    }

    // Destructor
    destruir() {
        if (this.autoSaveInterval) {
            clearInterval(this.autoSaveInterval);
            this.autoSaveInterval = null;
        }
        
        // Guardar cambios finales
        if (this.hayCambiosSinGuardar) {
            this.guardarBaseDeDatos();
        }
    }
}

// Alias export for compatibility with tests which import DatabaseManager
export { DBManager as DatabaseManager };

// Inicializar DBManager global
// Mantener comportamiento global y compatibilidad con single-page app tradicional
// Do not auto-create a global DBManager; main.js will instantiate it

console.log('✅ database.js CORREGIDO cargado correctamente');

// Compatibilidad CommonJS para tests
// CommonJS fallback para tests
// ES Module only - CommonJS removed
// DBManager exported via class declaration above