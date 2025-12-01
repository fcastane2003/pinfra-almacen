// js/ui-functions.js - VERSIÓN COMPLETAMENTE FUNCIONAL
console.log('🎨 Cargando UI Functions FUNCIONAL...');

export class UIManager {
    constructor({ DBManager = null, uiUtils = null, excelImporter = null, sistemaSugerencias = null, sistemaBackup = null, sistemaAuditoria = null, SystemUtils = null } = {}) {
        this.currentView = 'productos';
        this.isInitialized = false;
        this.eventListeners = [];
        this.DBManager = DBManager;
        this.uiUtils = uiUtils;
        this.excelImporter = excelImporter;
        this.sistemaSugerencias = sistemaSugerencias;
        this.sistemaBackup = sistemaBackup;
        this.sistemaAuditoria = sistemaAuditoria;
        this.SystemUtils = SystemUtils;
        this.productosCache = [];
    }

    // Helper methods to abstract data source (DBManager preferred, fallback to window globals)
    getProductos() {
        const products = [];
        if (this.DBManager && this.DBManager.DB && Array.isArray(this.DBManager.DB.productos)) {
            products.push(...this.DBManager.DB.productos);
        }
        // prefer local cache first
        if (Array.isArray(this.productosCache) && this.productosCache.length > 0) {
            products.push(...this.productosCache);
        }
        // Ensure uniqueness by ID
        const seen = new Set();
        return products.filter(p => {
            if (!p || !p.id) return false;
            if (seen.has(p.id)) return false;
            seen.add(p.id);
            return true;
        });
    }

    findProducto(id) {
        let result = null;
        if (this.DBManager && typeof this.DBManager.obtenerProducto === 'function') {
            try { result = this.DBManager.obtenerProducto(id); } catch (e) { result = null; }
        }
        if (!result) {
            const fallbackSource = this.productosCache && this.productosCache.length ? this.productosCache : [];
            result = fallbackSource.find(p => p.id === id);
        }
        return result;
    }

    async addProducto(product) {
            if (this.DBManager && typeof this.DBManager.agregarProducto === 'function') return await this.DBManager.agregarProducto(product);
        this.productosCache = this.productosCache || [];
        this.productosCache.push(product);
        // Persist through DBManager if available or keep in cache
            if (this.DBManager && typeof this.DBManager.agregarProducto === 'function') {
                try { await this.DBManager.agregarProducto(product); } catch (err) { /* ignore if duplicate detected */ }
        }
        // Attempt to persist using DBManager or saveToStorage helper
        if (this.DBManager && typeof this.saveToStorage === 'function') {
            this.saveToStorage().catch(err => console.error('Error persisting product', err));
        }
        return product;
    }

    async updateProducto(productId, productData) {
            if (this.DBManager && typeof this.DBManager.actualizarProducto === 'function') return await this.DBManager.actualizarProducto(productId, productData);
        const source = this.productosCache && this.productosCache.length ? this.productosCache : [];
        const idx = source.findIndex(p => p.id === productId);
        if (idx === -1) throw new Error('Producto no encontrado');
        const updated = { ...source[idx], ...productData };
        if (this.productosCache && this.productosCache.length) this.productosCache[idx] = updated;
        // Persist change via DBManager or update local cache; do not write to window
            if (this.DBManager && typeof this.DBManager.actualizarProducto === 'function') {
                await this.DBManager.actualizarProducto(productId, productData);
        }
        return updated;
    }

    async deleteProducto(productId) {
            if (this.DBManager && typeof this.DBManager.eliminarProducto === 'function') return await this.DBManager.eliminarProducto(productId);
        if (this.productosCache && this.productosCache.length) {
            this.productosCache = this.productosCache.filter(p => p.id !== productId);
        }
        // Persist deletion via DBManager or update cache
            if (this.DBManager && typeof this.DBManager.eliminarProducto === 'function') {
                await this.DBManager.eliminarProducto(productId);
        }
        if (this.DBManager && typeof this.saveToStorage === 'function') {
            this.saveToStorage().catch(err => console.error('Error persisting deletion', err));
        }
        return true;
    }

    async initialize() {
        if (this.isInitialized) {
            console.warn('⚠️ UIManager ya inicializado');
            return;
        }
        
        console.log('🎨 Inicializando UIManager FUNCIONAL...');
        
        try {
            await this.initializeData();
            this.setupAllEventListeners();
            this.renderCurrentView();
            this.updateSystemIndicators();
            
            this.isInitialized = true;
            console.log('✅ UIManager inicializado correctamente');
            
        } catch (error) {
            console.error('❌ Error inicializando UIManager:', error);
            this.showToast('Error inicializando interfaz', 'error');
        }
    }

