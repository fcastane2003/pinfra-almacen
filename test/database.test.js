// tests/database.test.js - Tests unitarios para database.js
import { DatabaseManager } from '../js/database.js';

describe('DatabaseManager', () => {
    let dbManager;

    beforeEach(() => {
        resetMocks();
        dbManager = new DatabaseManager();
    });

    afterEach(() => {
        if (dbManager.destruir) {
            dbManager.destruir();
        }
    });

    test('debe inicializar con estructura correcta', () => {
        expect(dbManager.DB).toHaveProperty('productos');
        expect(dbManager.DB).toHaveProperty('proveedores');
        expect(dbManager.DB).toHaveProperty('solicitantes');
        expect(dbManager.DB).toHaveProperty('configuracion');
        expect(Array.isArray(dbManager.DB.productos)).toBe(true);
    });

    test('debe cargar base de datos existente', async () => {
        const testData = {
            productos: [{ id: 'TEST-1', nombre: 'Producto Test', cantidad: 10 }],
            proveedores: [],
            solicitantes: [],
            configuracion: { version: 'test' }
        };
        localStorage.setItem('pinfraAlmacenDB', JSON.stringify(testData));

        await dbManager.cargarBaseDeDatos();
        
        expect(dbManager.DB.productos).toHaveLength(1);
        expect(dbManager.DB.productos[0].id).toBe('TEST-1');
    });

    test('debe crear nueva base de datos si no existe', async () => {
        localStorage.removeItem('pinfraAlmacenDB');
        
        await dbManager.cargarBaseDeDatos();
        
        expect(dbManager.DB.productos).toHaveLength(0);
        expect(dbManager.DB.configuracion.version).toBe('2.3-CORREGIDO');
    });

    test('debe limpiar y validar productos correctamente', () => {
        const productosSucios = [
            { id: 'P1', nombre: 'Producto 1', stock: 5 }, // stock debe convertirse a cantidad
            { id: 'P2', nombre: 'Producto 2', cantidad: '10' }, // string debe convertirse a número
            { id: '', nombre: 'Producto 3' }, // ID vacío debe filtrarse
            null // elemento nulo debe filtrarse
        ];

        const productosLimpios = dbManager.cleanAndValidateProducts(productosSucios);
        
        expect(productosLimpios).toHaveLength(2);
        expect(productosLimpios[0].cantidad).toBe(5);
        expect(productosLimpios[0].stock).toBeUndefined();
        expect(typeof productosLimpios[1].cantidad).toBe('number');
    });

    test('debe generar IDs únicos', () => {
        const id1 = dbManager.generarIdUnico('TEST');
        const id2 = dbManager.generarIdUnico('TEST');
        
        expect(id1).not.toBe(id2);
        expect(id1).toMatch(/^TEST/);
    });

    test('debe calcular estadísticas correctamente', () => {
        dbManager.DB.productos = [
            { id: 'P1', nombre: 'Producto 1', cantidad: 0, stockMinimo: 5 },
            { id: 'P2', nombre: 'Producto 2', cantidad: 3, stockMinimo: 5 },
            { id: 'P3', nombre: 'Producto 3', cantidad: 10, stockMinimo: 5 }
        ];

        const stats = dbManager.obtenerEstadisticas();
        
        expect(stats.productosStockCero).toBe(1);
        expect(stats.productosStockBajo).toBe(1);
        expect(stats.productos).toBe(3);
    });

    test('debe validar estructura de base de datos', () => {
        const datosValidos = {
            productos: [{ id: 'P1', nombre: 'Test' }],
            proveedores: [],
            solicitantes: [],
            configuracion: {}
        };

        const validation = dbManager.validateDatabase(datosValidos);
        expect(validation.isValid).toBe(true);
    });

    test('debe detectar datos inválidos', () => {
        const datosInvalidos = {
            productos: [{ id: 'P1', nombre: 'Test', stock: 5 }], // stock obsoleto
            proveedores: 'no-es-array' // tipo incorrecto
        };

        const validation = dbManager.validateDatabase(datosInvalidos);
        expect(validation.isValid).toBe(false);
        expect(validation.errors.length).toBeGreaterThan(0);
    });
});