// tests/ui-functions.test.js - Tests unitarios DI-first para UIManager
import { UIManager } from '../js/ui-functions.js';

describe('UIManager (DI-first)', () => {
    let uiManager;
    let testContainer;
    let mockDBManager;
    let mockSugerencias;

    beforeEach(() => {
        // Mock dependencias (DI-first) con métodos similares a DBManager real
        mockDBManager = {
            DB: { productos: [], proveedores: [], solicitantes: [] },
            guardarBaseDeDatos: jest.fn().mockResolvedValue(true)
        };

        mockDBManager.agregarProducto = jest.fn((p) => {
            if (mockDBManager.DB.productos.find(x => x.id === p.id)) throw new Error('El producto ya existe');
            mockDBManager.DB.productos.push({ ...p, fechaCreacion: new Date().toISOString(), fechaModificacion: new Date().toISOString() });
            mockDBManager.guardarBaseDeDatos();
            return p;
        });
        mockDBManager.obtenerProducto = jest.fn((id) => mockDBManager.DB.productos.find(x => x.id === id));
        mockDBManager.actualizarProducto = jest.fn((id, data) => {
            const idx = mockDBManager.DB.productos.findIndex(p => p.id === id);
            if (idx === -1) throw new Error('Producto no encontrado');
            mockDBManager.DB.productos[idx] = { ...mockDBManager.DB.productos[idx], ...data, fechaModificacion: new Date().toISOString() };
            mockDBManager.guardarBaseDeDatos();
            return mockDBManager.DB.productos[idx];
        });
        mockDBManager.eliminarProducto = jest.fn((id) => {
            mockDBManager.DB.productos = mockDBManager.DB.productos.filter(p => p.id !== id);
            mockDBManager.guardarBaseDeDatos();
        });

        mockSugerencias = {
            actualizarSugerencias: jest.fn(),
            aplicarSugerencia: jest.fn(),
            omitirSugerencia: jest.fn()
        };

        // Create UI manager DI-first
        uiManager = new UIManager({ DBManager: mockDBManager, sistemaSugerencias: mockSugerencias, uiUtils: global.SystemUtils });

        testContainer = document.createElement('div');
        testContainer.id = 'test-container';
        document.body.appendChild(testContainer);
    });

    afterEach(() => {
        testContainer.remove();
        uiManager.destroy();
    });

    test('debe inicializar correctamente', async () => {
        await uiManager.initialize();
        expect(uiManager.isInitialized).toBe(true);
        expect(uiManager.currentView).toBe('productos');
    });

    test('debe cambiar de vista correctamente', () => {
        testContainer.innerHTML = `
            <div id="view-productos" class="content"></div>
            <div id="view-entradas" class="content hidden"></div>
            <button data-view="entradas"></button>
        `;
        uiManager.switchView('entradas');
        expect(uiManager.currentView).toBe('entradas');
        expect(document.getElementById('view-entradas').classList.contains('hidden')).toBe(false);
        expect(document.getElementById('view-productos').classList.contains('hidden')).toBe(true);
    });

    test('debe agregar producto correctamente usando DBManager', async () => {
        const productData = { id: 'TEST-001', nombre: 'Producto Test', unidad: 'Pza', cantidad: 10, stockMinimo: 1 };
        await uiManager.addProduct(productData);
        expect(mockDBManager.DB.productos).toHaveLength(1);
        expect(mockDBManager.DB.productos[0].id).toBe('TEST-001');
        expect(mockDBManager.guardarBaseDeDatos).toHaveBeenCalled();
    });

    test('debe validar ID único al agregar producto (DBManager)', async () => {
        mockDBManager.DB.productos = [{ id: 'EXISTING', nombre: 'Existente' }];
        await expect(uiManager.addProduct({ id: 'EXISTING', nombre: 'Nuevo', unidad: 'Pza' })).rejects.toThrow();
        expect(mockDBManager.DB.productos).toHaveLength(1);
        expect(mockDBManager.DB.productos[0].nombre).toBe('Existente');
    });

    test('debe buscar productos correctamente', () => {
        mockDBManager.DB.productos = [
            { id: 'P1', nombre: 'Martillo', marca: 'Truper', categoria: 'Herramientas' },
            { id: 'P2', nombre: 'Destornillador', marca: 'Stanley', categoria: 'Herramientas' },
            { id: 'P3', nombre: 'Cloro', marca: 'Cloralex', categoria: 'Limpieza' }
        ];
        testContainer.innerHTML = '<ul id="productosLista"></ul>';
        // search by name
        uiManager.buscarProductos('martillo');
        // search by category
        uiManager.buscarProductos('herramientas');
        // search none
        uiManager.buscarProductos('xyz');
    });

    test('debe actualizar indicadores del sistema', () => {
        mockDBManager.DB.productos = [
            { id: 'P1', nombre: 'Producto 1', cantidad: 0, stockMinimo: 5 },
            { id: 'P2', nombre: 'Producto 2', cantidad: 3, stockMinimo: 5 },
            { id: 'P3', nombre: 'Producto 3', cantidad: 10, stockMinimo: 5 }
        ];
        testContainer.innerHTML = `
            <span id="productCount"></span>
            <span id="lowStockCount"></span>
            <span id="zeroStockCount"></span>
        `;
        uiManager.updateSystemIndicators();
        expect(document.getElementById('productCount').textContent).toBe('3');
        expect(document.getElementById('lowStockCount').textContent).toBe('1');
        expect(document.getElementById('zeroStockCount').textContent).toBe('1');
    });

    test('debe manejar edición de producto', () => {
        mockDBManager.DB.productos = [{ id: 'P1', nombre: 'Producto Original', cantidad: 5, unidad: 'Pza' }];
        testContainer.innerHTML = `
            <form id="addProductForm" class="hidden">
                <input id="newProductId">
                <input id="newProductName">
                <input id="newProductUnit">
                <button id="btnAddProduct">Guardar producto</button>
            </form>
        `;
        uiManager.editProduct('P1');
        expect(document.getElementById('newProductId').value).toBe('P1');
        expect(document.getElementById('newProductName').value).toBe('Producto Original');
        expect(document.getElementById('btnAddProduct').textContent).toBe('Actualizar Producto');
    });

    test('debe limpiar formulario correctamente', () => {
        testContainer.innerHTML = `
            <form id="addProductForm">
                <input id="newProductId" value="TEST">
                <input id="newProductName" value="Nombre Test">
                <input id="newProductStock" value="10">
                <input id="newProductMinStock" value="5">
            </form>
        `;
        uiManager.clearProductForm();
        expect(document.getElementById('newProductId').value).toBe('');
        expect(document.getElementById('newProductName').value).toBe('');
        expect(document.getElementById('newProductStock').value).toBe('0');
        expect(document.getElementById('newProductMinStock').value).toBe('1');
    });
});
// Cleaned patch tokens removed