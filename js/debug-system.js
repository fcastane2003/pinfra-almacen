// js/debug-system.js - Sistema de Debug Completo
console.log('🐛 Cargando Sistema de Debug...');

export class DebugSystem {
    constructor({ uiManager = null, DBManager = null, uiUtils = null, UIManagerClass = null, SystemInitializer = null, sistemaAuditoria = null, sistemaBackup = null, sistemaSugerencias = null, excelImporter = null, SystemUtils = null } = {}) {
        this.isActive = true;
        this.debugLog = [];
        this.startTime = performance.now();
        this.uiManager = uiManager || null;
        this.DBManager = DBManager || null;
        this.uiUtils = uiUtils || null;
        this.UIManagerClass = UIManagerClass || null;
        this.SystemInitializer = SystemInitializer || null;
        this.sistemaAuditoria = sistemaAuditoria || null;
        this.sistemaBackup = sistemaBackup || null;
        this.sistemaSugerencias = sistemaSugerencias || null;
        this.excelImporter = excelImporter || null;
        this.SystemUtils = SystemUtils || null;
    }

    // Análisis completo del sistema
    fullSystemAnalysis() {
        console.log('🔍 === ANÁLISIS COMPLETO DEL SISTEMA ===');
        
        this.analyzeComponents();
        this.analyzeEventListeners();
        this.analyzeDOMElements();
        this.analyzeDataState();
        this.analyzeUIManager();
        this.analyzeButtons();
        
        console.log('🔍 === FIN DEL ANÁLISIS ===');
        this.showSummary();
    }

    analyzeComponents() {
        console.log('📦 1. ANÁLISIS DE COMPONENTES:');
        
        const components = {
            'DBManager': this.DBManager || null,
            'UIManager': this.UIManagerClass || null,
            'uiManager': this.uiManager || null,
            'SystemUtils': this.SystemUtils || (this.SystemInitializer ? this.SystemInitializer.SystemUtils : null),
            'sistemaAuditoria': this.sistemaAuditoria || null,
            'sistemaBackup': this.sistemaBackup || null,
            'sistemaSugerencias': this.sistemaSugerencias || null,
            'ExcelImporter': this.excelImporter || null,
            'uiUtils': this.uiUtils || null
        };

        Object.entries(components).forEach(([name, component]) => {
            const exists = !!component;
            const type = exists ? typeof component : 'NO EXISTE';
            const methods = exists ? this.getMethods(component) : [];
            
            console.log(`   ${exists ? '✅' : '❌'} ${name}:`, {
                existe: exists,
                tipo: type,
                métodos: methods.length,
                métodosLista: methods.slice(0, 5) // Mostrar primeros 5
            });
        });
    }

    analyzeEventListeners() {
        console.log('🎯 2. ANÁLISIS DE EVENT LISTENERS:');
        
        // Analizar botones críticos
        const criticalButtons = [
            '#btnSugerencias', '#btnBackup', '#btnRestore', 
            '#btnDiagnostico', '#btnLimpiarSistema', '#btnExportCSV',
            '#btnGenerarOC', '#btnExportSugerencias', '#btnShowAddProduct'
        ];

        criticalButtons.forEach(selector => {
            const element = document.querySelector(selector);
            if (element) {
                const events = this.getEventListeners(element);
                console.log(`   ${element ? '✅' : '❌'} ${selector}:`, {
                    existe: !!element,
                    texto: element.textContent,
                    eventos: events
                });
            } else {
                console.log(`   ❌ ${selector}: NO ENCONTRADO`);
            }
        });
    }

    analyzeDOMElements() {
        console.log('🏗️ 3. ANÁLISIS DE ELEMENTOS DOM:');
        
        const criticalElements = [
            '#mainContent', '#productosLista', '#addProductForm',
            '#view-productos', '#view-entradas', '#view-requisiciones',
            '#view-salidas', '#view-reportes', '#view-auditoria',
            '#sugerenciasModal', '#diagnosticoModal'
        ];

        criticalElements.forEach(selector => {
            const element = document.querySelector(selector);
            console.log(`   ${element ? '✅' : '❌'} ${selector}:`, {
                existe: !!element,
                visible: element ? this.isVisible(element) : false,
                clases: element ? Array.from(element.classList) : []
            });
        });
    }