    async initializeData() {
        try {
            // Prefer DBManager as the data source; synchronize global window.* for legacy code
            if (this.DBManager && this.DBManager.DB) {
                const db = this.DBManager.DB;
                this.productosCache = db.productos || [];
                this.proveedoresCache = db.proveedores || [];
                this.solicitantesCache = db.solicitantes || [];
                    // No global sync — using DI-first approach; caches are local
            } else if (this.DBManager && this.DBManager.DB) {
                const db = this.DBManager.DB;
                this.productosCache = db.productos || [];
                this.proveedoresCache = db.proveedores || [];
                this.solicitantesCache = db.solicitantes || [];
            } else {
                console.warn('⚠️ DBManager no disponible, usando datos locales');
                this.productosCache = [];
                this.proveedoresCache = [];
                this.solicitantesCache = [];
            }
        } catch (error) {
            console.error('❌ Error cargando datos:', error);
            this.productosCache = [];
            this.proveedoresCache = [];
            this.solicitantesCache = [];
        }
    }

    setupAllEventListeners() {
        console.log('🔧 Configurando todos los event listeners...');
        
        this.clearEventListeners();
        
        // 1. Navegación del sidebar
        this.setupNavigation();
        
        // 2. Botones del sistema
        this.setupSystemButtons();
        
        // 3. Formulario de productos
        this.setupProductForm();
        
        // 4. Búsqueda
        this.setupSearch();
        
        // 5. Importación Excel
        this.setupExcelImport();

        // 6. Delegación para sugerencias de compra (aplicar/omitir)
        this.setupSuggestionDelegation();
        
        console.log('✅ Todos los event listeners configurados');
    }

    setupNavigation() {
        const sidebar = document.querySelector('.sidebar nav');
        // Usar delegado también en document como fallback para mayor fiabilidad
        const delegateContainer = sidebar || document;
        if (delegateContainer) {
            const handler = (e) => {
                const menuItem = e.target.closest('.menu-item');
                if (menuItem && menuItem.hasAttribute('data-view')) {
                    e.preventDefault();
                    const view = menuItem.getAttribute('data-view');
                    console.log('🔄 Navegando a vista:', view);
                    this.switchView(view);
                }
            };
            delegateContainer.addEventListener('click', handler);
            this.eventListeners.push({ element: delegateContainer, type: 'click', handler });
        }
    }

    setupSystemButtons() {
        const buttons = {
            '#btnSugerencias': () => this.mostrarSugerencias(),
            '#btnBackup': () => this.crearBackup(),
            '#btnRestore': () => this.restaurarBackup(),
            '#btnDiagnostico': () => this.mostrarDiagnostico(),
            '#btnLimpiarSistema': () => this.limpiarSistema(),
            '#btnExportCSV': () => this.exportarCSV(),
            '#btnGenerarOC': () => this.generarOrdenesCompra(),
            '#btnExportSugerencias': () => this.exportarSugerencias(),
            '#btnCerrarSugerencias': () => this.hideModal('#sugerenciasModal'),
            '#btnCerrarDiagnostico': () => this.hideModal('#diagnosticoModal'),
            '#btnShowAddProduct': () => this.showAddProductForm()
        };
        
        Object.entries(buttons).forEach(([selector, handler]) => {
            const element = document.querySelector(selector);
            if (element) {
                const clickHandler = () => {
                    console.log(`🖱️ Botón clickeado: ${selector}`);
                    handler();
                };
                element.addEventListener('click', clickHandler);
                this.eventListeners.push({ element, type: 'click', handler: clickHandler });
            } else {
                console.warn(`⚠️ No se encontró el botón: ${selector}`);
            }
        });
    }

    setupProductForm() {
        const addProductForm = document.querySelector('#addProductForm');
        const btnCancelAdd = document.querySelector('#btnCancelAdd');
        const btnAddProduct = document.querySelector('#btnAddProduct');
        
        if (addProductForm) {
            const submitHandler = (e) => {
                e.preventDefault();
                this.handleProductFormSubmit(e);
            };
            addProductForm.addEventListener('submit', submitHandler);
            this.eventListeners.push({ element: addProductForm, type: 'submit', handler: submitHandler });
        }
        
        if (btnCancelAdd) {
            const clickHandler = () => {
                this.hide('#addProductForm');
                this.clearProductForm();
                this.resetProductFormButton();
            };
            btnCancelAdd.addEventListener('click', clickHandler);
            this.eventListeners.push({ element: btnCancelAdd, type: 'click', handler: clickHandler });
        }
        
        if (btnAddProduct) {
            // Este botón ya está manejado por el formulario submit
            console.log('✅ Botón agregar producto configurado');
        }
    }

    setupSearch() {
        const searchInput = document.querySelector('#searchProducto');
        if (searchInput) {
            const inputHandler = this.debounce((e) => {
                this.buscarProductos(e.target.value);
            }, 300);
            
            searchInput.addEventListener('input', inputHandler);
            this.eventListeners.push({ element: searchInput, type: 'input', handler: inputHandler });
        }
    }

    setupExcelImport() {
        const excelInput = document.querySelector('#excelInput');
        if (excelInput) {
            const changeHandler = (e) => {
                this.importarExcel(e);
            };
            excelInput.addEventListener('change', changeHandler);
            this.eventListeners.push({ element: excelInput, type: 'change', handler: changeHandler });
        }
    }

