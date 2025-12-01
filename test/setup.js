// tests/setup.js - Configuración global para tests Jest
import 'fake-indexeddb/auto';

// Mock global del navegador
global.performance = {
    now: () => Date.now(),
    memory: {
        usedJSHeapSize: 1000000,
        totalJSHeapSize: 5000000,
        jsHeapSizeLimit: 10000000
    },
    timing: {
        navigationStart: 0,
        loadEventEnd: 1000
    }
};

global.localStorage = {
    store: {},
    getItem: function(key) {
        return this.store[key] || null;
    },
    setItem: function(key, value) {
        this.store[key] = value.toString();
    },
    removeItem: function(key) {
        delete this.store[key];
    },
    clear: function() {
        this.store = {};
    }
};

// Mock de console para tests
global.console = {
    ...console,
    log: jest.fn(),
    warn: jest.fn(),
    error: jest.fn()
};

// Mock de XLSX
global.XLSX = {
    read: jest.fn(),
    utils: {
        sheet_to_json: jest.fn()
    }
};

// Mock systems used by the app
global.sistemaAuditoria = {
    registrar: jest.fn(),
    obtenerRegistros: jest.fn(() => [])
};

global.sistemaBackup = {
    crearBackup: jest.fn(() => 'backup_mock'),
    importarBackup: jest.fn(() => Promise.resolve('backup_mock')), // returns a promise
    exportarBackup: jest.fn()
};

global.sistemaSugerencias = {
    actualizarSugerencias: jest.fn(),
    exportarSugerencias: jest.fn(),
    generarOrdenesCompra: jest.fn()
};

global.SystemUtils = {
    showNotification: jest.fn()
};

// Worker mock: absent in node env; ensure ExcelImporter falls back to main-thread processing
global.Worker = undefined;

// Helper para crear elementos DOM de prueba
global.createTestElement = (html) => {
    const div = document.createElement('div');
    div.innerHTML = html;
    return div;
};

// Helper para resetear mocks antes de cada test
global.resetMocks = () => {
    localStorage.clear();
    jest.clearAllMocks();
    // Restore global XLSX mock to default for consistent tests
    global.XLSX = {
        read: jest.fn(),
        utils: { sheet_to_json: jest.fn() }
    };
    if (typeof globalThis !== 'undefined') globalThis.XLSX = global.XLSX;
};