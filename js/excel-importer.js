// js/excel-importer.js - Importador OPTIMIZADO con Web Worker
console.log('📊 Cargando Excel Importer OPTIMIZADO...');
// Import vendor module so jest.mock('../vendor/xlsx.full.min.js') in tests works
import * as VendorXLSX from '../vendor/xlsx.full.min.js';

// Resolve XLSX for runtime: prefer vendor import, then globalThis
let XLSX = (typeof VendorXLSX !== 'undefined' && Object.keys(VendorXLSX).length > 0)
    ? VendorXLSX
    : (typeof global !== 'undefined' && typeof global.XLSX !== 'undefined')
        ? global.XLSX
        : (typeof globalThis !== 'undefined' ? globalThis.XLSX : undefined);

// Ensure globalThis.XLSX is available for legacy code/tests
// NOTE: Do not auto-assign `globalThis.XLSX` here; prefer to rely on runtime global
// or vendor import fallback at the call sites. Tests explicitly manipulate `global.XLSX`.

// Export ExcelImporter class
export class ExcelImporter {
        constructor() {
            this.isInitialized = false;
            this.importHistory = [];
            this.worker = null;
            this.initializeWorker();
        }

        initializeWorker() {
            // DETECCIÓN DE PROTOCOLO FILE:// - CORRECCIÓN APLICADA
            if (typeof window !== 'undefined' && window.location && window.location.protocol === 'file:') {
                console.warn('⚠️ Web Workers no disponibles en file://, usando procesamiento en hilo principal');
                this.worker = null;
                return;
            }
            
            if (typeof Worker !== 'undefined') {
                try {
                    // Use classic worker; excel-worker imports UMD vendor with importScripts
                    this.worker = new Worker('js/excel-worker.js');
                    this.worker.onmessage = this.handleWorkerMessage.bind(this);
                    this.worker.onerror = this.handleWorkerError.bind(this);
                    console.log('✅ Web Worker para Excel inicializado');
                } catch (error) {
                    console.warn('⚠️ No se pudo inicializar Web Worker:', error);
                    this.worker = null;
                }
            } else {
                console.warn('⚠️ Web Workers no soportados, usando procesamiento en hilo principal');
                this.worker = null;
            }
        }

        handleWorkerMessage(e) {
            const { type, data, error } = e.data;
            
            switch (type) {
                case 'PARSE_SUCCESS':
                    this.onImportSuccess(data);
                    break;
                case 'VALIDATION_SUCCESS':
                    this.onValidationSuccess(data);
                    break;
                case 'ERROR':
                    this.onImportError(error);
                    break;
                default:
                    console.warn('⚠️ Mensaje de worker desconocido:', type);
            }
        }

        handleWorkerError(error) {
            console.error('❌ Error en Web Worker:', error);
            this.onImportError('Error en el procesamiento del archivo');
        }

        initialize() {
            if (this.isInitialized) return true;

            // For tests and runtime: require a global XLSX instance explicitly.
            // If globalThis.XLSX is present, use it; otherwise, initialization fails.
                const hasGlobalXLSX = ((typeof global !== 'undefined' && typeof global.XLSX !== 'undefined') || (typeof globalThis !== 'undefined' && typeof globalThis.XLSX !== 'undefined'));
                if (!hasGlobalXLSX) {
                    this.isInitialized = false;
                    return false;
                }

            // If vendor import exists and global doesn't, it's not considered enough for initialization.
            this.isInitialized = true;
            console.log('✅ Importador Excel inicializado (OPTIMIZADO)');
            return true;
        }

        async importFromFile(file) {
            if (!this.initialize()) {
                throw new Error('Biblioteca XLSX no disponible');
            }

            return new Promise((resolve, reject) => {
                const reader = new FileReader();
                
                reader.onload = async (e) => {
                    try {
                        console.log('📊 Procesando archivo Excel...');
                        const arrayBuffer = e.target.result;
                        
                        if (this.worker) {
                            // Usar Web Worker para procesamiento no bloqueante
                            this.currentResolve = resolve;
                            this.currentReject = reject;
                            this.worker.postMessage({
                                type: 'PARSE_EXCEL',
                                data: arrayBuffer
                            }, [arrayBuffer]);
                        } else {
                            // Fallback a procesamiento en hilo principal
                            const result = await this.processInMainThread(arrayBuffer);
                            resolve(result);
                        }
                        
                    } catch (error) {
                        console.error('❌ Error procesando Excel:', error);
                        reject(error);
                    }
                };
                
                reader.onerror = (error) => {
                    console.error('❌ Error leyendo archivo:', error);
                    reject(new Error('Error leyendo archivo'));
                };
                
                reader.readAsArrayBuffer(file);
            });
        }