    setupSuggestionDelegation() {
        const container = document.querySelector('#sugerenciasContent');
        if (!container) return;

        const handler = (event) => {
            const applyBtn = event.target.closest('.apply-suggestion');
            const skipBtn = event.target.closest('.skip-suggestion');

            if (applyBtn && applyBtn.dataset && applyBtn.dataset.suggestionId) {
                const id = applyBtn.dataset.suggestionId;
                if (this.sistemaSugerencias && typeof this.sistemaSugerencias.aplicarSugerencia === 'function') {
                    this.sistemaSugerencias.aplicarSugerencia(id);
                }
                return;
            }

            if (skipBtn && skipBtn.dataset && skipBtn.dataset.suggestionId) {
                const id = skipBtn.dataset.suggestionId;
                if (this.sistemaSugerencias && typeof this.sistemaSugerencias.omitirSugerencia === 'function') {
                    this.sistemaSugerencias.omitirSugerencia(id);
                }
                return;
            }
        };

        container.addEventListener('click', handler);
        this.eventListeners.push({ element: container, type: 'click', handler });
    }

    // ========== MÉTODOS DE NAVEGACIÓN ==========
    switchView(viewName) {
        console.log('🔄 Cambiando a vista:', viewName);
        
        // Ocultar todas las vistas
        document.querySelectorAll('.content').forEach(view => {
            view.classList.add('hidden');
        });

        // Mostrar vista objetivo
        const targetView = document.querySelector(`#view-${viewName}`);
        if (targetView) {
            targetView.classList.remove('hidden');
        } else {
            console.error(`❌ No se encontró la vista: #view-${viewName}`);
            return;
        }

        // Actualizar navegación
        document.querySelectorAll('.menu-item').forEach(item => {
            item.classList.remove('active');
        });

        const activeMenuItem = document.querySelector(`[data-view="${viewName}"]`);
        if (activeMenuItem) {
            activeMenuItem.classList.add('active');
        }

        this.updatePageTitle(viewName);
        this.renderView(viewName);
        this.currentView = viewName;
        
        console.log(`✅ Vista cambiada a: ${viewName}`);
    }

    updatePageTitle(viewName) {
        const pageTitle = document.querySelector('#pageTitle');
        if (pageTitle) {
            const titles = {
                'productos': 'Productos',
                'entradas': 'Entradas',
                'requisiciones': 'Requisiciones',
                'salidas': 'Salidas',
                'reportes': 'Reportes',
                'auditoria': 'Auditoría'
            };
            pageTitle.textContent = titles[viewName] || viewName;
        }
    }

    renderCurrentView() {
        this.renderView(this.currentView);
    }

    renderView(viewName) {
        console.log('🎨 Renderizando vista:', viewName);
        
        switch(viewName) {
            case 'productos':
                this.renderProductos();
                break;
            case 'entradas':
                this.renderEntradas();
                break;
            case 'requisiciones':
                this.renderRequisiciones();
                break;
            case 'salidas':
                this.renderSalidas();
                break;
            case 'reportes':
                this.renderReportes();
                break;
            case 'auditoria':
                this.renderAuditoria();
                break;
            default:
                console.warn('⚠️ Vista desconocida:', viewName);
        }
    }

    // ========== MÓDULO PRODUCTOS ==========
    renderProductos() {
        const productosLista = document.querySelector('#productosLista');
        if (!productosLista) {
            console.error('❌ No se encontró #productosLista');
            return;
        }

        const productos = this.getProductos();
        this.updateSystemIndicators();

        if (productos.length === 0) {
            productosLista.innerHTML = `
                <li class="list-item">
                    <div style="padding: 40px; text-align: center; color: var(--text-muted);">
                        <div style="font-size: 48px; margin-bottom: 10px;">📦</div>
                        <h3>No hay productos registrados</h3>
                        <p>Comienza agregando tu primer producto</p>
                    </div>
                </li>
            `;
            return;
        }

        // Configurar eventos de botones de productos
        productosLista.innerHTML = productos.map(producto => {
            const stockClass = producto.cantidad === 0 ? 'stock-cero' : 
                              producto.cantidad <= (producto.stockMinimo || 1) ? 'stock-bajo' : '';
            
            const stockIcon = producto.cantidad === 0 ? '🔴' : 
                             producto.cantidad <= (producto.stockMinimo || 1) ? '🟡' : '🟢';
            
            const safeNombre = this.escapeHtml(producto.nombre || 'Sin nombre');
            const safeId = this.escapeHtml(producto.id || 'N/A');
            const safeUnidad = this.escapeHtml(producto.unidad || 'Pza');
            const safeCategoria = producto.categoria ? this.escapeHtml(producto.categoria) : '';
            const safeDescripcion = producto.descripcion ? this.escapeHtml(producto.descripcion) : '';
            const safeMarca = producto.marca ? this.escapeHtml(producto.marca) : '';
            
            return `
                <li class="list-item ${stockClass}">
                    <div class="list-item-content">
                        <div class="list-item-main">
                            <div class="list-item-header">
                                <strong>${safeNombre}</strong>
                                <span class="stock-indicator">${stockIcon} ${producto.cantidad || 0} ${safeUnidad}</span>
                            </div>
                            <div class="list-item-meta">
                                <span class="product-id">ID: ${safeId}</span>
                                <span class="stock-min">Mín: ${producto.stockMinimo || 1} ${safeUnidad}</span>
                                ${safeCategoria ? `<span class="list-item-category">${safeCategoria}</span>` : ''}
                            </div>
                            ${safeDescripcion ? `<div class="list-item-desc">${safeDescripcion}</div>` : ''}
                            ${safeMarca ? `<div class="list-item-desc">🏷️ Marca: ${safeMarca}</div>` : ''}
                        </div>
                        <div class="list-item-actions">
                            <button class="btn small edit-product" type="button" data-product-id="${safeId}">✏️ Editar</button>
                            <button class="btn small error delete-product" type="button" data-product-id="${safeId}">🗑️ Eliminar</button>
                        </div>
                    </div>
                </li>
            `;
        }).join('');

        // Configurar eventos para botones de editar/eliminar
        productosLista.querySelectorAll('.edit-product').forEach(button => {
            const handler = () => {
                const productId = button.getAttribute('data-product-id');
                this.editProduct(productId);
            };
            button.addEventListener('click', handler);
            this.eventListeners.push({ element: button, type: 'click', handler });
        });

        productosLista.querySelectorAll('.delete-product').forEach(button => {
            const handler = () => {
                const productId = button.getAttribute('data-product-id');
                this.deleteProduct(productId);
            };
            button.addEventListener('click', handler);
            this.eventListeners.push({ element: button, type: 'click', handler });
        });
    }

