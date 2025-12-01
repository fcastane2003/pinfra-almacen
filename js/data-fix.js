// js/data-fix.js - Corrección de estructura de datos MEJORADA
console.log('🔧 Cargando Data Fix PRO...');

// Export class DataFixSystem
export class DataFixSystem {
    constructor({ DBManager = null, sistemaAuditoria = null, SystemUtils = null } = {}) {
            this.fixesApplied = false;
            this.fixCount = 0;
            this.errorCount = 0;
            this.migrationLog = [];
            this.DBManager = DBManager || null;
            this.sistemaAuditoria = sistemaAuditoria || null;
            this.SystemUtils = SystemUtils || null;
        }

        async applyDataFixes() {
            if (this.fixesApplied) {
                console.log('⚠️ Correcciones de datos ya aplicadas');
                return { applied: false, reason: 'Already applied' };
            }

            console.log('🔧 Aplicando correcciones de datos...');
            
            try {
                // Cargar datos existentes
                const datosGuardados = localStorage.getItem('pinfraAlmacenDB');
                if (!datosGuardados) {
                    console.log('📭 No hay datos guardados para corregir');
                    return { applied: false, reason: 'No data' };
                }
                
                const datos = JSON.parse(datosGuardados);
                let correcciones = 0;
                
                console.log('📊 Datos antes de correcciones:', {
                    productos: datos.productos?.length || 0,
                    proveedores: datos.proveedores?.length || 0,
                    solicitantes: datos.solicitantes?.length || 0,
                    version: datos.configuracion?.version || 'desconocida'
                });

                // Aplicar correcciones en orden
                correcciones += this.fixProductStructure(datos);
                correcciones += this.fixMissingArrays(datos);
                correcciones += this.fixConfiguration(datos);
                correcciones += this.cleanCorruptedData(datos);
                correcciones += this.fixDataTypes(datos);
                correcciones += this.fixDuplicateProducts(datos);

                if (correcciones > 0) {
                    // Guardar datos corregidos
                    localStorage.setItem('pinfraAlmacenDB', JSON.stringify(datos));
                    
                    // Crear backup de datos originales
                    this.createDataBackup(datosGuardados);
                    
                    this.fixesApplied = true;
                    this.fixCount = correcciones;
                    
                    console.log(`✅ Correcciones aplicadas: ${correcciones} cambios`);
                    
                    // Registrar en auditoría
                    const auditoria = this.sistemaAuditoria || null;
                    if (auditoria && typeof auditoria.registrar === 'function') {
                        auditoria.registrar('DATOS_CORREGIDOS', `Aplicadas ${correcciones} correcciones de datos`, 'info');
                    }
                    
                    // Actualizar referencias globales si existen
                    if (this.DBManager && Array.isArray(datos.productos)) {
                        this.DBManager.DB.productos = datos.productos;
                        if (typeof this.DBManager.guardarBaseDeDatos === 'function') this.DBManager.guardarBaseDeDatos().catch(console.error);
                    } else if (Array.isArray(datos.productos)) {
                        // Fallback: persist to localStorage instead of mutating window
                        try { localStorage.setItem('pinfraAlmacenDB', JSON.stringify(datos)); } catch (err) { console.warn('No se pudo persistir datos corregidos en localStorage', err); }
                    }
                    if (this.DBManager && Array.isArray(datos.proveedores)) {
                        this.DBManager.DB.proveedores = datos.proveedores;
                        if (typeof this.DBManager.guardarBaseDeDatos === 'function') this.DBManager.guardarBaseDeDatos().catch(console.error);
                    } else if (Array.isArray(datos.proveedores)) {
                        try { localStorage.setItem('pinfraAlmacenDB', JSON.stringify(datos)); } catch (err) { console.warn('No se pudo persistir datos corregidos en localStorage', err); }
                    }
                    if (this.DBManager && Array.isArray(datos.solicitantes)) {
                        this.DBManager.DB.solicitantes = datos.solicitantes;
                        if (typeof this.DBManager.guardarBaseDeDatos === 'function') this.DBManager.guardarBaseDeDatos().catch(console.error);
                    } else if (Array.isArray(datos.solicitantes)) {
                        try { localStorage.setItem('pinfraAlmacenDB', JSON.stringify(datos)); } catch (err) { console.warn('No se pudo persistir datos corregidos en localStorage', err); }
                    }
                    
                    return { 
                        applied: true, 
                        fixes: correcciones,
                        details: this.getFixSummary(),
                        migrationLog: this.migrationLog
                    };
                } else {
                    console.log('✅ No se necesitaron correcciones');
                    this.fixesApplied = true;
                    return { applied: false, reason: 'No fixes needed' };
                }
                
            } catch (error) {
                console.error('❌ Error aplicando correcciones:', error);
                this.errorCount++;
                
                const eh = (this.SystemUtils && this.SystemUtils._deps && this.SystemUtils._deps.ErrorHandler) || null;
                if (eh && typeof eh.handleGlobalError === 'function') {
                    eh.handleGlobalError(error, 'Data Fix System');
                }
                
                return { 
                    applied: false, 
                    error: error.message,
                    errorCount: this.errorCount
                };
            }
        }

