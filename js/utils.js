// js/utils.js - Utilidades del sistema CORREGIDAS Y OPTIMIZADAS
console.log('🔧 Cargando utilidades PRO CORREGIDAS...');

// Verificar si ya existe para evitar duplicados
export class ErrorHandler {
    constructor({ sistemaAuditoria = null, uiUtils = null, SystemUtils: systemUtils = null } = {}) {
            this.debug = true;
            this.errorCount = 0;
            this.maxErrors = 50;
            this.errorLog = [];
            this.initialized = false;
            this.sistemaAuditoria = sistemaAuditoria;
            this.uiUtils = uiUtils;
            this.SystemUtils = systemUtils;
        }

        initialize() {
            if (this.initialized) return;
            
            // Configurar global error handler
            if (typeof window !== 'undefined') {
                window.addEventListener('error', (event) => {
                this.handleGlobalError(event.error, 'Global');
            });
                
                window.addEventListener('unhandledrejection', (event) => {
                this.handleGlobalError(event.reason, 'Unhandled Promise');
            });
            }
            
            this.initialized = true;
            console.log('✅ ErrorHandler inicializado');
        }

        handleGlobalError(error, context = 'Sistema') {
            this.errorCount++;
            
            // Crear objeto de error estructurado
            const errorObj = {
                id: 'err_' + Date.now(),
                timestamp: new Date().toISOString(),
                context: context,
                message: error?.message || 'Error desconocido',
                stack: error?.stack,
                errorCount: this.errorCount,
                userAgent: (typeof navigator !== 'undefined') ? navigator.userAgent : 'node',
                url: (typeof window !== 'undefined' && window.location) ? window.location.href : null
            };
            
            this.errorLog.push(errorObj);
            
            console.error(`❌ Error en ${context}:`, error);
            
            // Prevenir spam de errores
            if (this.errorCount > this.maxErrors) {
                console.warn('⚠️ Límite de errores alcanzado, silenciando...');
                return {
                    success: false,
                    error: 'Límite de errores excedido',
                    context: context,
                    timestamp: new Date().toISOString()
                };
            }
            
            if (this.debug) {
                this.showErrorNotification(error?.message || 'Error desconocido', context);
            }
            
            // Registrar en auditoría si está disponible
            const auditoria = this.sistemaAuditoria || (this.SystemUtils && this.SystemUtils._deps && this.SystemUtils._deps.sistemaAuditoria) || null;
            if (auditoria && typeof auditoria.registrar === 'function') {
                auditoria.registrar('ERROR_SISTEMA', `Error en ${context}: ${error?.message || 'Error desconocido'}`, 'error');
            }
            
            return {
                success: false,
                error: error?.message || 'Error desconocido',
                context: context,
                timestamp: new Date().toISOString(),
                errorCount: this.errorCount
            };
        }

        showErrorNotification(message, title = 'Error') {
            // Usar UIUtils si está disponible
            const uiUtils = this.uiUtils || (this.SystemUtils && this.SystemUtils._deps && this.SystemUtils._deps.uiUtils) || null;
            const systemUtils = this.SystemUtils || (this.SystemUtils && this.SystemUtils._deps && this.SystemUtils._deps.SystemUtils) || null;
            if (uiUtils && uiUtils.showToast) {
                uiUtils.showToast(`${title}: ${message}`, 'error');
            } else if (systemUtils && systemUtils.showNotification) {
                systemUtils.showNotification(`${title}: ${message}`, 'error');
            } else {
                // Fallback a console solamente
                console.error(`📢 ${title}: ${message}`);
            }
        }

        logOperation(operation, data = null) {
            if (this.debug) {
                console.log(`📝 ${operation}:`, data);
            }
            
            // Registrar operación en auditoría si está disponible
            const auditoria = this.sistemaAuditoria || (this.SystemUtils && this.SystemUtils._deps && this.SystemUtils._deps.sistemaAuditoria) || null;
            if (auditoria && operation.includes('CRITICAL')) {
                auditoria.registrar('OPERACION_SISTEMA', `${operation} - Datos: ${JSON.stringify(data).substring(0, 100)}`, 'info');
            }
        }