    showAddProductForm() {
        this.show('#addProductForm');
        this.clearProductForm();
    }

    async handleProductFormSubmit(e) {
        const form = e.target;
        
        // Validación básica
        const productIdEl = /** @type {HTMLInputElement|null} */ (document.querySelector('#newProductId'));
        const productNameEl = /** @type {HTMLInputElement|null} */ (document.querySelector('#newProductName'));
        const productId = (productIdEl && productIdEl.value) ? productIdEl.value.trim() : '';
        const productName = (productNameEl && productNameEl.value) ? productNameEl.value.trim() : '';
        
        if (!productId) {
            this.showToast('El ID del producto es requerido', 'error');
            return;
        }
        
        if (!productName) {
            this.showToast('El nombre del producto es requerido', 'error');
            return;
        }

        const formData = new FormData(form);
        const productData = {
            id: productId,
            nombre: productName,
            descripcion: String(formData.get('descripcion') || '').trim() || '',
            marca: String(formData.get('marca') || '').trim() || '',
            categoria: String(formData.get('categoria') || '').trim() || '',
            unidad: String(formData.get('unidad') || '').trim(),
            cantidad: parseInt(String(formData.get('stock') || '0')) || 0,
            stockMinimo: parseInt(String(formData.get('stockMinimo') || '1')) || 1,
            fechaCreacion: new Date().toISOString()
        };
        
        // Verificar si es nuevo o edición
        const isEdit = document.querySelector('#btnAddProduct').textContent.includes('Actualizar');
        const existingProductId = isEdit ? formData.get('originalId') : null;
        
        try {
            if (isEdit && existingProductId) {
                await this.updateProduct(existingProductId, productData);
            } else {
                await this.addProduct(productData);
            }
        } catch (error) {
            console.error('❌ Error guardando producto:', error);
            this.showToast('Error al guardar producto', 'error');
        }
    }

    async addProduct(productData) {
        try {
            if (this.DBManager && typeof this.DBManager.agregarProducto === 'function') {
                const producto = await this.DBManager.agregarProducto(productData);
                this.showToast('✅ Producto agregado correctamente', 'success');
                this.clearProductForm();
                this.hide('#addProductForm');
                this.renderProductos();
                return producto;
            } else {
                // Check for duplicates across both data sources
                const existing = this.findProducto(productData.id);
                if (existing) {
                    this.showToast('El ID del producto ya existe', 'error');
                    return;
                }
                await this.addProducto(productData);
                await this.saveToStorage();
                this.showToast('✅ Producto agregado correctamente', 'success');
                this.clearProductForm();
                this.hide('#addProductForm');
                this.renderProductos();
            }
        } catch (error) {
            console.error('❌ Error agregando producto:', error);
            this.showToast(`Error: ${error.message}`, 'error');
            // Propagar el error para que el llamador pueda manejarlo (por ej. tests esperan rechazo)
            throw error;
        }
    }