        fixProductStructure(datos) {
            let correcciones = 0;
            
            if (datos.productos && Array.isArray(datos.productos)) {
                datos.productos.forEach((producto, index) => {
                    try {
                        // CORRECCIÓN CRÍTICA: Unificar stock/cantidad
                        if (producto.stock !== undefined) {
                            if (producto.cantidad === undefined) {
                                producto.cantidad = producto.stock;
                                this.logMigration(`Producto ${index}: stock → cantidad (${producto.stock} → ${producto.cantidad})`);
                                correcciones++;
                            }
                            // Eliminar propiedad stock antigua
                            delete producto.stock;
                            correcciones++;
                        } else if (producto.cantidad === undefined) {
                            producto.cantidad = 0;
                            this.logMigration(`Producto ${index}: cantidad establecida a 0`);
                            correcciones++;
                        }
                        
                        // Asegurar campos mínimos con valores por defecto
                        const fixes = this.fixProductFields(producto, index);
                        correcciones += fixes;
                        
                    } catch (error) {
                        console.warn(`⚠️ Error corrigiendo producto ${index}:`, error);
                        this.errorCount++;
                    }
                });

                // Filtrar productos inválidos
                const initialLength = datos.productos.length;
                datos.productos = datos.productos.filter(producto => 
                    producto && producto.id && producto.nombre && producto.unidad
                );
                
                if (datos.productos.length !== initialLength) {
                    const removed = initialLength - datos.productos.length;
                    this.logMigration(`Productos removidos: ${removed} (inválidos)`);
                    correcciones += removed;
                }
            } else {
                // Si no existe el array de productos, crearlo
                datos.productos = [];
                this.logMigration('Array de productos creado (no existía)');
                correcciones++;
            }
            
            return correcciones;
        }

        fixProductFields(producto, index) {
            let correcciones = 0;
            const defaults = {
                descripcion: '',
                marca: '',
                categoria: '',
                unidad: 'Pza',
                stockMinimo: 1,
                cantidad: 0
            };

            for (const [field, defaultValue] of Object.entries(defaults)) {
                if (producto[field] === undefined || producto[field] === null) {
                    producto[field] = defaultValue;
                    this.logMigration(`Producto ${index}: ${field} = ${defaultValue}`);
                    correcciones++;
                }
            }

            // Asegurar tipos correctos
            if (typeof producto.cantidad !== 'number') {
                const oldValue = producto.cantidad;
                producto.cantidad = Number(producto.cantidad) || 0;
                this.logMigration(`Producto ${index}: cantidad corregida (${oldValue} → ${producto.cantidad})`);
                correcciones++;
            }
            
            if (typeof producto.stockMinimo !== 'number') {
                const oldValue = producto.stockMinimo;
                producto.stockMinimo = Number(producto.stockMinimo) || 1;
                this.logMigration(`Producto ${index}: stockMinimo corregido (${oldValue} → ${producto.stockMinimo})`);
                correcciones++;
            }

            // Sanitizar texto
            if (typeof producto.nombre === 'string') {
                const original = producto.nombre;
                producto.nombre = producto.nombre.trim();
                if (producto.nombre !== original) {
                    this.logMigration(`Producto ${index}: nombre sanitizado`);
                    correcciones++;
                }
            }

            if (typeof producto.id === 'string') {
                const original = producto.id;
                producto.id = producto.id.trim().toUpperCase();
                if (producto.id !== original) {
                    this.logMigration(`Producto ${index}: ID normalizado (${original} → ${producto.id})`);
                    correcciones++;
                }
            }

            // Asegurar fecha de creación
            if (!producto.fechaCreacion) {
                producto.fechaCreacion = new Date().toISOString();
                this.logMigration(`Producto ${index}: fechaCreacion agregada`);
                correcciones++;
            }

            return correcciones;
        }