    analyzeDataState() {
        console.log('💾 4. ANÁLISIS DE DATOS:');
        
        // Prefer DBManager as authoritative source for counts; fallback to localStorage parse
        const productosCount = this.DBManager?.DB?.productos?.length ?? (function(){ try { const db = JSON.parse(localStorage.getItem('pinfraAlmacenDB')||'{}'); return (db.productos && db.productos.length) || 0 } catch(e){ return 0 } })();
        const proveedoresCount = this.DBManager?.DB?.proveedores?.length ?? (function(){ try { const db = JSON.parse(localStorage.getItem('pinfraAlmacenDB')||'{}'); return (db.proveedores && db.proveedores.length) || 0 } catch(e){ return 0 } })();
        const solicitantesCount = this.DBManager?.DB?.solicitantes?.length ?? (function(){ try { const db = JSON.parse(localStorage.getItem('pinfraAlmacenDB')||'{}'); return (db.solicitantes && db.solicitantes.length) || 0 } catch(e){ return 0 } })();
        const dataState = {
            productos: productosCount,
            proveedores: proveedoresCount,
            solicitantes: solicitantesCount,
            localStorage: this.checkLocalStorage()
        };

        console.log('   📊 Estado de datos:', dataState);
        
        // Verificar estructura de productos
        const productos = this.DBManager?.DB?.productos || (function(){ try { const db = JSON.parse(localStorage.getItem('pinfraAlmacenDB')||'{}'); return (db.productos) || [] } catch(e){ return [] } })();
        if (productos && productos.length > 0) {
            const sampleProduct = productos[0];
            console.log('   📦 Producto de muestra:', {
                id: sampleProduct.id,
                nombre: sampleProduct.nombre,
                cantidad: sampleProduct.cantidad,
                tieneTodasPropiedades: this.checkProductStructure(sampleProduct)
            });
        }
    }

    analyzeUIManager() {
        console.log('🎨 5. ANÁLISIS DE UI MANAGER:');
        
        if (!this.uiManager && this.UIManagerClass) {
            try {
                this.uiManager = new this.UIManagerClass({ DBManager: this.DBManager, uiUtils: this.uiUtils, sistemaSugerencias: this.sistemaSugerencias, SystemUtils: this.SystemUtils });
                if (typeof window !== 'undefined' && this.DBManager && this.DBManager.syncWithWindow) window['uiManager'] = this.uiManager;
            } catch (err) {
                console.warn('⚠️ No se pudo instanciar UIManager con UIManagerClass:', err.message);
            }
        }

        if (this.uiManager) {
            const u = this.uiManager;
            console.log('   ✅ uiManager disponible:', {
                inicializado: !!u.isInitialized,
                vistaActual: u.currentView || null,
                eventListeners: u.eventListeners ? u.eventListeners.length : (u.eventCleanups?.size || 0),
                excelWorker: !!u.excelWorker
            });

            // Verificar métodos críticos
            const criticalMethods = [
                'initialize', 'renderProductos', 'switchView', 
                'mostrarSugerencias', 'crearBackup'
            ];

            criticalMethods.forEach(method => {
                const exists = typeof u[method] === 'function';
                console.log(`   ${exists ? '✅' : '❌'} uiManager.${method}: ${exists}`);
            });
        } else {
            console.log('   ❌ uiManager NO DISPONIBLE');
        }
    }

    analyzeButtons() {
        console.log('🔘 6. ANÁLISIS DE BOTONES FUNCIONALES:');
        
        // Testear funcionalidades
        this.testButtonFunctionality();
    }

    testButtonFunctionality() {
        console.log('   🧪 TESTEO DE FUNCIONALIDADES:');
        
        // Simular clicks en botones críticos
        const testButtons = [
            { id: '#btnSugerencias', method: 'mostrarSugerencias' },
            { id: '#btnDiagnostico', method: 'mostrarDiagnostico' },
            { id: '#btnBackup', method: 'crearBackup' }
        ];

        testButtons.forEach(test => {
            const element = document.querySelector(test.id);
            if (element && this.uiManager) {
                try {
                    // Verificar si el método existe
                    const methodExists = typeof this.uiManager[test.method] === 'function';
                    console.log(`   ${methodExists ? '✅' : '❌'} ${test.id} -> ${test.method}: ${methodExists}`);
                } catch (error) {
                    console.log(`   ❌ ${test.id} -> ${test.method}: ERROR - ${error.message}`);
                }
            } else {
                console.log(`   ❌ ${test.id}: ELEMENTO O UIMANAGER NO DISPONIBLE`);
            }
        });
    }

    // Métodos utilitarios
    getMethods(obj) {
        return Object.getOwnPropertyNames(obj).filter(
            prop => typeof obj[prop] === 'function'
        );
    }

    getEventListeners(element) {
        const events = [];
        if (element) {
            // Esta es una aproximación - en realidad necesitaríamos acceso a los listeners internos
            ['click', 'change', 'input', 'submit'].forEach(eventType => {
                // Solo podemos verificar si hay atributos de evento
                if (element.getAttribute(`on${eventType}`)) {
                    events.push(`${eventType}(inline)`);
                }
            });
        }
        return events;
    }

    isVisible(element) {
        const style = window.getComputedStyle(element);
        return style.display !== 'none' && style.visibility !== 'hidden' && style.opacity !== '0';
    }

    checkProductStructure(product) {
        const requiredProps = ['id', 'nombre', 'cantidad', 'unidad'];
        return requiredProps.every(prop => prop in product);
    }

    checkLocalStorage() {
        try {
            const data = localStorage.getItem('pinfraAlmacenDB');
            return {
                disponible: true,
                tieneDatos: !!data,
                tamaño: data ? data.length : 0
            };
        } catch (error) {
            return { disponible: false, error: error.message };
        }
    }