    editProduct(productId) {
        const producto = this.findProducto(productId);
        if (!producto) {
            this.showToast('Producto no encontrado', 'error');
            return;
        }

        // Llenar formulario de forma segura (verificar existencia de elementos)
        const setIfExists = (selector, value) => {
            const el = document.querySelector(selector);
            if (!el) return;
            if (el instanceof HTMLInputElement || el instanceof HTMLSelectElement || el instanceof HTMLTextAreaElement) {
                el.value = value;
            } else {
                el.textContent = value;
            }
        };

        setIfExists('#newProductId', producto.id);
        setIfExists('#newProductName', producto.nombre);
        setIfExists('#newProductDescription', producto.descripcion || '');
        setIfExists('#newProductMarca', producto.marca || '');
        setIfExists('#newProductCategoria', producto.categoria || '');
        setIfExists('#newProductUnit', producto.unidad);
        setIfExists('#newProductStock', producto.cantidad || 0);
        setIfExists('#newProductMinStock', producto.stockMinimo || 1);

        // Agregar campo oculto para ID original
        /** @type {HTMLInputElement|null} */
        let originalIdInput = /** @type {HTMLInputElement|null} */ (document.querySelector('#originalProductId'));
        if (!originalIdInput) {
            originalIdInput = document.createElement('input');
            originalIdInput.type = 'hidden';
            originalIdInput.id = 'originalProductId';
            originalIdInput.name = 'originalId';
            const form = document.querySelector('#addProductForm') || document.body;
            form.appendChild(originalIdInput);
        }
        if (originalIdInput) originalIdInput.value = productId;

        this.show('#addProductForm');
        document.querySelector('#btnAddProduct').textContent = 'Actualizar Producto';
        
        this.showToast(`✏️ Editando: ${producto.nombre}`, 'info');
    }

    async updateProduct(productId, productData) {
        try {
            if (this.DBManager && typeof this.DBManager.actualizarProducto === 'function') {
                const producto = await this.DBManager.actualizarProducto(productId, productData);
                this.showToast('✅ Producto actualizado correctamente', 'success');
                this.clearProductForm();
                this.hide('#addProductForm');
                this.resetProductFormButton();
                this.renderProductos();
                return producto;
            } else {
                const productoIndex = this.getProductos().findIndex(p => p.id === productId);
                if (productoIndex === -1) {
                    this.showToast('Producto no encontrado', 'error');
                    return;
                }

                // Prefer DBManager if available
                await this.updateProducto(productId, productData);

                await this.saveToStorage();
                this.showToast('✅ Producto actualizado correctamente', 'success');
                this.clearProductForm();
                this.hide('#addProductForm');
                this.resetProductFormButton();
                this.renderProductos();
            }
        } catch (error) {
            console.error('❌ Error actualizando producto:', error);
            this.showToast(`Error: ${error.message}`, 'error');
            throw error;
        }
    }

    async deleteProduct(productId) {
        try {
            const producto = this.findProducto(productId);
            if (!producto) {
                this.showToast('Producto no encontrado', 'error');
                return;
            }

            if (!confirm(`¿Está seguro de que desea eliminar "${producto.nombre}"?`)) {
                return;
            }

            if (this.DBManager && typeof this.DBManager.eliminarProducto === 'function') {
                await this.DBManager.eliminarProducto(productId);
            } else {
                await this.deleteProducto(productId);
                await this.saveToStorage();
            }
            
            this.showToast('✅ Producto eliminado', 'success');
            this.renderProductos();
        } catch (error) {
            console.error('❌ Error eliminando producto:', error);
            this.showToast(`Error: ${error.message}`, 'error');
            throw error;
        }
    }

    clearProductForm() {
        const fields = [
            'newProductId', 'newProductName', 'newProductDescription',
            'newProductMarca', 'newProductUnit', 'newProductStock', 'newProductMinStock'
        ];
        
        fields.forEach(field => {
            const element = /** @type {HTMLInputElement|HTMLSelectElement|HTMLTextAreaElement|null} */ (document.querySelector(`#${field}`));
            if (element) {
                if (field === 'newProductStock' || field === 'newProductMinStock') {
                    element.value = field === 'newProductStock' ? '0' : '1';
                } else {
                    element.value = '';
                }
            }
        });
        
        const categoriaSelect = /** @type {HTMLSelectElement|null} */ (document.querySelector('#newProductCategoria'));
        if (categoriaSelect) {
            categoriaSelect.value = '';
        }
        
        const originalIdInput = document.querySelector('#originalProductId');
        if (originalIdInput) {
            originalIdInput.remove();
        }
    }

    resetProductFormButton() {
        const btnAddProduct = document.querySelector('#btnAddProduct');
        if (btnAddProduct) {
            btnAddProduct.textContent = 'Guardar producto';
        }
    }

    buscarProductos(termino) {
        const productos = this.getProductos();
        if (!termino) {
            this.renderProductos();
            return;
        }

        const terminoLower = termino.toLowerCase();
        const productosFiltrados = productos.filter(producto => 
            producto.id.toLowerCase().includes(terminoLower) ||
            producto.nombre.toLowerCase().includes(terminoLower) ||
            (producto.descripcion && producto.descripcion.toLowerCase().includes(terminoLower)) ||
            (producto.marca && producto.marca.toLowerCase().includes(terminoLower)) ||
            (producto.categoria && producto.categoria.toLowerCase().includes(terminoLower))
        );

        this.renderProductosFiltrados(productosFiltrados);
    }

    renderProductosFiltrados(productosFiltrados) {
        const productosLista = document.querySelector('#productosLista');
        if (!productosLista) return;

        if (productosFiltrados.length === 0) {
            productosLista.innerHTML = `
                <li class="list-item">
                    <div style="padding: 20px; text-align: center; color: var(--text-muted);">
                        🔍 No se encontraron productos que coincidan con la búsqueda
                    </div>
                </li>
            `;
            return;
        }

        this.renderProductos();
    }