        fixMissingArrays(datos) {
            let correcciones = 0;
            const requiredArrays = {
                proveedores: [],
                solicitantes: [],
                requisiciones: [],
                entradas: [],
                salidas: []
            };

            for (const [key, defaultValue] of Object.entries(requiredArrays)) {
                if (!datos[key] || !Array.isArray(datos[key])) {
                    datos[key] = defaultValue;
                    this.logMigration(`Array ${key} creado`);
                    correcciones++;
                } else {
                    // Verificar que cada elemento del array sea válido
                    const initialLength = datos[key].length;
                    datos[key] = datos[key].filter(item => item && typeof item === 'object');
                    
                    if (datos[key].length !== initialLength) {
                        const removed = initialLength - datos[key].length;
                        this.logMigration(`Elementos inválidos removidos de ${key}: ${removed}`);
                        correcciones += removed;
                    }
                }
            }

            return correcciones;
        }

        fixConfiguration(datos) {
            let correcciones = 0;

            if (!datos.configuracion) {
                datos.configuracion = {};
                this.logMigration('Configuración creada');
                correcciones++;
            }

            const configDefaults = {
                version: '2.0-PRO-FIXED',
                ultimaActualizacion: new Date().toISOString(),
                environment: 'hybrid-pro',
                dataFixApplied: true,
                dataFixVersion: '1.0',
                dataFixTimestamp: new Date().toISOString()
            };

            for (const [key, defaultValue] of Object.entries(configDefaults)) {
                if (datos.configuracion[key] === undefined) {
                    datos.configuracion[key] = defaultValue;
                    this.logMigration(`Config ${key} = ${defaultValue}`);
                    correcciones++;
                }
            }

            return correcciones;
        }

        cleanCorruptedData(datos) {
            let correcciones = 0;

            // Limpiar productos duplicados por ID
            if (datos.productos && Array.isArray(datos.productos)) {
                const uniqueProducts = [];
                const seenIds = new Set();

                datos.productos.forEach(producto => {
                    if (producto && producto.id && !seenIds.has(producto.id)) {
                        seenIds.add(producto.id);
                        uniqueProducts.push(producto);
                    } else if (producto && producto.id) {
                        this.logMigration(`Producto duplicado removido: ${producto.id}`);
                        correcciones++;
                    }
                });

                if (uniqueProducts.length !== datos.productos.length) {
                    datos.productos = uniqueProducts;
                    this.logMigration(`Productos únicos: ${uniqueProducts.length} (${datos.productos.length - uniqueProducts.length} duplicados removidos)`);
                }
            }

            // Limpiar valores NaN, null, undefined
            const cleanData = (obj, path = '') => {
                for (const key in obj) {
                    if (obj.hasOwnProperty(key)) {
                        const currentPath = path ? `${path}.${key}` : key;
                        
                        if (obj[key] === null || obj[key] === undefined) {
                            // Reemplazar null/undefined con valores por defecto según el tipo
                            if (key === 'cantidad' || key === 'stockMinimo') {
                                obj[key] = key === 'cantidad' ? 0 : 1;
                            } else if (typeof obj[key] === 'string') {
                                obj[key] = '';
                            } else if (typeof obj[key] === 'number') {
                                obj[key] = 0;
                            } else if (Array.isArray(obj[key])) {
                                obj[key] = [];
                            } else if (typeof obj[key] === 'object') {
                                obj[key] = {};
                            }
                            this.logMigration(`Valor nulo/indefinido corregido: ${currentPath}`);
                            correcciones++;
                        } else if (typeof obj[key] === 'number' && isNaN(obj[key])) {
                            obj[key] = 0;
                            this.logMigration(`NaN corregido: ${currentPath} = 0`);
                            correcciones++;
                        } else if (typeof obj[key] === 'object' && obj[key] !== null) {
                            cleanData(obj[key], currentPath);
                        }
                    }
                }
            };

            cleanData(datos);

            return correcciones;
        }