        async importFromBuffer(arrayBuffer) {
            if (!this.initialize()) {
                throw new Error('Biblioteca XLSX no disponible');
            }

            if (this.worker) {
                return new Promise((resolve, reject) => {
                    this.currentResolve = resolve;
                    this.currentReject = reject;
                    this.worker.postMessage({
                        type: 'PARSE_EXCEL',
                        data: arrayBuffer
                    }, [arrayBuffer]);
                });
            } else {
                return this.processInMainThread(arrayBuffer);
            }
        }

        async processInMainThread(arrayBuffer) {
            try {
                console.log('🔧 Procesando Excel en hilo principal...');
                const data = new Uint8Array(arrayBuffer);
                // If globalThis.XLSX is present, prefer it (tests set global.XLSX)
                const runtimeXLSX = ((typeof global !== 'undefined' && typeof global.XLSX !== 'undefined') ? global.XLSX : (typeof globalThis !== 'undefined' && typeof globalThis.XLSX !== 'undefined') ? globalThis.XLSX : (typeof XLSX !== 'undefined' ? XLSX : undefined));
                if (!runtimeXLSX || !runtimeXLSX.read) throw new Error('XLSX no disponible para parsear');
                const workbook = runtimeXLSX.read(data, { type: 'array' });
                
                const result = {
                    productos: this.processProductSheet(workbook),
                    usuarios: this.processUserSheet(workbook),
                    proveedores: this.processProviderSheet(workbook),
                    metadata: {
                        importDate: new Date().toISOString(),
                        sheets: workbook.SheetNames,
                        processedIn: 'main-thread'
                    }
                };
                
                this.recordImport(result);
                return result;
                
            } catch (error) {
                console.error('❌ Error procesando Excel en hilo principal:', error);
                throw new Error(`Error procesando archivo Excel: ${error.message}`);
            }
        }

        onImportSuccess(result) {
            if (this.currentResolve) {
                this.recordImport(result);
                this.currentResolve(result);
                this.clearCurrentCallbacks();
            }
        }

        onValidationSuccess(data) {
            // Para futuras validaciones adicionales
            console.log('✅ Datos validados correctamente');
        }

        onImportError(error) {
            if (this.currentReject) {
                this.currentReject(new Error(error));
                this.clearCurrentCallbacks();
            }
        }

        clearCurrentCallbacks() {
            this.currentResolve = null;
            this.currentReject = null;
        }

        recordImport(result) {
            const importRecord = {
                timestamp: new Date().toISOString(),
                results: {
                    productos: result.productos.length,
                    usuarios: result.usuarios.length,
                    proveedores: result.proveedores.length
                },
                metadata: result.metadata
            };
            
            this.importHistory.unshift(importRecord);
            
            // Mantener solo los últimos 50 registros
            if (this.importHistory.length > 50) {
                this.importHistory = this.importHistory.slice(0, 50);
            }
            
            console.log('📝 Importación registrada en historial');
        }

        // ========== PROCESAMIENTO DE HOJAS (Fallback) ==========
        processProductSheet(workbook) {
            const sheetName = this.findSheetByName(workbook, ['Productos', 'productos', 'Hoja1', 'Sheet1']);
            if (!sheetName) {
                console.warn('⚠️ No se encontró hoja de productos');
                return [];
            }

            const worksheet = workbook.Sheets[sheetName];
            const jsonData = XLSX.utils.sheet_to_json(worksheet, { header: 1 });
            
            console.log('📋 Procesando hoja de productos:', jsonData.length, 'filas');
            
            if (jsonData.length < 2) {
                console.warn('⚠️ Hoja de productos vacía o sin datos');
                return [];
            }
            
            const headers = jsonData[0].map(h => h ? String(h).trim().toLowerCase() : '');
            const rows = jsonData.slice(1);
            
            const productos = [];
            let skippedRows = 0;
            
            rows.forEach((row, index) => {
                try {
                    const producto = this.createProductFromRow(row, headers, index);
                    if (producto && this.validateProduct(producto)) {
                        productos.push(producto);
                    } else {
                        skippedRows++;
                    }
                } catch (error) {
                    console.warn(`⚠️ Error en fila ${index + 2} de productos:`, error);
                    skippedRows++;
                }
            });
            
            if (skippedRows > 0) {
                console.warn(`⚠️ Se omitieron ${skippedRows} filas de productos`);
            }
            
            console.log(`📦 Productos procesados: ${productos.length}`);
            return productos;
        }