    // ========== MÉTODOS DEL SISTEMA ==========
    updateSystemIndicators() {
        const productos = this.getProductos();
        
        const elements = {
            '#productCount': productos.length,
            '#lowStockCount': productos.filter(p => p.cantidad > 0 && p.cantidad <= (p.stockMinimo || 1)).length,
            '#zeroStockCount': productos.filter(p => p.cantidad === 0).length,
            '#productCountHeader': productos.length,
            '#lowStockCountHeader': productos.filter(p => p.cantidad > 0 && p.cantidad <= (p.stockMinimo || 1)).length,
            '#zeroStockCountHeader': productos.filter(p => p.cantidad === 0).length
        };
        
        Object.entries(elements).forEach(([selector, value]) => {
            const element = document.querySelector(selector);
            if (element) {
                element.textContent = String(value);
            }
        });
    }

    mostrarSugerencias() {
        const sugerencias = this.sistemaSugerencias || null;
        if (sugerencias) {
            if (typeof sugerencias.actualizarSugerencias === 'function') sugerencias.actualizarSugerencias();
            this.showModal('#sugerenciasModal');
        } else {
            this.showToast('Sistema de sugerencias no disponible', 'error');
        }
    }

    crearBackup() {
        const backupSys = this.sistemaBackup || null;
        if (backupSys) {
            const backupId = backupSys.crearBackup('manual');
            if (backupId) {
                this.showToast('Backup creado correctamente', 'success');
            }
        } else {
            this.showToast('Sistema de backup no disponible', 'error');
        }
    }

    restaurarBackup() {
        const input = /** @type {HTMLInputElement|null} */ (document.querySelector('#inputRestoreJSON'));
        if (input) {
            input.click();
            input.onchange = (e) => {
                const target = /** @type {HTMLInputElement} */ (e.target);
                const file = target && target.files ? target.files[0] : null;
                if (file) {
                    const backupSys = this.sistemaBackup || null;
                    if (backupSys) {
                        backupSys.importarBackup(file)
                        .then(() => {
                            this.showToast('Backup restaurado correctamente', 'success');
                            setTimeout(() => location.reload(), 1000);
                        })
                        .catch(error => {
                            this.showToast(`Error restaurando backup: ${error.message}`, 'error');
                        });
                    }
                }
            };
        }
    }

    mostrarDiagnostico() {
        const modal = document.querySelector('#diagnosticoModal');
        if (modal) {
            const diagnosticoContent = document.querySelector('#diagnosticoContent');
            if (diagnosticoContent) {
                const systemStatus = this.getSystemStatus();
                diagnosticoContent.innerHTML = `
                    <div style="font-family: monospace; white-space: pre-wrap;">
${JSON.stringify(systemStatus, null, 2)}
                    </div>
                `;
            }
            this.showModal('#diagnosticoModal');
        }
    }

    getSystemStatus() {
        return {
            baseDatos: {
                productos: this.getProductos().length || 0,
                proveedores: (this.DBManager && this.DBManager.DB) ? (this.DBManager.DB.proveedores?.length || 0) : (this.proveedoresCache?.length || 0),
                solicitantes: (this.DBManager && this.DBManager.DB) ? (this.DBManager.DB.solicitantes?.length || 0) : (this.solicitantesCache?.length || 0)
            },
            componentes: {
                DBManager: !!this.DBManager,
                UIManager: !!this,
                sistemaAuditoria: !!this.sistemaAuditoria,
                sistemaBackup: !!this.sistemaBackup,
                sistemaSugerencias: !!this.sistemaSugerencias
            },
            ui: {
                vistaActual: this.currentView,
                listenersActivos: this.eventListeners.length
            },
            timestamp: new Date().toISOString()
        };
    }

    async limpiarSistema() {
        if (confirm('¿Está seguro de que desea limpiar TODOS los datos del sistema? Esta acción no se puede deshacer.')) {
            if (this.DBManager && typeof this.DBManager.limpiarBaseDeDatos === 'function') {
                this.DBManager.limpiarBaseDeDatos();
            } else {
                if (typeof window !== 'undefined') {
                    this.productosCache = [];
                    this.proveedoresCache = [];
                    this.solicitantesCache = [];
                }
            }
            
            if (await this.saveToStorage()) {
                this.renderProductos();
                this.updateSystemIndicators();
                this.showToast('Sistema limpiado correctamente', 'success');
                
                const auditoria = this.sistemaAuditoria || null;
                if (auditoria && typeof auditoria.registrar === 'function') {
                    auditoria.registrar('SISTEMA_LIMPIADO', 'Todos los datos fueron eliminados', 'warn');
                }
            }
        }
    }