        fixDataTypes(datos) {
            let correcciones = 0;

            // Corregir tipos de datos en productos
            if (datos.productos && Array.isArray(datos.productos)) {
                datos.productos.forEach((producto, index) => {
                    // Asegurar que cantidad sea número
                    if (typeof producto.cantidad !== 'number') {
                        const oldVal = producto.cantidad;
                        producto.cantidad = parseInt(producto.cantidad) || 0;
                        this.logMigration(`Producto ${index}: cantidad convertida a número (${oldVal} → ${producto.cantidad})`);
                        correcciones++;
                    }

                    // Asegurar que stockMinimo sea número
                    if (typeof producto.stockMinimo !== 'number') {
                        const oldVal = producto.stockMinimo;
                        producto.stockMinimo = parseInt(producto.stockMinimo) || 1;
                        this.logMigration(`Producto ${index}: stockMinimo convertido a número (${oldVal} → ${producto.stockMinimo})`);
                        correcciones++;
                    }

                    // Asegurar que unidad sea string
                    if (typeof producto.unidad !== 'string') {
                        producto.unidad = String(producto.unidad || 'Pza');
                        this.logMigration(`Producto ${index}: unidad convertida a string`);
                        correcciones++;
                    }
                });
            }

            return correcciones;
        }

        fixDuplicateProducts(datos) {
            let correcciones = 0;

            if (datos.productos && Array.isArray(datos.productos)) {
                const productMap = new Map();
                const duplicates = [];

                // Identificar duplicados
                datos.productos.forEach((producto, index) => {
                    if (producto && producto.id) {
                        if (productMap.has(producto.id)) {
                            duplicates.push({ index, id: producto.id });
                        } else {
                            productMap.set(producto.id, producto);
                        }
                    }
                });

                // Resolver duplicados (mantener el más reciente)
                if (duplicates.length > 0) {
                    const uniqueProducts = Array.from(productMap.values());
                    
                    this.logMigration(`Duplicados resueltos: ${duplicates.length} productos duplicados encontrados y removidos`);
                    correcciones += duplicates.length;
                    
                    datos.productos = uniqueProducts;
                }
            }

            return correcciones;
        }

        logMigration(message) {
            const logEntry = {
                timestamp: new Date().toISOString(),
                message: message
            };
            this.migrationLog.push(logEntry);
            console.log(`📝 ${message}`);
        }

        createDataBackup(originalData) {
            try {
                const timestamp = new Date().toISOString().replace(/[:.]/g, '-');
                const backupKey = `pinfraAlmacenDB_backup_${timestamp}`;
                localStorage.setItem(backupKey, originalData);
                this.logMigration(`💾 Backup creado: ${backupKey}`);
                
                // Limitar número de backups (mantener solo los 5 más recientes)
                this.cleanOldBackups();
                
                return backupKey;
            } catch (error) {
                console.warn('⚠️ No se pudo crear backup:', error);
                return null;
            }
        }

