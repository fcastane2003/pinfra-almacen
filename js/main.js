// js/main.js - Entry point ES Modules
// Import cores
import { DBManager } from './database.js';
import { UIManager } from './ui-functions.js';
import { UIUtils } from './ui-utils.js';
import { SistemaSugerenciasCompra } from './purchase-suggestions.js';
import { BackupSystem } from './backup-system.js';
import { SistemaAuditoriaPinfra } from './audit-log.js';
import { ExcelImporter } from './excel-importer.js';
import { DebugSystem } from './debug-system.js';
import { DataFixSystem } from './data-fix.js';
import { SistemaInicializacion } from './sistema-inicializacion.js';
import { SystemUtils, ErrorHandler } from './utils.js';

console.log('📦 main.js (module) cargado — inicializando componentes en orden...');

(async function main() {
    /** @type {any} */ let sistemaInicializacion = null;
    try {
        // Crear utilidades e instancias locales (DI-first). EXPOSE_GLOBALS permite opcionalmente exponerlas en window para compatibilidad.
        const EXPOSE_GLOBALS = false; // Final migration: do not expose globals to window

        const systemUtils = SystemUtils;
        const uiUtils = new UIUtils();
        const errorHandler = new ErrorHandler({ SystemUtils: systemUtils, uiUtils, sistemaAuditoria: null });
        if (typeof errorHandler.initialize === 'function') errorHandler.initialize();
        systemUtils.setDependencies({ uiUtils, ErrorHandler: errorHandler });
        if (EXPOSE_GLOBALS && typeof window !== 'undefined') {
            if (typeof window['SystemUtils'] === 'undefined') window['SystemUtils'] = systemUtils;
            if (typeof window['ErrorHandler'] === 'undefined') window['ErrorHandler'] = errorHandler;
            if (typeof window['uiUtils'] === 'undefined') window['uiUtils'] = uiUtils;
            if (typeof window['showToast'] === 'undefined') window['showToast'] = (message, type) => systemUtils.showNotification ? systemUtils.showNotification(message, type) : console.log(message);
        }

        // DBManager
        const dbManager = new DBManager({ syncWithWindow: false });
        await dbManager.inicializar();
        if (EXPOSE_GLOBALS && typeof window !== 'undefined') window['DBManager'] = dbManager;

        // Auditoría
        const sistemaAuditoria = (typeof SistemaAuditoriaPinfra !== 'undefined') ? new SistemaAuditoriaPinfra({ SystemUtils: systemUtils }) : null;
        systemUtils.setDependencies({ uiUtils, ErrorHandler: errorHandler, sistemaAuditoria });
        if (EXPOSE_GLOBALS && typeof window !== 'undefined') window['sistemaAuditoria'] = sistemaAuditoria;

        // Backups (DI)
        const sistemaBackup = (typeof BackupSystem !== 'undefined') ? new BackupSystem({ DBManager: dbManager, SystemUtils: systemUtils, sistemaAuditoria, uiManager: null }) : null;
        if (EXPOSE_GLOBALS && typeof window !== 'undefined') window['sistemaBackup'] = sistemaBackup;

        // Sugerencias: se crea más abajo para poder inyectar uiManager

        // Excel Importer
        const excelImporter = (typeof ExcelImporter !== 'undefined') ? new ExcelImporter() : null;
        if (EXPOSE_GLOBALS && typeof window !== 'undefined') window['excelImporter'] = excelImporter;

        // Crear UIManager local e inyectar dependencias
        const uiManager = new UIManager({ DBManager: dbManager, uiUtils, excelImporter, sistemaSugerencias: null, sistemaBackup, sistemaAuditoria, SystemUtils: systemUtils });
        if (EXPOSE_GLOBALS && typeof window !== 'undefined') {
            if (typeof window['UIManager'] === 'undefined') window['UIManager'] = UIManager;
            window['uiManager'] = uiManager;
        }

        // Inicializar UIManager
        if (uiManager && typeof uiManager.initialize === 'function' && !uiManager.isInitialized) {
            await uiManager.initialize();
        }

        // Crear sistema de sugerencias después de UIManager para inyectar uiManager
        let sistemaSugerencias = null;
        if (typeof SistemaSugerenciasCompra !== 'undefined') {
            sistemaSugerencias = new SistemaSugerenciasCompra({ DBManager: dbManager, uiUtils, uiManager, sistemaAuditoria, SystemUtils: systemUtils });
            if (EXPOSE_GLOBALS && typeof window !== 'undefined') window['sistemaSugerencias'] = sistemaSugerencias;
        }

        // DebugSystem - inject dependencies
        if (typeof DebugSystem !== 'undefined') {
            const debugSystem = new DebugSystem({ uiManager, DBManager: dbManager, uiUtils, UIManagerClass: UIManager, SystemInitializer: null, sistemaAuditoria, sistemaBackup, sistemaSugerencias, excelImporter, SystemUtils: systemUtils });
            if (EXPOSE_GLOBALS && typeof window !== 'undefined') window['debugSystem'] = debugSystem;
        }

        // Data Fix
        if (typeof DataFixSystem !== 'undefined') {
            const dataFixSystem = new DataFixSystem({ DBManager: dbManager, sistemaAuditoria, SystemUtils: systemUtils });
            // Ejecutar correcciones automáticas si el sistema lo requiere
            try {
                // allow sync or async checkDataHealth
                const health = typeof dataFixSystem.checkDataHealth === 'function' ? await dataFixSystem.checkDataHealth() : null;
                if (health && (!health.healthy || health.healthScore < 90)) {
                    if (typeof dataFixSystem.applyDataFixes === 'function') await dataFixSystem.applyDataFixes();
                }
            } catch (err) {
                console.warn('Error during automatic data fixes:', err);
            }
            if (EXPOSE_GLOBALS && typeof window !== 'undefined') window['dataFixSystem'] = dataFixSystem;
        }

        // SystemInitializer (main)
        let sistemaInicializacion = null;
        if (typeof SistemaInicializacion !== 'undefined') sistemaInicializacion = new SistemaInicializacion({ DBManager: dbManager, uiManager, sistemaAuditoria, sistemaBackup, sistemaSugerencias, SystemUtils: systemUtils });
        if (EXPOSE_GLOBALS && typeof window !== 'undefined') {
            window['SistemaInicializacion'] = SistemaInicializacion;
            window['sistemaInicializacion'] = sistemaInicializacion;
        }

        // Start initialization (will call UIManager initialize as part of init sequence)
        if (sistemaInicializacion && typeof sistemaInicializacion.inicializar === 'function') await sistemaInicializacion.inicializar();

        console.log('✅ main.js: Inicialización completa');
    } catch (error) {
        console.error('❌ main.js: Error en inicialización:', error);
        if (typeof sistemaInicializacion !== 'undefined' && sistemaInicializacion && typeof sistemaInicializacion.mostrarErrorInicializacion === 'function') sistemaInicializacion.mostrarErrorInicializacion(error);
    }
})();