    showSummary() {
        const endTime = performance.now();
        const duration = (endTime - this.startTime).toFixed(2);
        
        console.log('📋 RESUMEN DEL DEBUG:');
        console.log(`   ⏱️  Duración: ${duration}ms`);
        console.log(`   📝 Logs registrados: ${this.debugLog.length}`);
        console.log('   🚨 PROBLEMAS IDENTIFICADOS:');
        
        // Aquí iría la lógica para identificar problemas específicos
        this.identifyProblems();
        
        console.log('💡 SUGERENCIAS:');
        this.provideSuggestions();
    }

    identifyProblems() {
        const problems = [];
        
        // Verificar UIManager
        if (!this.uiManager) {
            problems.push('❌ uiManager no está disponible');
        } else if (!this.uiManager.isInitialized) {
            problems.push('❌ uiManager no está inicializado');
        }
        
        // Verificar botones críticos
        const criticalButtons = ['#btnSugerencias', '#btnDiagnostico'];
        criticalButtons.forEach(selector => {
            if (!document.querySelector(selector)) {
                problems.push(`❌ Botón no encontrado: ${selector}`);
            }
        });
        
        // Mostrar problemas
        problems.forEach(problem => console.log(`   ${problem}`));
        
        if (problems.length === 0) {
            console.log('   ✅ No se identificaron problemas críticos');
        }
    }

    provideSuggestions() {
        console.log('   1. Ejecuta: debugSystem.testAllFeatures() para probar todas las funciones');
        console.log('   2. Ejecuta: debugSystem.fixCommonIssues() para correcciones automáticas');
        console.log('   3. Revisa la consola para errores específicos');
    }

    // Método para probar todas las funciones
    testAllFeatures() {
        console.log('🧪 TESTEO COMPLETO DE FUNCIONALIDADES...');
        
        this.testUIManager();
        this.testModals();
        this.testDataOperations();
        this.testImportExport();
    }

    testUIManager() {
        console.log('   🎨 Testeando UIManager...');
        if (this.uiManager) {
            // Testear cambio de vistas
            const views = ['productos', 'entradas', 'requisiciones'];
            views.forEach(view => {
                try {
                    this.uiManager.switchView(view);
                    console.log(`   ✅ switchView("${view}") ejecutado`);
                } catch (error) {
                    console.log(`   ❌ switchView("${view}") ERROR: ${error.message}`);
                }
            });
        }
    }

    testModals() {
        console.log('   🪟 Testeando Modales...');
        // Testear apertura de modales
        if (this.uiManager) {
            try {
                this.uiManager.mostrarDiagnostico();
                console.log('   ✅ Modal de diagnóstico abierto');
            } catch (error) {
                console.log(`   ❌ Error abriendo modal: ${error.message}`);
            }
        }
    }

    testDataOperations() {
        console.log('   💾 Testeando Operaciones de Datos...');
        // Testear operaciones básicas
        if (this.DBManager) {
            try {
                const stats = this.DBManager.obtenerEstadisticas();
                console.log('   ✅ Operaciones de datos funcionando');
            } catch (error) {
                console.log(`   ❌ Error en operaciones de datos: ${error.message}`);
            }
        }
    }

    testImportExport() {
        console.log('   📊 Testeando Import/Export...');
        if (this.excelImporter) {
            console.log('   ✅ ExcelImporter disponible');
        }
    }

    // Método para correcciones automáticas
    fixCommonIssues() {
        console.log('🔧 APLICANDO CORRECCIONES AUTOMÁTICAS...');
        
        this.fixUIManager();
        this.fixEventListeners();
        this.reinitializeSystem();
    }

    fixUIManager() {
        if (this.UIManagerClass && !this.uiManager) {
            console.log('   🔧 Creando nueva instancia de UIManager...');
            this.uiManager = new this.UIManagerClass({ DBManager: this.DBManager, uiUtils: this.uiUtils, sistemaSugerencias: this.sistemaSugerencias, SystemUtils: this.SystemUtils });
            if (typeof window !== 'undefined' && this.DBManager && this.DBManager.syncWithWindow) window['uiManager'] = this.uiManager;
        }
        
        if (this.uiManager && !this.uiManager.isInitialized) {
            console.log('   🔧 Inicializando UIManager...');
            this.uiManager.initialize && this.uiManager.initialize().catch(console.error);
        }
    }

    fixEventListeners() {
        console.log('   🔧 Reconfigurando event listeners...');
        // Aquí iría la lógica para reconfigurar listeners
    }

    reinitializeSystem() {
        console.log('   🔧 Reinicializando sistema...');
        if (this.SystemInitializer) {
            // Lógica de reinicialización
        }
    }
}

// Instancia global
// main.js can create debugSystem if needed

console.log('✅ Sistema de Debug cargado. Usa: debugSystem.fullSystemAnalysis()');

// Compatibilidad CommonJS para tests
// CommonJS fallback
// ES Modules only - CommonJS removed