        cleanOldBackups() {
            try {
                const backupKeys = [];
                
                for (let i = 0; i < localStorage.length; i++) {
                    const key = localStorage.key(i);
                    if (key && key.startsWith('pinfraAlmacenDB_backup_')) {
                        backupKeys.push(key);
                    }
                }
                
                // Ordenar por timestamp (más reciente primero)
                backupKeys.sort((a, b) => {
                    const timeA = new Date(a.split('_').slice(2).join('_')).getTime();
                    const timeB = new Date(b.split('_').slice(2).join('_')).getTime();
                    return timeB - timeA;
                });
                
                // Eliminar backups antiguos (mantener solo 5)
                if (backupKeys.length > 5) {
                    const toRemove = backupKeys.slice(5);
                    toRemove.forEach(key => {
                        localStorage.removeItem(key);
                        this.logMigration(`🧹 Backup antiguo removido: ${key}`);
                    });
                }
            } catch (error) {
                console.warn('⚠️ Error limpiando backups antiguos:', error);
            }
        }

        getFixSummary() {
            return {
                fixesApplied: this.fixCount,
                errors: this.errorCount,
                timestamp: new Date().toISOString(),
                version: '2.0-PRO-FIXED',
                migrationLogCount: this.migrationLog.length
            };
        }

        // Método para verificar estado de datos
        checkDataHealth() {
            try {
                const datosGuardados = localStorage.getItem('pinfraAlmacenDB');
                if (!datosGuardados) {
                    return { 
                        healthy: false, 
                        reason: 'No data',
                        score: 0
                    };
                }

                const datos = JSON.parse(datosGuardados);
                const issues = [];
                let score = 100;

                // Verificar estructura básica
                if (!datos.productos || !Array.isArray(datos.productos)) {
                    issues.push('Estructura de productos inválida');
                    score -= 30;
                }

                if (!datos.configuracion || !datos.configuracion.version) {
                    issues.push('Configuración faltante');
                    score -= 10;
                }

                // Verificar productos individuales
                if (datos.productos) {
                    datos.productos.forEach((producto, index) => {
                        if (!producto || !producto.id || !producto.nombre) {
                            issues.push(`Producto ${index} sin ID o nombre`);
                            score -= 5;
                        }
                        
                        if (producto.stock !== undefined) {
                            issues.push(`Producto ${index} usa propiedad 'stock' obsoleta`);
                            score -= 2;
                        }
                        
                        if (typeof producto.cantidad !== 'number') {
                            issues.push(`Producto ${index} cantidad no es número`);
                            score -= 3;
                        }

                        if (!producto.unidad) {
                            issues.push(`Producto ${index} sin unidad definida`);
                            score -= 2;
                        }
                    });
                }

                // Verificar duplicados
                if (datos.productos) {
                    const ids = new Set();
                    const duplicates = datos.productos.filter(producto => {
                        if (ids.has(producto.id)) {
                            return true;
                        }
                        ids.add(producto.id);
                        return false;
                    });
                    
                    if (duplicates.length > 0) {
                        issues.push(`${duplicates.length} productos duplicados encontrados`);
                        score -= duplicates.length * 2;
                    }
                }

                return {
                    healthy: issues.length === 0,
                    healthScore: Math.max(0, score),
                    issues: issues,
                    productCount: datos.productos?.length || 0,
                    providerCount: datos.proveedores?.length || 0,
                    requesterCount: datos.solicitantes?.length || 0,
                    version: datos.configuracion?.version || 'desconocida'
                };
            } catch (error) {
                return {
                    healthy: false,
                    error: error.message,
                    reason: 'Datos corruptos',
                    score: 0
                };
            }
        }

        // Método para exportar reporte de migración
        exportMigrationReport() {
            const report = {
                summary: this.getFixSummary(),
                migrationLog: this.migrationLog,
                dataHealth: this.checkDataHealth(),
                exportTimestamp: new Date().toISOString()
            };

            return report;
        }

        // Resetear sistema de corrección
        reset() {
            this.fixesApplied = false;
            this.fixCount = 0;
            this.errorCount = 0;
            this.migrationLog = [];
            console.log('🔄 Sistema de corrección de datos reiniciado');
        }
    }

    }

// No auto-instanciar ni ejecutar; la inicialización es responsabilidad de main.js

console.log('✅ Data Fix PRO cargado');