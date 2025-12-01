// tests/excel-importer.test.js - Tests unitarios para ExcelImporter
import { ExcelImporter } from '../js/excel-importer.js';
import XLSX from '../vendor/xlsx.full.min.js';

// Mock de XLSX
jest.mock('../vendor/xlsx.full.min.js', () => ({
    read: jest.fn(),
    utils: {
        sheet_to_json: jest.fn()
    }
}), { virtual: true });

describe('ExcelImporter', () => {
    let excelImporter;

    beforeEach(() => {
        resetMocks();
        excelImporter = new ExcelImporter();
    });

    afterEach(() => {
        excelImporter.destroy();
    });

    test('debe inicializar correctamente', () => {
        expect(excelImporter.isInitialized).toBe(false);
        
        // Simular que XLSX está disponible
        global.XLSX = { read: jest.fn() };
        if (typeof globalThis !== 'undefined') globalThis.XLSX = global.XLSX;
        const result = excelImporter.initialize();
        
        expect(result).toBe(true);
        expect(excelImporter.isInitialized).toBe(true);
    });

    test('debe fallar inicialización sin XLSX', () => {
        global.XLSX = undefined;
        if (typeof globalThis !== 'undefined') globalThis.XLSX = undefined;
        const result = excelImporter.initialize();
        
        expect(result).toBe(false);
    });

    test('debe procesar datos de productos correctamente', () => {
        const mockWorkbook = {
            SheetNames: ['Productos'],
            Sheets: {
                'Productos': {}
            }
        };

        const mockData = [
            ['ID', 'Nombre', 'Cantidad', 'Unidad'],
            ['PROD-001', 'Producto Test', 10, 'Pza']
        ];

        XLSX.utils.sheet_to_json.mockReturnValue(mockData);
        XLSX.read.mockReturnValue(mockWorkbook);

        const result = excelImporter.processProductSheet(mockWorkbook);
        
        expect(Array.isArray(result)).toBe(true);
        expect(XLSX.utils.sheet_to_json).toHaveBeenCalled();
    });

    test('debe sanitizar strings correctamente', () => {
        const unsafeString = '<script>alert("xss")</script>Texto normal';
        const safeString = excelImporter.sanitizeString(unsafeString);
        
        expect(safeString).not.toContain('<script>');
        expect(safeString).not.toContain('alert');
        expect(safeString).toContain('Texto normal');
    });

    test('debe parsear números correctamente', () => {
        expect(excelImporter.parseNumber('123')).toBe(123);
        expect(excelImporter.parseNumber('12.5')).toBe(12.5);
        expect(excelImporter.parseNumber('abc')).toBe(0);
        expect(excelImporter.parseNumber('')).toBe(0);
        expect(excelImporter.parseNumber('-5')).toBe(0); // No negativos
    });

    test('debe validar emails correctamente', () => {
        expect(excelImporter.validateEmail('test@example.com')).toBe(true);
        expect(excelImporter.validateEmail('invalid-email')).toBe(false);
        expect(excelImporter.validateEmail('')).toBe(false);
    });

    test('debe capitalizar correctamente', () => {
        expect(excelImporter.capitalizeFirst('hola')).toBe('Hola');
        expect(excelImporter.capitalizeFirst('')).toBe('');
        expect(excelImporter.capitalizeFirst('a')).toBe('A');
    });

    test('debe encontrar hojas por nombre', () => {
        const workbook = {
            SheetNames: ['Productos', 'Usuarios', 'Datos']
        };

        const found = excelImporter.findSheetByName(workbook, ['Productos', 'productos']);
        expect(found).toBe('Productos');

        const notFound = excelImporter.findSheetByName(workbook, ['NoExiste']);
        expect(notFound).toBe('Productos'); // Debería devolver la primera hoja
    });

    test('debe manejar historial de importaciones', () => {
        const importResult = {
            productos: [{ id: 'P1', nombre: 'Test' }],
            usuarios: [],
            proveedores: [],
            metadata: {}
        };

        excelImporter.recordImport(importResult);
        const stats = excelImporter.getImportStats();
        
        expect(stats.totalImports).toBe(1);
        expect(stats.lastImport.results.productos).toBe(1);
    });

    test('debe limpiar historial correctamente', () => {
        // Agregar algunos registros
        for (let i = 0; i < 5; i++) {
            excelImporter.recordImport({
                productos: [],
                usuarios: [],
                proveedores: [],
                metadata: {}
            });
        }

        const cleared = excelImporter.clearHistory();
        expect(cleared).toBe(5);
        expect(excelImporter.getImportStats().totalImports).toBe(0);
    });
});