    exportarCSV() {
        try {
            const productos = this.getProductos();
            if (productos.length === 0) {
                this.showToast('No hay productos para exportar', 'warning');
                return;
            }

            let csv = 'ID,Nombre,Descripción,Marca,Categoría,Unidad,Cantidad,Stock Mínimo\n';
            
            productos.forEach(producto => {
                const row = [
                    producto.id || '',
                    producto.nombre || '',
                    producto.descripcion || '',
                    producto.marca || '',
                    producto.categoria || '',
                    producto.unidad || '',
                    producto.cantidad || 0,
                    producto.stockMinimo || 1
                ].map(field => `"${String(field).replace(/"/g, '""')}"`).join(',');
                
                csv += row + '\n';
            });

            const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `productos_pinfra_${new Date().toISOString().split('T')[0]}.csv`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);

            this.showToast('CSV exportado correctamente', 'success');
        } catch (error) {
            console.error('❌ Error exportando CSV:', error);
            this.showToast('Error al exportar CSV', 'error');
        }
    }

    exportarSugerencias() {
        const sugerencias = this.sistemaSugerencias || null;
        if (sugerencias && typeof sugerencias.exportarSugerencias === 'function') {
            sugerencias.exportarSugerencias();
        } else {
            this.showToast('Sistema de sugerencias no disponible', 'error');
        }
    }

    generarOrdenesCompra() {
        const sugerencias = this.sistemaSugerencias || null;
        if (sugerencias && typeof sugerencias.generarOrdenesCompra === 'function') {
            sugerencias.generarOrdenesCompra();
        } else {
            this.showToast('Sistema de sugerencias no disponible', 'error');
        }
    }

    async saveToStorage() {
        try {
                if (this.DBManager && typeof this.DBManager.guardarBaseDeDatos === 'function') {
                    return await this.DBManager.guardarBaseDeDatos();
            } else {
                const data = {
                    productos: this.getProductos(),
                    proveedores: (this.DBManager && this.DBManager.DB) ? this.DBManager.DB.proveedores : (this.proveedoresCache || []),
                    solicitantes: (this.DBManager && this.DBManager.DB) ? this.DBManager.DB.solicitantes : (this.solicitantesCache || []),
                    configuracion: {
                        version: '2.3-FALLBACK',
                        ultimaActualizacion: new Date().toISOString()
                    }
                };
                localStorage.setItem('pinfraAlmacenDB', JSON.stringify(data));
                return true;
            }
        } catch (error) {
            console.error('❌ Error guardando datos:', error);
            this.showToast('Error al guardar datos', 'error');
            return false;
        }
    }

    // ========== MÉTODOS DE UTILIDAD ==========
    show(selector) {
        const element = typeof selector === 'string' ? document.querySelector(selector) : selector;
        if (element) element.classList.remove('hidden');
    }

    hide(selector) {
        const element = typeof selector === 'string' ? document.querySelector(selector) : selector;
        if (element) element.classList.add('hidden');
    }

    showModal(selector) {
        const modal = document.querySelector(selector);
        if (modal) {
            modal.classList.remove('hidden');
            modal.setAttribute('aria-hidden', 'false');
        }
    }

    hideModal(selector) {
        const modal = document.querySelector(selector);
        if (modal) {
            modal.classList.add('hidden');
            modal.setAttribute('aria-hidden', 'true');
        }
    }

    showToast(mensaje, tipo = 'info') {
        console.log(`📢 ${tipo.toUpperCase()}: ${mensaje}`);
        const toast = document.querySelector('#toast');
        if (toast && (toast instanceof HTMLElement)) {
            toast.textContent = mensaje;
            toast.className = 'toast';
            const colores = {
                'error': '#e74c3c', 'success': '#27ae60', 
                'warning': '#f39c12', 'info': '#3498db'
            };
            toast.style.background = colores[tipo] || colores.info;
            this.show(toast);
            setTimeout(() => this.hide(toast), 4000);
        }
    }

    escapeHtml(text) {
        if (!text) return '';
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }

    clearEventListeners() {
        this.eventListeners.forEach(({ element, type, handler }) => {
            element.removeEventListener(type, handler);
        });
        this.eventListeners = [];
    }

    // ========== VISTAS SIMPLIFICADAS ==========
    renderEntradas() {
        const viewEntradas = document.querySelector('#view-entradas');
        if (!viewEntradas) return;

        viewEntradas.innerHTML = `
            <div class="card">
                <div class="card-header">
                    <h2>📥 Gestión de Entradas</h2>
                    <button class="btn primary" type="button" id="btnNuevaEntrada">
                        ➕ Nueva Entrada
                    </button>
                </div>
                <div class="card-content">
                    <p>Módulo de entradas en desarrollo...</p>
                    <p>Total de productos: ${this.getProductos().length || 0}</p>
                </div>
            </div>
        `;

        // Configurar botón de nueva entrada
        const btnNuevaEntrada = document.querySelector('#btnNuevaEntrada');
        if (btnNuevaEntrada) {
            const handler = () => this.showToast('Funcionalidad de entradas en desarrollo', 'info');
            btnNuevaEntrada.addEventListener('click', handler);
            this.eventListeners.push({ element: btnNuevaEntrada, type: 'click', handler });
        }
    }

    renderRequisiciones() {
        const viewRequisiciones = document.querySelector('#view-requisiciones');
        if (!viewRequisiciones) return;

        viewRequisiciones.innerHTML = `
            <div class="card">
                <div class="card-header">
                    <h2>📋 Gestión de Requisiciones</h2>
                    <button class="btn primary" type="button" id="btnNuevaRequisicion">
                        ➕ Nueva Requisición
                    </button>
                </div>
                <div class="card-content">
                    <p>Módulo de requisiciones en desarrollo...</p>
                    <p>Productos con stock bajo: ${this.getProductos().filter(p => p.cantidad > 0 && p.cantidad <= (p.stockMinimo || 1)).length || 0}</p>
                </div>
            </div>
        `;

        const btnNuevaRequisicion = document.querySelector('#btnNuevaRequisicion');
        if (btnNuevaRequisicion) {
            const handler = () => this.showToast('Funcionalidad de requisiciones en desarrollo', 'info');
            btnNuevaRequisicion.addEventListener('click', handler);
            this.eventListeners.push({ element: btnNuevaRequisicion, type: 'click', handler });
        }
    }

    renderSalidas() {
        const viewSalidas = document.querySelector('#view-salidas');
        if (!viewSalidas) return;

        viewSalidas.innerHTML = `
            <div class="card">
                <div class="card-header">
                    <h2>📤 Gestión de Salidas</h2>
                    <button class="btn primary" type="button" id="btnNuevaSalida">
                        ➕ Nueva Salida
                    </button>
                </div>
                <div class="card-content">
                    <p>Módulo de salidas en desarrollo...</p>
                </div>
            </div>
        `;

        const btnNuevaSalida = document.querySelector('#btnNuevaSalida');
        if (btnNuevaSalida) {
            const handler = () => this.showToast('Funcionalidad de salidas en desarrollo', 'info');
            btnNuevaSalida.addEventListener('click', handler);
            this.eventListeners.push({ element: btnNuevaSalida, type: 'click', handler });
        }
    }

    renderReportes() {
        const viewReportes = document.querySelector('#view-reportes');
        if (!viewReportes) return;

        viewReportes.innerHTML = `
            <div class="card">
                <div class="card-header">
                    <h2>📊 Reportes del Sistema</h2>
                </div>
                <div class="card-content">
                    <div class="stats-grid">
                        <div class="stat-card">
                            <h3>📦 Productos</h3>
                            <p class="stat-number">${this.getProductos().length || 0}</p>
                        </div>
                        <div class="stat-card">
                            <h3>⚠️ Stock Bajo</h3>
                            <p class="stat-number">${this.getProductos().filter(p => p.cantidad > 0 && p.cantidad <= (p.stockMinimo || 1)).length || 0}</p>
                        </div>
                        <div class="stat-card">
                            <h3>🔴 Agotados</h3>
                            <p class="stat-number">${this.getProductos().filter(p => p.cantidad === 0).length || 0}</p>
                        </div>
                    </div>
                </div>
            </div>
        `;
    }

    renderAuditoria() {
        const viewAuditoria = document.querySelector('#view-auditoria');
        if (!viewAuditoria) return;

        viewAuditoria.innerHTML = `
            <div class="card">
                <div class="card-header">
                    <h2>🛡️ Auditoría del Sistema</h2>
                </div>
                <div class="card-content">
                    <p>Registros de auditoría del sistema.</p>
                    ${ (this.sistemaAuditoria) ? `
                        <div class="audit-log">
                            <h3>Últimos eventos:</h3>
                            <pre style="background: var(--bg-secondary); padding: 10px; border-radius: 4px; max-height: 300px; overflow-y: auto;">
${JSON.stringify((this.sistemaAuditoria ? this.sistemaAuditoria.obtenerRegistros() : []).slice(-5), null, 2)}
                            </pre>
                        </div>
                    ` : '<p>Sistema de auditoría no disponible</p>'}
                </div>
            </div>
        `;
    }

    // ========== IMPORTACIÓN EXCEL ==========
    async importarExcel(event) {
        const target = /** @type {HTMLInputElement} */ (event.target);
        const file = target && target.files ? target.files[0] : null;
        if (!file) {
            this.showToast('No se seleccionó ningún archivo', 'error');
            return;
        }

        this.showToast('📊 Procesando archivo Excel...', 'info');
        
        try {
            // Simular procesamiento
            setTimeout(() => {
                this.showToast('✅ Archivo Excel procesado (simulación)', 'success');
                if (target) target.value = '';
            }, 2000);
        } catch (error) {
            console.error('❌ Error importando Excel:', error);
            this.showToast(`Error importando Excel: ${error.message}`, 'error');
        }
    }

    // ========== DESTRUCTOR ==========
    destroy() {
        this.clearEventListeners();
        this.isInitialized = false;
        console.log('🧹 UIManager limpiado correctamente');
    }
}

// Inicializar UIManager global
// Mantener la instancia global: si no existe, crearla
// Do not auto-initialize UIManager; main.js will handle it

// Proveer compatibilidad CommonJS para tests (Node/Jest)
// CommonJS fallback
// ES Modules only - CommonJS removed

console.log('✅ ui-functions.js FUNCIONAL cargado correctamente');