        createProductFromRow(row, headers, index) {
            const getValue = (possibleNames) => {
                const colIndex = this.findColumnIndex(headers, possibleNames);
                return colIndex >= 0 && colIndex < row.length ? String(row[colIndex] || '').trim() : '';
            };
            
            const id = getValue(['id', 'código', 'codigo']) || `PROD_${Date.now()}_${index}`;
            const nombre = getValue(['nombre', 'nombre de producto', 'producto']) || 'Producto sin nombre';
            
            if (!id && !nombre) {
                return null;
            }
            
            return {
                id: id.toUpperCase(),
                nombre: this.sanitizeString(nombre),
                descripcion: this.sanitizeString(getValue(['descripción', 'descripcion', 'detalle'])),
                marca: this.sanitizeString(getValue(['marca', 'fabricante'])),
                categoria: this.capitalizeFirst(getValue(['categoría', 'categoria', 'tipo']) || 'Limpieza'),
                cantidad: this.parseNumber(getValue(['cantidad', 'stock', 'existencia'])),
                unidad: this.sanitizeString(getValue(['unidad', 'medida', 'um']) || 'Pza'),
                stockMinimo: this.parseNumber(getValue(['stock mínimo', 'stock minimo', 'mínimo'])) || 1,
                fechaCreacion: new Date().toISOString(),
                fechaImportacion: new Date().toISOString(),
                fuente: 'excel_import'
            };
        }

        validateProduct(producto) {
            return producto.id && 
                   producto.nombre && 
                   producto.unidad &&
                   typeof producto.cantidad === 'number' &&
                   producto.cantidad >= 0 &&
                   typeof producto.stockMinimo === 'number' &&
                   producto.stockMinimo >= 1;
        }

        processUserSheet(workbook) {
            const sheetName = this.findSheetByName(workbook, ['Usuarios', 'usuarios', 'Solicitantes', 'solicitantes', 'Hoja2', 'Sheet2']);
            if (!sheetName) {
                console.warn('⚠️ No se encontró hoja de usuarios/solicitantes');
                return [];
            }

            const worksheet = workbook.Sheets[sheetName];
            const jsonData = XLSX.utils.sheet_to_json(worksheet, { header: 1 });
            
            if (jsonData.length < 2) return [];
            
            const headers = jsonData[0].map(h => h ? String(h).trim().toLowerCase() : '');
            const rows = jsonData.slice(1);
            
            const usuarios = [];
            
            rows.forEach((row, index) => {
                try {
                    const usuario = this.createUserFromRow(row, headers, index);
                    if (usuario && this.validateUser(usuario)) {
                        usuarios.push(usuario);
                    }
                } catch (error) {
                    console.warn(`⚠️ Error en fila ${index + 2} de usuarios:`, error);
                }
            });
            
            console.log(`👥 Usuarios procesados: ${usuarios.length}`);
            return usuarios;
        }

        createUserFromRow(row, headers, index) {
            const getValue = (possibleNames) => {
                const colIndex = this.findColumnIndex(headers, possibleNames);
                return colIndex >= 0 && colIndex < row.length ? String(row[colIndex] || '').trim() : '';
            };
            
            const id = getValue(['id', 'código', 'codigo']) || `USER_${Date.now()}_${index}`;
            const nombre = getValue(['nombre', 'usuario', 'empleado']) || 'Usuario sin nombre';
            
            if (!id && !nombre) return null;
            
            return {
                id: id.toUpperCase(),
                nombre: this.sanitizeString(nombre),
                rol: this.sanitizeString(getValue(['rol', 'puesto', 'cargo']) || 'Auxiliar de Intendencia'),
                turno: this.capitalizeFirst(getValue(['turno', 'horario']) || 'Matutino'),
                area: this.sanitizeString(getValue(['área', 'area', 'departamento']) || 'Servicios Generales'),
                ubicacion: this.sanitizeString(getValue(['ubicación', 'ubicacion', 'sucursal']) || ''),
                fechaCreacion: new Date().toISOString(),
                fechaImportacion: new Date().toISOString(),
                fuente: 'excel_import'
            };
        }

        validateUser(usuario) {
            return usuario.id && usuario.nombre;
        }

        processProviderSheet(workbook) {
            const sheetName = this.findSheetByName(workbook, ['Proveedores', 'proveedores', 'Hoja3', 'Sheet3']);
            if (!sheetName) {
                console.warn('⚠️ No se encontró hoja de proveedores');
                return [];
            }

            const worksheet = workbook.Sheets[sheetName];
            const jsonData = XLSX.utils.sheet_to_json(worksheet, { header: 1 });
            
            if (jsonData.length < 2) return [];
            
            const headers = jsonData[0].map(h => h ? String(h).trim().toLowerCase() : '');
            const rows = jsonData.slice(1);
            
            const proveedores = [];
            
            rows.forEach((row, index) => {
                try {
                    const proveedor = this.createProviderFromRow(row, headers, index);
                    if (proveedor && this.validateProvider(proveedor)) {
                        proveedores.push(proveedor);
                    }
                } catch (error) {
                    console.warn(`⚠️ Error en fila ${index + 2} de proveedores:`, error);
                }
            });
            
            console.log(`🏢 Proveedores procesados: ${proveedores.length}`);
            return proveedores;
        }