        resetErrorCount() {
            this.errorCount = 0;
            console.log('🔄 Contador de errores reiniciado');
        }

        getErrorReport() {
            return {
                totalErrors: this.errorCount,
                recentErrors: this.errorLog.slice(-10),
                timestamp: new Date().toISOString(),
                systemHealth: this.getSystemHealth()
            };
        }

        getSystemHealth() {
            return {
                errorRate: this.errorCount,
                localStorage: this.testLocalStorage(),
                memory: performance.memory ? {
                    used: Math.round(performance.memory.usedJSHeapSize / 1048576),
                    total: Math.round(performance.memory.totalJSHeapSize / 1048576)
                } : null,
                userAgent: navigator.userAgent
            };
        }

        testLocalStorage() {
            try {
                const test = 'test';
                localStorage.setItem(test, test);
                localStorage.removeItem(test);
                return true;
            } catch (e) {
                return false;
            }
        }

        clearErrorLog() {
            const count = this.errorLog.length;
            this.errorLog = [];
            this.errorCount = 0;
            console.log(`🧹 Registro de errores limpiado: ${count} registros eliminados`);
            return count;
        }

        // Destructor para limpieza
        destroy() {
            this.errorLog = [];
            this.errorCount = 0;
            this.initialized = false;
        }
    }