        createProviderFromRow(row, headers, index) {
            const getValue = (possibleNames) => {
                const colIndex = this.findColumnIndex(headers, possibleNames);
                return colIndex >= 0 && colIndex < row.length ? String(row[colIndex] || '').trim() : '';
            };
            
            const id = getValue(['id', 'código', 'codigo']) || `PROV_${Date.now()}_${index}`;
            const nombre = getValue(['nombre', 'proveedor', 'empresa']) || 'Proveedor sin nombre';
            
            if (!id && !nombre) return null;
            
            const email = getValue(['email', 'correo', 'mail']);
            
            return {
                id: id.toUpperCase(),
                nombre: this.sanitizeString(nombre),
                telefono: this.sanitizeString(getValue(['teléfono', 'telefono', 'phone']) || ''),
                email: this.validateEmail(email) ? email : '',
                direccion: this.sanitizeString(getValue(['dirección', 'direccion', 'address']) || ''),
                fechaCreacion: new Date().toISOString(),
                fechaImportacion: new Date().toISOString(),
                fuente: 'excel_import'
            };
        }

        validateProvider(proveedor) {
            return proveedor.id && proveedor.nombre;
        }

        // ========== UTILIDADES ==========
        findSheetByName(workbook, possibleNames) {
            // Buscar por nombre exacto
            for (const name of possibleNames) {
                const found = workbook.SheetNames.find(sheet => 
                    sheet.toLowerCase() === name.toLowerCase()
                );
                if (found) return found;
            }
            
            // Buscar por coincidencia parcial
            for (const sheetName of workbook.SheetNames) {
                const lowerSheetName = sheetName.toLowerCase();
                for (const name of possibleNames) {
                    if (lowerSheetName.includes(name.toLowerCase())) {
                        return sheetName;
                    }
                }
            }
            
            // Usar primera hoja como fallback
            return workbook.SheetNames.length > 0 ? workbook.SheetNames[0] : null;
        }

        findColumnIndex(headers, possibleNames) {
            for (const name of possibleNames) {
                const index = headers.findIndex(header => 
                    header && header.toLowerCase().includes(name.toLowerCase())
                );
                if (index !== -1) return index;
            }
            return -1;
        }

        sanitizeString(str) {
            if (typeof str !== 'string') return '';
            let s = str;
            // Remove <script> blocks and tags, and common XSS keywords like alert, eval, javascript:
            s = s.replace(/<script[\s\S]*?>[\s\S]*?<\/script>/gi, '');
            s = s.replace(/<[^>]*>/g, '');
            s = s.replace(/javascript:/gi, '');
            s = s.replace(/\b(alert|eval|prompt|onerror|onclick|onload)\b/gi, '');
            // Normalize and trim length
            return s.trim().substring(0, 500);
        }

        parseNumber(value) {
            if (!value) return 0;
            let numValue = value;
            
            if (typeof numValue === 'string') {
                numValue = numValue.replace(/[^\d.-]/g, '');
            }
            
            const parsed = parseFloat(numValue);
            return isNaN(parsed) ? 0 : Math.max(0, parsed);
        }

        capitalizeFirst(str) {
            if (!str) return '';
            return str.charAt(0).toUpperCase() + str.slice(1).toLowerCase();
        }

        validateEmail(email) {
            if (!email) return false;
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            return emailRegex.test(email.trim());
        }

        // ========== MÉTODOS PÚBLICOS ADICIONALES ==========
        getImportStats() {
            return {
                totalImports: this.importHistory.length,
                lastImport: this.importHistory[0] || null,
                history: this.importHistory.slice(0, 10),
                summary: this.getImportSummary()
            };
        }

        getImportSummary() {
            const summary = {
                totalProductos: 0,
                totalUsuarios: 0,
                totalProveedores: 0
            };
            
            this.importHistory.forEach(importItem => {
                summary.totalProductos += importItem.results.productos || 0;
                summary.totalUsuarios += importItem.results.usuarios || 0;
                summary.totalProveedores += importItem.results.proveedores || 0;
            });
            
            return summary;
        }

        clearHistory() {
            const count = this.importHistory.length;
            this.importHistory = [];
            console.log(`🧹 Historial de importaciones limpiado: ${count} registros eliminados`);
            return count;
        }

        // ========== DESTRUCTOR ==========
        destroy() {
            if (this.worker) {
                this.worker.terminate();
                this.worker = null;
            }
            this.importHistory = [];
            this.isInitialized = false;
            console.log('🧹 ExcelImporter limpiado correctamente');
        }
    }

    // Export only the class; main.js will instantiate the importer when needed

console.log('✅ Excel Importer OPTIMIZADO cargado');

// Compatibilidad CommonJS para tests
// CommonJS fallback
// ES Modules only - CommonJS removed