// Utilidades generales CORREGIDAS (sin bucles)
const SystemUtils = {
        _deps: {
            uiUtils: null,
            sistemaAuditoria: null,
            ErrorHandler: null
        },
        setDependencies({ uiUtils = null, sistemaAuditoria = null, ErrorHandler = null } = {}) {
            if (uiUtils) this._deps.uiUtils = uiUtils;
            if (sistemaAuditoria) this._deps.sistemaAuditoria = sistemaAuditoria;
            if (ErrorHandler) this._deps.ErrorHandler = ErrorHandler;
        },
        // ===== GENERACIÓN DE IDs =====
        generateId: function(prefix = '') {
            const timestamp = Date.now().toString(36);
            const random = Math.random().toString(36).substr(2, 9);
            return `${prefix}${timestamp}_${random}`.toUpperCase();
        },

        // ===== MANEJO DE FECHAS =====
        formatDate: function(date = new Date(), includeTime = false) {
            if (!(date instanceof Date)) {
                date = new Date(date);
            }
            
            if (includeTime) {
                return date.toLocaleString('es-MX', {
                    year: 'numeric',
                    month: '2-digit',
                    day: '2-digit',
                    hour: '2-digit',
                    minute: '2-digit',
                    second: '2-digit'
                });
            } else {
                return date.toISOString().split('T')[0];
            }
        },

        parseDate: function(dateString) {
            if (!dateString) return new Date();
            const date = new Date(dateString);
            return isNaN(date.getTime()) ? new Date() : date;
        },

        // ===== VALIDACIONES =====
        isValidEmail: function(email) {
            if (!email || typeof email !== 'string') return false;
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            return emailRegex.test(email.trim());
        },

        isValidPhone: function(phone) {
            if (!phone) return false;
            const phoneRegex = /^[\+]?[1-9][\d]{0,15}$/;
            return phoneRegex.test(phone.replace(/[\s\-\(\)]/g, ''));
        },

        isValidMexicanCP: function(cp) {
            if (!cp) return false;
            const cpStr = String(cp).trim();
            return /^\d{5}$/.test(cpStr);
        },

        isNumeric: function(value) {
            if (typeof value === 'number') return true;
            if (typeof value !== 'string') return false;
            return !isNaN(value) && !isNaN(parseFloat(value));
        },

        // ===== SANITIZACIÓN Y SEGURIDAD =====
        escapeHtml: function(text) {
            if (!text) return '';
            if (typeof text !== 'string') {
                text = String(text);
            }
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        },

        sanitizeForTextContent: function(unsafe) {
            if (typeof unsafe !== 'string') return String(unsafe);
            const div = document.createElement('div');
            div.textContent = unsafe;
            return div.innerHTML;
        },

        // ===== MANEJO DE ARCHIVOS =====
        downloadFile: function(content, filename, type = 'text/plain') {
            try {
                const blob = new Blob([content], { type: type });
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = filename;
                a.style.display = 'none';
                document.body.appendChild(a);
                a.click();
                document.body.removeChild(a);
                URL.revokeObjectURL(url);
                
                // Registrar descarga
                    const auditoria = SystemUtils._deps.sistemaAuditoria || null;
                if (auditoria && typeof auditoria.registrar === 'function') {
                    auditoria.registrar('ARCHIVO_DESCARGADO', `Archivo: ${filename}`, 'info');
                }
                
                return true;
            } catch (error) {
                console.error('❌ Error descargando archivo:', error);
                
                const eh = SystemUtils._deps.ErrorHandler || null;
                if (eh && typeof eh.handleGlobalError === 'function') {
                    eh.handleGlobalError(error, 'Descargar Archivo');
                }
                
                return false;
            }
        },

        readFile: function(file) {
            return new Promise((resolve, reject) => {
                if (!file) {
                    reject(new Error('No se proporcionó archivo'));
                    return;
                }

                const reader = new FileReader();
                reader.onload = (e) => resolve(e.target.result);
                reader.onerror = (error) => reject(error);
                reader.readAsText(file);
            });
        },

        readFileAsArrayBuffer: function(file) {
            return new Promise((resolve, reject) => {
                if (!file) {
                    reject(new Error('No se proporcionó archivo'));
                    return;
                }

                const reader = new FileReader();
                reader.onload = (e) => resolve(e.target.result);
                reader.onerror = (error) => reject(error);
                reader.readAsArrayBuffer(file);
            });
        },

        getFileExtension: function(filename) {
            if (!filename) return '';
            return filename.slice((filename.lastIndexOf('.') - 1 >>> 0) + 2).toLowerCase();
        },

        // ===== NOTIFICACIONES (SIN BUCLE) =====
        showNotification: function(message, type = 'info') {
            console.log(`📢 ${type.toUpperCase()}: ${message}`);
            
            // Usar UIUtils si está disponible (evitar bucle)
            const uiUtils = SystemUtils._deps.uiUtils || null;
            if (uiUtils && typeof uiUtils.showToast === 'function') {
                uiUtils.showToast(message, type);
                return;
            }
            
            // Fallback directo al DOM
            const toast = document.getElementById('toast');
            if (toast) {
                toast.textContent = message;
                toast.className = 'toast';
                
                const colors = {
                    success: '#10b981',
                    error: '#ef4444',
                    warning: '#f59e0b',
                    info: '#3b82f6'
                };
                
                toast.style.background = colors[type] || colors.info;
                toast.style.color = 'white';
                toast.style.padding = '12px 20px';
                toast.style.borderRadius = '4px';
                toast.style.position = 'fixed';
                toast.style.top = '20px';
                toast.style.right = '20px';
                toast.style.zIndex = '10000';
                toast.style.boxShadow = '0 4px 6px rgba(0,0,0,0.1)';
                toast.style.maxWidth = '400px';
                toast.style.wordWrap = 'break-word';
                
                toast.classList.remove('hidden');
                
                setTimeout(() => {
                    toast.classList.add('hidden');
                }, 4000);
            } else {
                // Fallback final: console
                console.log(`[${type.toUpperCase()}] ${message}`);
            }
        },

        // ===== VERIFICACIONES DEL SISTEMA =====
        isLocalStorageSupported: function() {
            try {
                const test = 'test';
                localStorage.setItem(test, test);
                localStorage.removeItem(test);
                return true;
            } catch (e) {
                return false;
            }
        },

        isSessionStorageSupported: function() {
            try {
                const test = 'test';
                sessionStorage.setItem(test, test);
                sessionStorage.removeItem(test);
                return true;
            } catch (e) {
                return false;
            }
        },

        isOnline: function() {
            return navigator.onLine;
        },

        // ===== MANEJO DE DATOS =====
        deepClone: function(obj) {
            if (obj === null || typeof obj !== 'object') return obj;
            if (obj instanceof Date) return new Date(obj.getTime());
            if (obj instanceof Array) return obj.map(item => this.deepClone(item));
            if (obj instanceof Object) {
                const clonedObj = {};
                for (const key in obj) {
                    if (obj.hasOwnProperty(key)) {
                        clonedObj[key] = this.deepClone(obj[key]);
                    }
                }
                return clonedObj;
            }
        },

        isEmpty: function(obj) {
            if (obj === null || obj === undefined) return true;
            if (Array.isArray(obj)) return obj.length === 0;
            if (typeof obj === 'object') return Object.keys(obj).length === 0;
            if (typeof obj === 'string') return obj.trim().length === 0;
            return false;
        },

        pick: function(obj, keys) {
            return keys.reduce((acc, key) => {
                if (obj && obj.hasOwnProperty(key)) {
                    acc[key] = obj[key];
                }
                return acc;
            }, {});
        },

        omit: function(obj, keys) {
            const result = { ...obj };
            keys.forEach(key => delete result[key]);
            return result;
        },

        merge: function(target, source) {
            return { ...target, ...source };
        },

        // ===== FORMATO Y CONVERSIÓN =====
        formatNumber: function(number, decimals = 0) {
            if (isNaN(number) || number === null || number === undefined) {
                return '0';
            }
            return new Intl.NumberFormat('es-MX', {
                minimumFractionDigits: decimals,
                maximumFractionDigits: decimals
            }).format(number);
        },

        formatBytes: function(bytes, decimals = 2) {
            if (bytes === 0) return '0 Bytes';
            
            const k = 1024;
            const dm = decimals < 0 ? 0 : decimals;
            const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB'];
            
            const i = Math.floor(Math.log(bytes) / Math.log(k));
            
            return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
        },

        capitalize: function(text) {
            if (!text) return '';
            if (typeof text !== 'string') {
                text = String(text);
            }
            return text.charAt(0).toUpperCase() + text.slice(1).toLowerCase();
        },

        truncate: function(text, length = 50, suffix = '...') {
            if (!text || text.length <= length) return text;
            return text.substr(0, length) + suffix;
        },

        slugify: function(text) {
            if (!text) return '';
            return text
                .toLowerCase()
                .trim()
                .replace(/[^\w\s-]/g, '')
                .replace(/[\s_-]+/g, '-')
                .replace(/^-+|-+$/g, '');
        },

        // ===== FUNCIONES DE PERFORMANCE =====
        debounce: function(func, wait, immediate = false) {
            let timeout;
            return function executedFunction(...args) {
                const later = () => {
                    timeout = null;
                    if (!immediate) func(...args);
                };
                const callNow = immediate && !timeout;
                clearTimeout(timeout);
                timeout = setTimeout(later, wait);
                if (callNow) func(...args);
            };
        },

        throttle: function(func, limit) {
            let inThrottle;
            return function(...args) {
                if (!inThrottle) {
                    func.apply(this, args);
                    inThrottle = true;
                    setTimeout(() => inThrottle = false, limit);
                }
            };
        },

        sleep: function(ms) {
            return new Promise(resolve => setTimeout(resolve, ms));
        },

        measurePerformance: async function(name, operation) {
            const start = performance.now();
            const result = await operation();
            const end = performance.now();
            
            console.log(`⏱️ ${name}: ${(end - start).toFixed(2)}ms`);
            return result;
        },

        // ===== UTILIDADES DEL NAVEGADOR =====
        getUrlParams: function() {
            const params = {};
            if (typeof window === 'undefined' || !window.location) return params;
            const urlParams = new URLSearchParams(window.location.search || '');
            for (const [key, value] of urlParams) {
                params[key] = value;
            }
            return params;
        },

        updateUrlParams: function(params) {
            if (typeof window === 'undefined' || !window.location) return;
            const urlParams = new URLSearchParams(window.location.search || '');
            Object.entries(params).forEach(([key, value]) => {
                if (value === null || value === undefined) {
                    urlParams.delete(key);
                } else {
                    urlParams.set(key, value);
                }
            });
            const newUrl = window.location.pathname + '?' + urlParams.toString();
            if (typeof window !== 'undefined' && window.history && typeof window.history.replaceState === 'function') {
                window.history.replaceState({}, '', newUrl);
            }
        },

        isMobile: function() {
            if (typeof navigator === 'undefined') return false;
            return /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(navigator.userAgent);
        },

        isTouchDevice: function() {
            if (typeof window === 'undefined') return false;
            return ('ontouchstart' in window) || (typeof navigator !== 'undefined' && navigator.maxTouchPoints > 0);
        },

        // ===== CLIPBOARD =====
        copyToClipboard: async function(text) {
            try {
                await navigator.clipboard.writeText(text);
                this.showNotification('Texto copiado al portapapeles', 'success');
                return true;
            } catch (error) {
                console.error('❌ Error copiando al portapapeles:', error);
                
                // Fallback para navegadores antiguos
                const textArea = document.createElement('textarea');
                textArea.value = text;
                textArea.style.position = 'fixed';
                textArea.style.left = '-999999px';
                textArea.style.top = '-999999px';
                document.body.appendChild(textArea);
                textArea.focus();
                textArea.select();
                
                try {
                    document.execCommand('copy');
                    this.showNotification('Texto copiado al portapapeles', 'success');
                    return true;
                } catch (fallbackError) {
                    console.error('❌ Error en fallback de copiado:', fallbackError);
                    return false;
                } finally {
                    document.body.removeChild(textArea);
                }
            }
        },

        // ===== VALIDACIÓN DE URLs =====
        isValidUrl: function(string) {
            try {
                new URL(string);
                return true;
            } catch (_) {
                return false;
            }
        },

        // ===== GENERACIÓN DE CÓDIGOS =====
        generateBarcode: function(prefix = 'PIN') {
            const timestamp = Date.now().toString();
            const random = Math.random().toString(36).substr(2, 6).toUpperCase();
            return `${prefix}${timestamp.substr(-6)}${random}`;
        },

        // ===== CÁLCULO DE FECHAS =====
        dateDiff: function(date1, date2, unit = 'days') {
            const d1 = new Date(date1);
            const d2 = new Date(date2);
            const diffTime = Math.abs(d2 - d1);
            
            switch(unit) {
                case 'days':
                    return Math.ceil(diffTime / (1000 * 60 * 60 * 24));
                case 'hours':
                    return Math.ceil(diffTime / (1000 * 60 * 60));
                case 'minutes':
                    return Math.ceil(diffTime / (1000 * 60));
                default:
                    return diffTime;
            }
        },

        addDays: function(date, days) {
            const result = new Date(date);
            result.setDate(result.getDate() + days);
            return result;
        },

        // ===== LIMPIEZA DE DATOS TEMPORALES =====
        clearTemporaryData: function() {
            try {
                const keysToRemove = [];
                for (let i = 0; i < localStorage.length; i++) {
                    const key = localStorage.key(i);
                    if (key && (key.startsWith('temp_') || key.includes('_backup') || key.includes('_cache'))) {
                        keysToRemove.push(key);
                    }
                }
                
                keysToRemove.forEach(key => {
                    localStorage.removeItem(key);
                });
                
                console.log(`🧹 Datos temporales limpiados: ${keysToRemove.length} elementos`);
                return keysToRemove.length;
            } catch (error) {
                console.error('❌ Error limpiando datos temporales:', error);
                return 0;
            }
        },

        // ===== DESTRUCTOR PARA LIMPIEZA =====
        destroy: function() {
            // Limpiar cualquier recurso si es necesario
            console.log('🧹 SystemUtils limpiado');
        }
    };

// Export SystemUtils
export { SystemUtils };

// showToast uses SystemUtils from main.js to show notifications
export const showToast = function(message, type = 'info') {
    if (typeof SystemUtils !== 'undefined' && typeof SystemUtils.showNotification === 'function') {
        SystemUtils.showNotification(message, type);
    } else {
        console.log(`[${type.toUpperCase()}] ${message}`);
    }
};

console.log('✅ Utilidades PRO CORREGIDAS cargadas correctamente');

// Compatibilidad CommonJS para tests
// ESM exports already provided.
// We exported SystemUtils earlier; ErrorHandler is exported via class declaration above.

// CommonJS fallback
// ES Modules only - removing CommonJS fallback now that project is ESM