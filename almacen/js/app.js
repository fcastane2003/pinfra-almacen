/* ========================= CONFIGURACIÓN INICIAL ========================= */
const DB_KEYS = {
    PRODUCTOS: 'almacen_productos',
    ENTRADAS: 'almacen_entradas', 
    SALIDAS: 'almacen_salidas',
    REQUISICIONES: 'almacen_requisiciones',
    SOLICITANTES: 'almacen_solicitantes',
    PROVEEDORES: 'almacen_proveedores',
    ORDENES_COMPRA: 'almacen_ordenes_compra',
    MOVIMIENTOS: 'almacen_movimientos'
};

let DB = {
    productos: [],
    entradas: [],
    salidas: [],
    requisiciones: [],
    solicitantes: [],
    proveedores: [],
    ordenesCompra: [],
    movimientos: []
};

// Usuario actual
const USUARIO_ACTUAL = {
    nombre: "Francisco Castañeda Monroy",
    rol: "Almacén",
    usuario: "almacen01"
};

/* ========================= GESTIÓN DE ERRORES MEJORADA ========================= */
const ErrorHandler = {
    handle(error, context = 'Sistema') {
        console.error(`[${context}]`, error);
        
        const messages = {
            'QuotaExceededError': '💾 Espacio de almacenamiento lleno. Realice un backup y limpie datos antiguos.',
            'SyntaxError': '📄 Error en formato de datos. Verifique los archivos de backup.',
            'TypeError': '🔧 Error de tipo de datos. Contacte al administrador.',
            'Default': '⚠️ Error inesperado. Verifique la consola para detalles.'
        };
        
        const userMessage = messages[error.name] || messages['Default'];
        showToast(userMessage, 'error');
        
        // Log detallado para administradores
        if(USUARIO_ACTUAL.rol === 'Almacén') {
            console.group(`🔍 Error Detallado - ${context}`);
            console.error('Mensaje:', error.message);
            console.error('Stack:', error.stack);
            console.groupEnd();
        }
    }
};

/* ========================= UTILIDADES ========================= */
function qs(selector) { 
    return document.querySelector(selector); 
}

function qsa(selector) { 
    return document.querySelectorAll(selector); 
}

function showToast(message, type = 'success') {
    const toast = qs('#toast');
    toast.textContent = message;
    toast.className = `toast ${type}`;
    toast.classList.remove('hidden');
    
    setTimeout(() => {
        toast.classList.add('hidden');
    }, 3000);
}

function formatDate(date = new Date()) {
    return date.toISOString().slice(0, 10);
}

function formatDateTime(date = new Date()) {
    return date.toLocaleString('es-MX');
}

/* ========================= GESTIÓN DE DATOS ========================= */
function loadDB() {
    Object.keys(DB_KEYS).forEach(key => {
        const stored = localStorage.getItem(DB_KEYS[key]);
        if (stored) {
            try {
                DB[key.toLowerCase()] = JSON.parse(stored);
            } catch (e) {
                console.error(`Error loading ${key}:`, e);
                DB[key.toLowerCase()] = [];
            }
        }
    });
    
    // Actualizar usuario en sidebar
    updateUsuarioSidebar();
    
    // Si no hay datos, inicializar vacío (no con datos de ejemplo)
    if (DB.productos.length === 0 && DB.solicitantes.length === 0) {
        // Solo inicializar estructura vacía
        initEmptyData();
    }
}

function updateUsuarioSidebar() {
    const sidebarFooter = qs('.sidebar-footer');
    if (sidebarFooter) {
        sidebarFooter.innerHTML = `<small>Usuario: <strong>${USUARIO_ACTUAL.nombre}</strong></small>`;
    }
}

function initEmptyData() {
    // Estructura vacía para empezar desde cero
    DB.productos = [];
    DB.solicitantes = [];
    DB.proveedores = [];
    DB.requisiciones = [];
    DB.entradas = [];
    DB.salidas = [];
    DB.movimientos = [];
    
    saveDB();
}

function saveDB() {
    Object.keys(DB_KEYS).forEach(key => {
        localStorage.setItem(DB_KEYS[key], JSON.stringify(DB[key.toLowerCase()]));
    });
}

function backupData() {
    try {
        const data = {};
        Object.keys(DB_KEYS).forEach(key => {
            data[key] = DB[key.toLowerCase()];
        });
        
        const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `backup-almacen-${formatDate()}.json`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        
        showToast('Backup creado correctamente');
    } catch (error) {
        ErrorHandler.handle(error, 'Backup Data');
    }
}

function restoreData(event) {
    try {
        const file = event.target.files[0];
        if (!file) return;
        
        const reader = new FileReader();
        reader.onload = function(e) {
            try {
                const data = JSON.parse(e.target.result);
                Object.keys(DB_KEYS).forEach(key => {
                    if (data[key]) {
                        DB[key.toLowerCase()] = data[key];
                    }
                });
                saveDB();
                showToast('Datos restaurados correctamente');
                
                // Recargar la vista actual
                const activeView = qs('.menu-item.active')?.dataset.view;
                if (activeView) {
                    switchView(activeView);
                }
                
                // Validar integridad después de restaurar
                setTimeout(validateDataIntegrity, 500);
            } catch (error) {
                ErrorHandler.handle(error, 'Restaurar Datos');
            }
        };
        reader.onerror = () => ErrorHandler.handle(new Error('Error leyendo archivo'), 'Restaurar Datos');
        reader.readAsText(file);
        
        // Limpiar input
        event.target.value = '';
    } catch (error) {
        ErrorHandler.handle(error, 'Restaurar Datos');
    }
}

// FUNCIÓN NUEVA: Limpiar todo el sistema
function limpiarSistema() {
    if (!confirm('¿ESTÁ SEGURO DE LIMPIAR TODO EL SISTEMA?\n\nEsta acción eliminará todos los datos y no se puede deshacer.')) {
        return;
    }
    
    if (!confirm('¿CONFIRMA QUE DESEA ELIMINAR TODOS LOS DATOS?\n\nSe borrarán productos, requisiciones, entradas, salidas, etc.')) {
        return;
    }
    
    // Limpiar todo el localStorage
    Object.keys(DB_KEYS).forEach(key => {
        localStorage.removeItem(DB_KEYS[key]);
    });
    
    // Reinicializar DB vacía
    initEmptyData();
    
    showToast('Sistema limpiado correctamente. Puede importar datos desde Excel.');
    
    // Recargar vista actual
    const activeView = qs('.menu-item.active')?.dataset.view;
    if (activeView) {
        switchView(activeView);
    }
}

/* ========================= VALIDACIÓN DE INTEGRIDAD ========================= */
function validateDataIntegrity() {
    const issues = [];
    console.group('🔍 Validación de Integridad de Datos');
    
    // 1. Verificar productos huérfanos en movimientos
    (DB.entradas || []).forEach(entrada => {
        (entrada.items || []).forEach(item => {
            if (!DB.productos.find(p => p.productId === item.productId)) {
                issues.push(`❌ Producto ${item.productId} en entrada ${entrada.id} no existe`);
            }
        });
    });
    
    (DB.salidas || []).forEach(salida => {
        (salida.items || []).forEach(item => {
            if (!DB.productos.find(p => p.productId === item.productId)) {
                issues.push(`❌ Producto ${item.productId} en salida ${salida.id} no existe`);
            }
        });
    });
    
    // 2. Verificar stock negativo
    (DB.productos || []).forEach(producto => {
        if (producto.stock < 0) {
            issues.push(`⚠️ Stock negativo: ${producto.productName} (${producto.stock})`);
        }
    });
    
    // 3. Verificar solicitantes huérfanos en requisiciones
    (DB.requisiciones || []).forEach(req => {
        if (req.solicitanteId && !DB.solicitantes.find(s => s.id === req.solicitanteId)) {
            issues.push(`👤 Solicitante ${req.solicitanteId} en requisición ${req.id} no existe`);
        }
    });
    
    // 4. Verificar requisiciones huérfanas en salidas
    (DB.salidas || []).forEach(salida => {
        if (salida.requisicionId && !DB.requisiciones.find(r => r.id === salida.requisicionId)) {
            issues.push(`📋 Requisición ${salida.requisicionId} en salida ${salida.id} no existe`);
        }
    });
    
    if (issues.length > 0) {
        console.warn('Problemas encontrados:', issues);
        if(issues.length > 3) {
            showToast(`⚠️ Se encontraron ${issues.length} problemas de integridad. Verifique consola.`, 'warning');
        }
        
        // Crear reporte descargable
        if(USUARIO_ACTUAL.rol === 'Almacén' && issues.length > 10) {
            createIntegrityReport(issues);
        }
    } else {
        console.info('✅ Integridad de datos validada correctamente');
    }
    
    console.groupEnd();
    return issues;
}

function createIntegrityReport(issues) {
    const report = `Reporte de Integridad - ${formatDateTime()}\n\n` + issues.join('\n');
    const blob = new Blob([report], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `reporte-integridad-${formatDate()}.txt`;
    a.style.display = 'none';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    
    console.info('📄 Reporte de integridad generado y descargado');
}

/* ========================= SISTEMA DE NOTIFICACIONES ========================= */
function checkLowStockNotifications() {
    const lowStockProducts = (DB.productos || []).filter(p => p.stock <= p.minStock);
    
    if (lowStockProducts.length > 0) {
        // Mostrar notificación persistente en productos
        let notificationBadge = qs('#lowStockBadge');
        if (!notificationBadge) {
            notificationBadge = document.createElement('div');
            notificationBadge.id = 'lowStockBadge';
            notificationBadge.style.cssText = `
                position: fixed;
                top: 80px;
                right: 20px;
                background: var(--error);
                color: white;
                padding: 8px 16px;
                border-radius: 20px;
                font-size: 14px;
                font-weight: bold;
                z-index: 999;
                box-shadow: 0 4px 12px rgba(239, 68, 68, 0.3);
                cursor: pointer;
                transition: all 0.3s ease;
            `;
            notificationBadge.onclick = () => {
                switchView('productos');
                const searchInput = qs('#searchProducto');
                if (searchInput) {
                    searchInput.value = 'stock:bajo';
                    searchInput.focus();
                }
                renderProductos();
            };
            document.body.appendChild(notificationBadge);
        }
        
        notificationBadge.innerHTML = `⚠️ ${lowStockProducts.length} productos con stock bajo`;
        
        // Agregar animación de parpadeo para alertas críticas
        const criticalProducts = lowStockProducts.filter(p => p.stock === 0);
        if (criticalProducts.length > 0) {
            notificationBadge.style.background = '#dc2626';
            notificationBadge.innerHTML = `🚨 ${criticalProducts.length} productos SIN STOCK`;
            notificationBadge.style.animation = 'pulse 2s infinite';
        }
        
        // Log detallado en consola
        console.group('📢 Productos con Stock Bajo:');
        lowStockProducts.forEach(product => {
            const status = product.stock === 0 ? '🚨 SIN STOCK' : '⚠️ Stock bajo';
            console.warn(`• ${product.productName}: ${product.stock} ${product.unit} (Mínimo: ${product.minStock}) - ${status}`);
        });
        console.groupEnd();
        
    } else {
        // Remover notificación si no hay stock bajo
        const existingBadge = qs('#lowStockBadge');
        if (existingBadge) {
            existingBadge.remove();
        }
    }
}

// Ejecutar después de cada cambio en productos
function updateStockNotifications() {
    setTimeout(checkLowStockNotifications, 100);
}

// Agregar CSS para animación de pulso
function addNotificationStyles() {
    if (!qs('#notificationStyles')) {
        const style = document.createElement('style');
        style.id = 'notificationStyles';
        style.textContent = `
            @keyframes pulse {
                0% { transform: scale(1); }
                50% { transform: scale(1.05); }
                100% { transform: scale(1); }
            }
            
            .stock-critical {
                background: #dc2626 !important;
                color: white !important;
                animation: pulse 1.5s infinite;
            }
        `;
        document.head.appendChild(style);
    }
}

/* ========================= MÓDULO PRODUCTOS MEJORADO ========================= */
let currentRenderBatch = null;

function renderProductos() {
    const ul = qs('#productosLista');
    const searchTerm = qs('#searchProducto')?.value.toLowerCase() || '';
    
    let productos = DB.productos || [];
    
    // Cancelar renderizado anterior si está en progreso
    if (currentRenderBatch) {
        clearTimeout(currentRenderBatch);
        currentRenderBatch = null;
    }
    
    if (searchTerm) {
        productos = productos.filter(p => 
            p.productId.toLowerCase().includes(searchTerm) || 
            p.productName.toLowerCase().includes(searchTerm) ||
            (p.description && p.description.toLowerCase().includes(searchTerm)) ||
            (p.marca && p.marca.toLowerCase().includes(searchTerm))
        );
    }
    
    if (!ul) return;
    
    // Mostrar indicador de carga para listas grandes
    if (productos.length > 50) {
        ul.innerHTML = '<li class="no-items">🔄 Cargando productos...</li>';
    }
    
    // Usar requestAnimationFrame para renderizado no bloqueante
    currentRenderBatch = requestAnimationFrame(() => {
        renderProductosBatch(ul, productos, 0, 30);
    });
}

function renderProductosBatch(ul, productos, startIndex, batchSize = 30) {
    const endIndex = Math.min(startIndex + batchSize, productos.length);
    
    // Limpiar solo en el primer lote
    if (startIndex === 0) {
        while (ul.firstChild) {
            ul.removeChild(ul.firstChild);
        }
    }
    
    if (productos.length === 0) {
        ul.innerHTML = '<li class="no-items">No se encontraron productos</li>';
        if (qs('#productCount')) {
            qs('#productCount').textContent = '0';
        }
        currentRenderBatch = null;
        return;
    }
    
    // Fragmento de documento para mejor performance
    const fragment = document.createDocumentFragment();
    
    for (let i = startIndex; i < endIndex; i++) {
        const producto = productos[i];
        const li = document.createElement('li');
        const stockClass = producto.stock <= producto.minStock ? 'stock-low' : '';
        const stockWarning = producto.stock <= producto.minStock ? 
            `<span class="stock-warning">⚠️ Stock mínimo</span>` : '';
        
        li.innerHTML = `
            <div class="product-info">
                <div class="product-header">
                    <strong>${producto.productId}</strong>
                    <span class="product-stock ${stockClass}">${producto.stock} ${producto.unit}</span>
                </div>
                <div><strong>${producto.productName}</strong></div>
                <div class="meta">${producto.description || 'Sin descripción'}</div>
                <div class="meta">
                    ${producto.marca ? `Marca: ${producto.marca} • ` : ''}Mínimo: ${producto.minStock} ${producto.unit} 
                    ${stockWarning}
                </div>
            </div>
            <div class="product-actions">
                <button class="btn small" onclick="editProduct('${producto.productId}')">Editar</button>
                <button class="btn small" onclick="viewProductHistory('${producto.productId}')">Historial</button>
                <button class="btn small ghost" onclick="deleteProduct('${producto.productId}')">Eliminar</button>
            </div>
        `;
        fragment.appendChild(li);
    }
    
    ul.appendChild(fragment);
    
    // Renderizar siguiente lote si hay más elementos
    if (endIndex < productos.length) {
        currentRenderBatch = setTimeout(() => {
            renderProductosBatch(ul, productos, endIndex, batchSize);
        }, 0);
    } else {
        // Actualizar contador solo al final
        if (qs('#productCount')) {
            qs('#productCount').textContent = productos.length;
        }
        currentRenderBatch = null;
        
        // Ejecutar notificaciones de stock
        checkLowStockNotifications();
    }
}

// Función para renderizado filtrado (búsquedas especiales)
function renderProductosFiltrados(productosFiltrados) {
    const ul = qs('#productosLista');
    if (!ul) return;
    
    // Cancelar renderizado anterior
    if (currentRenderBatch) {
        clearTimeout(currentRenderBatch);
        currentRenderBatch = null;
    }
    
    ul.innerHTML = '';
    
    if (productosFiltrados.length === 0) {
        ul.innerHTML = '<li class="no-items">No se encontraron productos</li>';
        if (qs('#productCount')) {
            qs('#productCount').textContent = '0';
        }
        return;
    }
    
    // Renderizado inmediato para listas filtradas (generalmente más pequeñas)
    const fragment = document.createDocumentFragment();
    
    productosFiltrados.forEach(producto => {
        const li = document.createElement('li');
        const stockClass = 'stock-low'; // Siempre stock bajo en filtros especiales
        
        li.innerHTML = `
            <div class="product-info">
                <div class="product-header">
                    <strong>${producto.productId}</strong>
                    <span class="product-stock ${stockClass}">${producto.stock} ${producto.unit}</span>
                </div>
                <div><strong>${producto.productName}</strong></div>
                <div class="meta">${producto.description || 'Sin descripción'}</div>
                <div class="meta">
                    ${producto.marca ? `Marca: ${producto.marca} • ` : ''}Mínimo: ${producto.minStock} ${producto.unit} 
                    <span class="stock-warning">⚠️ Stock mínimo</span>
                </div>
            </div>
            <div class="product-actions">
                <button class="btn small" onclick="editProduct('${producto.productId}')">Editar</button>
                <button class="btn small" onclick="viewProductHistory('${producto.productId}')">Historial</button>
                <button class="btn small ghost" onclick="deleteProduct('${producto.productId}')">Eliminar</button>
            </div>
        `;
        fragment.appendChild(li);
    });
    
    ul.appendChild(fragment);
    
    if (qs('#productCount')) {
        qs('#productCount').textContent = productosFiltrados.length;
    }
    
    checkLowStockNotifications();
}

// FUNCIÓN CORREGIDA: Exportar CSV
function exportarCSV() {
    try {
        if (!DB.productos || DB.productos.length === 0) {
            showToast('No hay productos para exportar', 'warning');
            return;
        }
        
        const headers = ['ID', 'Nombre', 'Descripción', 'Marca', 'Stock', 'Stock Mínimo', 'Unidad'];
        
        // CORREGIDO: Usar punto y coma como separador y manejar comillas correctamente
        const csvData = [
            headers.join(';'), // Cambiado de coma a punto y coma
            ...DB.productos.map(p => [
                p.productId,
                `"${(p.productName || '').replace(/"/g, '""')}"`, // Escapar comillas
                `"${(p.description || '').replace(/"/g, '""')}"`,
                `"${(p.marca || '').replace(/"/g, '""')}"`,
                p.stock,
                p.minStock,
                p.unit
            ].join(';')) // Cambiado de coma a punto y coma
        ].join('\n');
        
        const blob = new Blob(['\uFEFF' + csvData], { type: 'text/csv;charset=utf-8;' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `productos-${formatDate()}.csv`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        
        showToast('CSV exportado correctamente');
    } catch (error) {
        ErrorHandler.handle(error, 'Exportar CSV');
    }
}

function showAddProductForm() {
    const form = qs('#addProductForm');
    if (form) form.classList.remove('hidden');
    const input = qs('#newProductId');
    if (input) input.focus();
}

function hideAddProductForm() {
    const form = qs('#addProductForm');
    if (form) form.classList.add('hidden');
}

function addProduct() {
    try {
        const id = qs('#newProductId')?.value.trim() || '';
        const name = qs('#newProductName')?.value.trim() || '';
        const description = qs('#newProductDescription')?.value.trim() || '';
        const marca = qs('#newProductMarca')?.value.trim() || '';
        const unit = qs('#newProductUnit')?.value.trim() || '';
        const stock = parseInt(qs('#newProductStock')?.value) || 0;
        const minStock = parseInt(qs('#newProductMinStock')?.value) || 1;
        
        if (!id || !name || !unit) {
            showToast('Complete todos los campos requeridos', 'error');
            return;
        }
        
        if (DB.productos.find(p => p.productId === id)) {
            showToast('El ID del producto ya existe', 'error');
            return;
        }
        
        const newProduct = {
            productId: id,
            productName: name,
            description: description,
            marca: marca,
            unit: unit,
            stock: stock,
            minStock: minStock,
            precio: 0,
            iva: 0
        };
        
        DB.productos.push(newProduct);
        saveDB();
        
        showToast('Producto agregado correctamente');
        hideAddProductForm();
        renderProductos();
        updateStockNotifications();
        
        // Limpiar formulario
        const inputs = ['#newProductId', '#newProductName', '#newProductDescription', 
                       '#newProductMarca', '#newProductUnit', '#newProductStock', '#newProductMinStock'];
        inputs.forEach(selector => {
            const input = qs(selector);
            if (input) input.value = '';
        });
        if (qs('#newProductStock')) qs('#newProductStock').value = '0';
        if (qs('#newProductMinStock')) qs('#newProductMinStock').value = '1';
    } catch (error) {
        ErrorHandler.handle(error, 'Agregar Producto');
    }
}

function editProduct(productId) {
    try {
        const producto = DB.productos.find(p => p.productId === productId);
        if (!producto) return;
        
        const newStock = prompt(`Editar stock de ${producto.productName}:`, producto.stock);
        if (newStock !== null && !isNaN(newStock)) {
            const stockAnterior = producto.stock;
            producto.stock = parseInt(newStock);
            
            // Trackear ajuste de stock
            trackProductMovement(productId, 'ajuste', newStock - stockAnterior, 'AJUSTE_MANUAL',
                `Ajuste manual de stock. Anterior: ${stockAnterior}, Nuevo: ${newStock}`);
            
            saveDB();
            renderProductos();
            updateStockNotifications();
            showToast('Stock actualizado');
        }
    } catch (error) {
        ErrorHandler.handle(error, 'Editar Producto');
    }
}

function deleteProduct(productId) {
    try {
        if (!confirm('¿Está seguro de eliminar este producto?')) return;
        
        // Verificar si el producto tiene movimientos
        const hasMovements = DB.entradas.some(e => 
            e.items && e.items.some(item => item.productId === productId)
        ) || DB.salidas.some(s => 
            s.items && s.items.some(item => item.productId === productId)
        );
        
        if (hasMovements) {
            showToast('No se puede eliminar: el producto tiene movimientos registrados', 'error');
            return;
        }
        
        DB.productos = DB.productos.filter(p => p.productId !== productId);
        saveDB();
        renderProductos();
        updateStockNotifications();
        showToast('Producto eliminado');
    } catch (error) {
        ErrorHandler.handle(error, 'Eliminar Producto');
    }
}

// FUNCIÓN MEJORADA: Importar Excel completo
function importarExcel(event) {
    try {
        const file = event.target.files[0];
        if (!file) return;
        
        const reader = new FileReader();
        reader.onload = function(e) {
            try {
                const data = new Uint8Array(e.target.result);
                const workbook = XLSX.read(data, { type: 'array' });
                
                let resultados = {
                    productos: 0,
                    usuarios: 0,
                    proveedores: 0
                };
                
                // Procesar cada hoja del Excel
                workbook.SheetNames.forEach(sheetName => {
                    const worksheet = workbook.Sheets[sheetName];
                    const jsonData = XLSX.utils.sheet_to_json(worksheet);
                    
                    if (sheetName.toLowerCase().includes('producto') || 
                        sheetName.toLowerCase().includes('stock') ||
                        sheetName.toLowerCase().includes('inventario')) {
                        resultados.productos += procesarProductos(jsonData);
                    }
                    else if (sheetName.toLowerCase().includes('usuario')) {
                        resultados.usuarios += procesarUsuarios(jsonData);
                    }
                    else if (sheetName.toLowerCase().includes('proveedor')) {
                        resultados.proveedores += procesarProveedores(jsonData);
                    }
                });
                
                saveDB();
                
                // Actualizar vistas
                renderProductos();
                fillSolicitantesSelect();
                fillProveedoresSelect();
                
                // Mostrar resumen
                let mensaje = 'Importación completada: ';
                const partes = [];
                if (resultados.productos > 0) partes.push(`${resultados.productos} productos`);
                if (resultados.usuarios > 0) partes.push(`${resultados.usuarios} usuarios`);
                if (resultados.proveedores > 0) partes.push(`${resultados.proveedores} proveedores`);
                
                showToast(partes.length > 0 ? mensaje + partes.join(', ') : 'No se encontraron datos para importar');
                
                // Validar integridad después de importar
                setTimeout(validateDataIntegrity, 1000);
                
            } catch (error) {
                ErrorHandler.handle(error, 'Importar Excel');
            }
        };
        reader.onerror = () => ErrorHandler.handle(new Error('Error leyendo archivo'), 'Importar Excel');
        reader.readAsArrayBuffer(file);
    } catch (error) {
        ErrorHandler.handle(error, 'Importar Excel');
    }
}

function procesarProductos(jsonData) {
    let procesados = 0;
    
    jsonData.forEach(row => {
        const id = row['ID'] || row['Id'] || row['id'] || `PROD-${Date.now()}-${Math.random().toString(36).substr(2, 5)}`;
        const nombre = row['Nombre de Producto'] || row['Nombre'] || row['Producto'] || '';
        const descripcion = row['Descripción'] || row['Descripcion'] || '';
        const marca = row['Marca'] || '';
        const cantidad = parseInt(row['Cantidad']) || parseInt(row['Stock']) || 0;
        const unidad = row['Unidad'] || 'Pza';
        
        if (nombre) {
            const productoExistente = DB.productos.find(p => p.productId === id);
            
            if (productoExistente) {
                // Actualizar producto existente
                productoExistente.productName = nombre;
                productoExistente.description = descripcion;
                productoExistente.marca = marca;
                productoExistente.stock = cantidad;
                productoExistente.unit = unidad;
            } else {
                // Crear nuevo producto
                DB.productos.push({
                    productId: id,
                    productName: nombre,
                    description: descripcion,
                    marca: marca,
                    stock: cantidad,
                    minStock: 1,
                    unit: unidad,
                    precio: 0,
                    iva: 0
                });
            }
            procesados++;
        }
    });
    
    return procesados;
}

function procesarUsuarios(jsonData) {
    let procesados = 0;
    
    jsonData.forEach(row => {
        const id = row['ID'] || row['Id'] || row['id'] || `US-${Date.now()}`;
        const nombre = row['Nombre'] || row['NOMBRE'] || '';
        const rol = row['Rol'] || row['ROL'] || '';
        const turno = row['Turno'] || row['TURNO'] || 'Matutino';
        const area = row['Área'] || row['Area'] || row['AREA'] || 'Servicios Generales';
        
        if (nombre && rol) {
            const usuarioExistente = DB.solicitantes.find(u => u.id === id);
            
            if (usuarioExistente) {
                // Actualizar usuario existente
                usuarioExistente.nombre = nombre;
                usuarioExistente.rol = rol;
                usuarioExistente.turno = turno;
                usuarioExistente.area = area;
            } else {
                // Crear nuevo usuario
                DB.solicitantes.push({
                    id: id,
                    nombre: nombre,
                    rol: rol,
                    turno: turno,
                    area: area,
                    activo: true
                });
            }
            procesados++;
        }
    });
    
    return procesados;
}

function procesarProveedores(jsonData) {
    let procesados = 0;
    
    jsonData.forEach(row => {
        const id = row['ID'] || row['Id'] || row['id'] || `PROV-${Date.now()}`;
        const nombre = row['Nombre'] || row['NOMBRE'] || '';
        const telefono = row['Teléfono'] || row['Telefono'] || '';
        const email = row['Correo'] || row['Email'] || '';
        const direccion = row['Dirección'] || row['Direccion'] || '';
        
        if (nombre) {
            const proveedorExistente = DB.proveedores.find(p => p.id === id);
            
            if (proveedorExistente) {
                // Actualizar proveedor existente
                proveedorExistente.nombre = nombre;
                proveedorExistente.telefono = telefono;
                proveedorExistente.email = email;
                proveedorExistente.direccion = direccion;
            } else {
                // Crear nuevo proveedor
                DB.proveedores.push({
                    id: id,
                    nombre: nombre,
                    telefono: telefono,
                    email: email,
                    direccion: direccion,
                    activo: true
                });
            }
            procesados++;
        }
    });
    
    return procesados;
}

/* ========================= HISTORIAL DE MOVIMIENTOS ========================= */
function trackProductMovement(productId, type, quantity, reference, notes = '') {
    const movimiento = {
        id: `MOV-${Date.now()}-${Math.random().toString(36).substr(2, 5)}`,
        productId: productId,
        type: type, // 'entrada', 'salida', 'ajuste'
        quantity: quantity,
        reference: reference, // ID de requisición, entrada, etc.
        user: USUARIO_ACTUAL.nombre,
        timestamp: new Date().toISOString(),
        notes: notes,
        stockAfter: null // Se calculará después
    };
    
    // Calcular stock después del movimiento
    const producto = DB.productos.find(p => p.productId === productId);
    if (producto) {
        movimiento.stockAfter = producto.stock;
    }
    
    if (!DB.movimientos) DB.movimientos = [];
    DB.movimientos.push(movimiento);
    
    // Limitar historial a 1000 movimientos para evitar sobrecarga
    if (DB.movimientos.length > 1000) {
        DB.movimientos = DB.movimientos.slice(-800); // Mantener últimos 800
    }
    
    return movimiento;
}

// Función para ver historial de producto
function viewProductHistory(productId) {
    const movimientos = (DB.movimientos || [])
        .filter(m => m.productId === productId)
        .sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp))
        .slice(0, 50); // Últimos 50 movimientos
    
    const producto = DB.productos.find(p => p.productId === productId);
    if (!producto) return;
    
    let historial = `📊 HISTORIAL DE MOVIMIENTOS\n`;
    historial += `Producto: ${producto.productName} (${producto.productId})\n`;
    historial += `Stock Actual: ${producto.stock} ${producto.unit}\n`;
    historial += `Stock Mínimo: ${producto.minStock} ${producto.unit}\n`;
    historial += `────────────────────────────\n\n`;
    
    if (movimientos.length === 0) {
        historial += 'No hay movimientos registrados para este producto.';
    } else {
        movimientos.forEach((mov, index) => {
            const fecha = formatDateTime(new Date(mov.timestamp));
            const signo = mov.type === 'entrada' ? '+' : '-';
            const tipo = mov.type === 'entrada' ? '📥 ENTRADA' : '📤 SALIDA';
            
            historial += `${index + 1}. [${fecha}]\n`;
            historial += `   ${tipo}: ${signo}${mov.quantity} ${producto.unit}\n`;
            historial += `   Referencia: ${mov.reference}\n`;
            if (mov.stockAfter !== null) {
                historial += `   Stock después: ${mov.stockAfter} ${producto.unit}\n`;
            }
            if (mov.notes) historial += `   📝 ${mov.notes}\n`;
            historial += '\n';
        });
    }
    
    // Crear modal mejorado en lugar de alert
    showHistoryModal(historial, producto);
}

function showHistoryModal(historial, producto) {
    // Crear modal personalizado
    const modal = document.createElement('div');
    modal.className = 'modal';
    modal.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(0,0,0,0.5);
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 10000;
    `;
    
    const modalContent = document.createElement('div');
    modalContent.className = 'modal-content';
    modalContent.style.cssText = `
        background: white;
        padding: 20px;
        border-radius: 12px;
        max-width: 600px;
        max-height: 80vh;
        overflow-y: auto;
        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
    `;
    
    modalContent.innerHTML = `
        <div style="display: flex; justify-content: between; align-items: center; margin-bottom: 15px;">
            <h3 style="margin: 0; color: var(--primary);">📊 Historial de Movimientos</h3>
            <button onclick="this.closest('.modal').remove()" style="background: none; border: none; font-size: 20px; cursor: pointer;">×</button>
        </div>
        <div style="margin-bottom: 15px; padding: 10px; background: #f8fafc; border-radius: 8px;">
            <strong>${producto.productName}</strong> (${producto.productId})<br>
            Stock Actual: <strong>${producto.stock} ${producto.unit}</strong> | 
            Mínimo: ${producto.minStock} ${producto.unit}
        </div>
        <pre style="white-space: pre-wrap; font-family: 'Courier New', monospace; font-size: 12px; background: #f8fafc; padding: 15px; border-radius: 8px; max-height: 400px; overflow-y: auto;">${historial}</pre>
        <div style="margin-top: 15px; text-align: right;">
            <button onclick="this.closest('.modal').remove()" class="btn">Cerrar</button>
        </div>
    `;
    
    modal.appendChild(modalContent);
    document.body.appendChild(modal);
    
    // Cerrar modal al hacer click fuera
    modal.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal.remove();
        }
    });
}

/* ========================= MÓDULO REQUISICIONES MEJORADO ========================= */
function fillSolicitantesSelect() {
    const select = qs('#reqSolicitanteSelect');
    if (!select) return;
    
    select.innerHTML = '<option value="">Seleccionar solicitante...</option>';
    const solicitantesActivos = (DB.solicitantes || []).filter(s => s.activo);
    
    solicitantesActivos.forEach(solicitante => {
        const option = document.createElement('option');
        option.value = solicitante.id;
        option.textContent = `${solicitante.nombre} - ${solicitante.rol}`;
        option.setAttribute('data-rol', solicitante.rol || '');
        option.setAttribute('data-area', solicitante.area || 'Servicios Generales');
        select.appendChild(option);
    });
    
    // Actualizar campos cuando cambie el solicitante
    select.addEventListener('change', function() {
        const selectedOption = this.options[this.selectedIndex];
        const rolInput = qs('#reqSolicitanteRol');
        const areaInput = qs('#reqSolicitanteArea');
        
        if (selectedOption.value && rolInput && areaInput) {
            rolInput.value = selectedOption.getAttribute('data-rol') || '';
            areaInput.value = selectedOption.getAttribute('data-area') || '';
        } else if (rolInput && areaInput) {
            rolInput.value = '';
            areaInput.value = '';
        }
    });
}

// CORREGIDO: Función mejorada para llenar productos en requisiciones
function fillProductsForRequisition() {
    const list = (DB.productos || []).filter(p => p.stock > 0);
    const selects = qsa(".req-producto");
    
    selects.forEach(sel => {
        // Guardar el valor actual antes de actualizar
        const currentValue = sel.value;
        
        sel.innerHTML = "<option value=''>Seleccionar producto…</option>";
        list.forEach(p => {
            const op = document.createElement("option");
            op.value = p.productId;
            op.textContent = `${p.productId} — ${p.productName} (Stock: ${p.stock} ${p.unit})`;
            op.setAttribute('data-descripcion', p.description || '');
            op.setAttribute('data-stock', p.stock);
            op.setAttribute('data-unit', p.unit);
            sel.appendChild(op);
        });
        
        // Restaurar el valor si existe
        if (currentValue) {
            sel.value = currentValue;
            // Disparar el evento change para actualizar la descripción
            const event = new Event('change');
            sel.dispatchEvent(event);
        }
        
        // Actualizar descripción y stock cuando cambie el producto
        sel.addEventListener('change', function() {
            const selectedOption = this.options[this.selectedIndex];
            const parent = this.closest('.req-item');
            if (!parent) return;
            
            const descripcionSpan = parent.querySelector('.req-descripcion');
            const stockSpan = parent.querySelector('.req-stock-actual');
            
            if (selectedOption.value && descripcionSpan && stockSpan) {
                descripcionSpan.textContent = selectedOption.getAttribute('data-descripcion') || '';
                stockSpan.textContent = `Stock: ${selectedOption.getAttribute('data-stock')} ${selectedOption.getAttribute('data-unit')}`;
            } else if (descripcionSpan && stockSpan) {
                descripcionSpan.textContent = '';
                stockSpan.textContent = '';
            }
        });
    });
}

function addReqItem() {
    const c = qs("#reqItems");
    if (!c) return;
    
    const div = document.createElement("div");
    div.className = "req-item";
    div.innerHTML = `
        <div style="display: flex; flex-direction: column; gap: 8px; flex: 1;">
            <select class="req-producto input"></select>
            <div class="req-descripcion" style="font-size: 12px; color: #666; min-height: 20px;"></div>
            <div class="req-stock-actual" style="font-size: 12px; color: #666; min-height: 20px;"></div>
        </div>
        <input class="req-cantidad input" type="number" min="1" value="1" placeholder="Cantidad" style="width: 100px;"/>
        <button class="btn btn-small btnRemoveItem" type="button">Eliminar</button>
    `;
    c.appendChild(div);
    fillProductsForRequisition();
    attachReqRemoveButtons();
}

function attachReqRemoveButtons() {
    qsa(".btnRemoveItem").forEach(b => {
        b.onclick = function() {
            const item = this.closest(".req-item");
            if (item) item.remove();
        };
    });
}

function generarIdRequisicion() {
    const hoy = new Date();
    const aa = String(hoy.getFullYear()).slice(-2);
    const mm = String(hoy.getMonth() + 1).padStart(2, '0');
    const dd = String(hoy.getDate()).padStart(2, '0');
    const fecha = `${dd}${mm}${aa}`;
    
    const consecutivo = ((DB.requisiciones || []).length) + 1;
    return `REQ-${fecha}-${String(consecutivo).padStart(3, '0')}`;
}

function createRequisicion() {
    try {
        const solicitanteId = qs("#reqSolicitanteSelect")?.value || '';
        const turno = qs("#reqSolicitanteTurno")?.value || '';
        
        if (!solicitanteId || !turno) {
            showToast('Seleccione solicitante y turno', 'error');
            return;
        }
        
        const solicitante = (DB.solicitantes || []).find(s => s.id === solicitanteId);
        if (!solicitante) {
            showToast('Solicitante no encontrado', 'error');
            return;
        }

        const items = [];
        let isValid = true;
        
        qsa(".req-item").forEach(div => {
            const prodSelect = div.querySelector(".req-producto");
            const cantidadInput = div.querySelector(".req-cantidad");
            
            if (!prodSelect || !cantidadInput) return;
            
            const prod = prodSelect.value;
            const qty = Number(cantidadInput.value);
            
            if (prod && qty > 0) {
                const producto = (DB.productos || []).find(x => x.productId === prod);
                if (producto) {
                    if (qty > producto.stock) {
                        showToast(`Stock insuficiente para ${producto.productName}`, 'error');
                        isValid = false;
                        return;
                    }
                    items.push({
                        productId: prod,
                        productName: producto.productName,
                        description: producto.description,
                        cantidad: qty,
                        unit: producto.unit,
                        stockActual: producto.stock
                    });
                }
            }
        });

        if (!isValid) return;
        
        if (!items.length) {
            showToast('Agregue al menos un producto', 'error');
            return;
        }

        const req = {
            id: generarIdRequisicion(),
            fecha: new Date().toISOString(),
            solicitante: solicitante.nombre,
            solicitanteId: solicitante.id,
            rol: solicitante.rol,
            turno: turno,
            area: solicitante.area,
            status: "Pendiente",
            items: items,
            historial: [
                { 
                    fecha: new Date().toISOString(), 
                    status: "Pendiente", 
                    actor: solicitante.nombre, 
                    comentario: "Requisición creada" 
                }
            ]
        };

        if (!DB.requisiciones) DB.requisiciones = [];
        DB.requisiciones.push(req);
        saveDB();

        showToast("Requisición creada correctamente");
        
        // Limpiar formulario
        const reqItems = qs("#reqItems");
        if (reqItems) reqItems.innerHTML = "";
        addReqItem();
        
        const inputs = ['#reqSolicitanteSelect', '#reqSolicitanteRol', '#reqSolicitanteArea', '#reqSolicitanteTurno'];
        inputs.forEach(selector => {
            const input = qs(selector);
            if (input) input.value = "";
        });

        renderRequisiciones();
    } catch (error) {
        ErrorHandler.handle(error, 'Crear Requisición');
    }
}

function renderRequisiciones() {
    const ul = qs("#listaRequisiciones");
    if (!ul) return;
    ul.innerHTML = "";

    let list = (DB.requisiciones || []).slice().reverse();
    const filter = qs("#filterStatus")?.value || '';
    
    if (filter) {
        list = list.filter(r => r.status === filter);
    }

    if (!list.length) {
        ul.innerHTML = "<li class='no-items'>No hay requisiciones</li>";
        return;
    }

    list.forEach(req => {
        const li = document.createElement("li");
        const statusClass = getStatusClass(req.status);
        const totalItems = (req.items || []).reduce((sum, item) => sum + (item.cantidad || 0), 0);
        
        li.innerHTML = `
            <div class="requisicion-info">
                <div class="requisicion-header">
                    <strong>${req.id}</strong>
                    <span class="status-badge ${statusClass}">${req.status}</span>
                </div>
                <div class="meta">${formatDate(new Date(req.fecha))}</div>
                <div class="meta">Solicitante: ${req.solicitante} • Rol: ${req.rol}</div>
                <div class="meta">Área: ${req.area} • Turno: ${req.turno}</div>
                <div class="meta">Productos: ${totalItems} items</div>
                <div class="requisicion-items">
                    ${(req.items || []).map(item => 
                        `<span class="item-tag">${item.cantidad} ${item.unit} ${item.productName}</span>`
                    ).join('')}
                </div>
            </div>
            <div class="requisicion-actions">
                ${req.status === 'Pendiente' ? `
                    <button class="btn small" onclick="changeReqStatus('${req.id}', 'Validada')">Validar</button>
                    <button class="btn small error" onclick="changeReqStatus('${req.id}', 'Rechazada')">Rechazar</button>
                ` : ''}
                ${req.status === 'Validada' ? `
                    <button class="btn small" onclick="changeReqStatus('${req.id}', 'Autorizada')">Autorizar</button>
                ` : ''}
                ${req.status === 'Autorizada' ? `
                    <button class="btn small success" onclick="entregarRequisicion('${req.id}')">Entregar</button>
                ` : ''}
                <button class="btn small ghost" onclick="viewReqDetails('${req.id}')">Detalles</button>
            </div>
        `;
        ul.appendChild(li);
    });
}

function changeReqStatus(reqId, newStatus) {
    try {
        const req = (DB.requisiciones || []).find(r => r.id === reqId);
        if (!req) return;
        
        req.status = newStatus;
        if (!req.historial) req.historial = [];
        req.historial.push({
            fecha: new Date().toISOString(),
            status: newStatus,
            actor: 'Sistema',
            comentario: `Cambio de estado a ${newStatus}`
        });
        
        saveDB();
        renderRequisiciones();
        showToast(`Requisición ${newStatus.toLowerCase()}`);
    } catch (error) {
        ErrorHandler.handle(error, 'Cambiar Estado Requisición');
    }
}

function entregarRequisicion(reqId) {
    try {
        const req = (DB.requisiciones || []).find(r => r.id === reqId);
        if (!req) return;
        
        // Verificar stock antes de entregar
        let stockSuficiente = true;
        (req.items || []).forEach(item => {
            const producto = (DB.productos || []).find(p => p.productId === item.productId);
            if (!producto || producto.stock < item.cantidad) {
                stockSuficiente = false;
                showToast(`Stock insuficiente para ${item.productName}`, 'error');
            }
        });
        
        if (!stockSuficiente) return;
        
        // Actualizar stock y crear salida con tracking
        (req.items || []).forEach(item => {
            const producto = (DB.productos || []).find(p => p.productId === item.productId);
            if (producto) {
                const stockAnterior = producto.stock;
                producto.stock -= item.cantidad;
                
                // AGREGAR TRACKING
                trackProductMovement(item.productId, 'salida', item.cantidad, reqId,
                    `Salida por requisición ${reqId}. Stock anterior: ${stockAnterior}`);
            }
        });
        
        // Crear registro de salida
        const salida = {
            id: `SAL-${Date.now()}`,
            fecha: new Date().toISOString(),
            requisicionId: reqId,
            solicitante: req.solicitante,
            area: req.area,
            items: req.items,
            usuarioEntrega: USUARIO_ACTUAL.nombre
        };
        
        if (!DB.salidas) DB.salidas = [];
        DB.salidas.push(salida);
        req.status = "Entregada";
        if (!req.historial) req.historial = [];
        req.historial.push({
            fecha: new Date().toISOString(),
            status: "Entregada",
            actor: "Sistema",
            comentario: "Requisición entregada completamente"
        });
        
        saveDB();
        renderRequisiciones();
        renderSalidas();
        updateStockNotifications();
        showToast("Requisición entregada y stock actualizado");
    } catch (error) {
        ErrorHandler.handle(error, 'Entregar Requisición');
    }
}

function viewReqDetails(reqId) {
    const req = (DB.requisiciones || []).find(r => r.id === reqId);
    if (!req) return;
    
    let detalles = `Detalles de ${req.id}\n\n`;
    detalles += `Solicitante: ${req.solicitante}\n`;
    detalles += `Rol: ${req.rol}\n`;
    detalles += `Área: ${req.area}\n`;
    detalles += `Turno: ${req.turno}\n`;
    detalles += `Estado: ${req.status}\n\n`;
    detalles += `Items:\n${(req.items || []).map(item => 
        `  • ${item.cantidad} ${item.unit} ${item.productName}`
    ).join('\n')}\n\n`;
    detalles += `Historial:\n${(req.historial || []).map(h => 
        `  [${formatDateTime(new Date(h.fecha))}] ${h.status} - ${h.actor}`
    ).join('\n')}`;
    
    alert(detalles);
}

function getStatusClass(status) {
    const classes = {
        'Pendiente': 'status-pending',
        'Validada': 'status-validated', 
        'Autorizada': 'status-authorized',
        'En Entrega': 'status-delivering',
        'Entregada': 'status-delivered',
        'Cerrada': 'status-closed',
        'Rechazada': 'status-rejected'
    };
    return classes[status] || 'status-pending';
}

/* ========================= MÓDULO ENTRADAS MEJORADO ========================= */
function fillProveedoresSelect() {
    const select = qs('#entradaProveedor');
    if (!select) return;
    
    select.innerHTML = '<option value="">Seleccionar proveedor...</option>';
    const proveedoresActivos = (DB.proveedores || []).filter(p => p.activo);
    
    proveedoresActivos.forEach(proveedor => {
        const option = document.createElement('option');
        option.value = proveedor.id;
        option.textContent = proveedor.nombre;
        select.appendChild(option);
    });
}

// CORREGIDO: Función para agregar items de entrada CON LISTADO DE PRODUCTOS
function addEntradaItem() {
    const container = qs('#entradaItems');
    if (!container) return;
    
    const div = document.createElement('div');
    div.className = 'entrada-item';
    
    // CORREGIDO: Generar options dinámicamente para productos
    let optionsHTML = '<option value="">Seleccionar producto...</option>';
    if (DB.productos && DB.productos.length > 0) {
        DB.productos.forEach(producto => {
            optionsHTML += `<option value="${producto.productId}">${producto.productId} - ${producto.productName}</option>`;
        });
    }
    
    div.innerHTML = `
        <select class="entrada-producto input">
            ${optionsHTML}
        </select>
        <input type="number" class="entrada-cantidad input" placeholder="Cantidad" min="1" value="1">
        <input type="number" class="entrada-precio input" placeholder="Precio" min="0" step="0.01">
        <button type="button" class="btn small btnRemoveEntradaItem">Eliminar</button>
    `;
    container.appendChild(div);
    
    // Agregar evento para eliminar
    const removeBtn = div.querySelector('.btnRemoveEntradaItem');
    if (removeBtn) {
        removeBtn.addEventListener('click', function() {
            div.remove();
        });
    }
}

function addEntrada() {
    try {
        const ordenCompra = qs('#entradaOrdenCompra')?.value.trim() || '';
        const proveedorId = qs('#entradaProveedor')?.value || '';
        const factura = qs('#entradaFactura')?.value.trim() || '';
        
        if (!ordenCompra || !proveedorId || !factura) {
            showToast('Complete orden de compra, proveedor y factura', 'error');
            return;
        }
        
        const items = [];
        let total = 0;
        
        qsa('.entrada-item').forEach(div => {
            const productoSelect = div.querySelector('.entrada-producto');
            const cantidadInput = div.querySelector('.entrada-cantidad');
            const precioInput = div.querySelector('.entrada-precio');
            
            if (!productoSelect || !cantidadInput || !precioInput) return;
            
            const productoId = productoSelect.value;
            const cantidad = Number(cantidadInput.value);
            const precio = Number(precioInput.value);
            
            if (productoId && cantidad > 0) {
                const producto = (DB.productos || []).find(p => p.productId === productoId);
                if (producto) {
                    items.push({
                        productId: productoId,
                        productName: producto.productName,
                        cantidad: cantidad,
                        precio: precio,
                        total: cantidad * precio
                    });
                    total += cantidad * precio;
                    
                    // Actualizar stock del producto y trackear movimiento
                    const stockAnterior = producto.stock;
                    producto.stock += cantidad;
                    
                    // AGREGAR TRACKING
                    trackProductMovement(productoId, 'entrada', cantidad, `ENT-${ordenCompra}`, 
                        `Entrada por OC ${ordenCompra}, Factura ${factura}. Stock anterior: ${stockAnterior}`);
                }
            }
        });
        
        if (items.length === 0) {
            showToast('Agregue al menos un producto', 'error');
            return;
        }
        
        // Crear entrada
        const entrada = {
            id: `ENT-${ordenCompra}-${Date.now()}`,
            fecha: new Date().toISOString(),
            ordenCompra: ordenCompra,
            proveedorId: proveedorId,
            factura: factura,
            items: items,
            total: total,
            usuarioRegistro: USUARIO_ACTUAL.nombre
        };
        
        if (!DB.entradas) DB.entradas = [];
        DB.entradas.push(entrada);
        saveDB();
        
        showToast('Entrada registrada correctamente');
        
        // Limpiar formulario
        const inputs = ['#entradaOrdenCompra', '#entradaFactura'];
        inputs.forEach(selector => {
            const input = qs(selector);
            if (input) input.value = '';
        });
        
        const entradaItems = qs('#entradaItems');
        if (entradaItems) entradaItems.innerHTML = '';
        addEntradaItem();
        
        renderEntradas();
        updateStockNotifications();
    } catch (error) {
        ErrorHandler.handle(error, 'Agregar Entrada');
    }
}

function renderEntradas() {
    const ul = qs('#listaEntradas');
    if (!ul) return;
    
    ul.innerHTML = '';
    
    const entradas = (DB.entradas || []).slice().reverse();
    
    if (entradas.length === 0) {
        ul.innerHTML = '<li class="no-items">No hay entradas registradas</li>';
        return;
    }
    
    entradas.forEach(entrada => {
        const li = document.createElement('li');
        const proveedor = (DB.proveedores || []).find(p => p.id === entrada.proveedorId);
        
        li.innerHTML = `
            <div>
                <strong>${entrada.id}</strong>
                <div class="meta">${formatDate(new Date(entrada.fecha))}</div>
                <div>Orden: ${entrada.ordenCompra} • Factura: ${entrada.factura}</div>
                <div class="meta">Proveedor: ${proveedor ? proveedor.nombre : 'N/A'}</div>
                <div class="meta">Productos: ${(entrada.items || []).length} • Total: $${(entrada.total || 0).toFixed(2)}</div>
                <div class="meta">Registrado por: ${entrada.usuarioRegistro || USUARIO_ACTUAL.nombre}</div>
            </div>
        `;
        ul.appendChild(li);
    });
}

/* ========================= MÓDULO SALIDAS ========================= */
function renderSalidas() {
    const ul = qs('#listaSalidas');
    if (!ul) return;
    
    ul.innerHTML = '';
    
    const salidas = (DB.salidas || []).slice().reverse();
    
    if (salidas.length === 0) {
        ul.innerHTML = '<li class="no-items">No hay salidas registradas</li>';
        return;
    }
    
    salidas.forEach(salida => {
        const li = document.createElement('li');
        const totalItems = (salida.items || []).reduce((sum, item) => sum + (item.cantidad || 0), 0);
        
        li.innerHTML = `
            <div>
                <strong>${salida.id}</strong>
                <div class="meta">${formatDate(new Date(salida.fecha))}</div>
                <div>Requisición: ${salida.requisicionId}</div>
                <div class="meta">Solicitante: ${salida.solicitante} • Área: ${salida.area}</div>
                <div class="meta">Productos: ${totalItems} items</div>
                <div class="meta">Entregado por: ${salida.usuarioEntrega || USUARIO_ACTUAL.nombre}</div>
                <div class="requisicion-items">
                    ${(salida.items || []).map(item => 
                        `<span class="item-tag">${item.cantidad} ${item.unit} ${item.productName}</span>`
                    ).join('')}
                </div>
            </div>
        `;
        ul.appendChild(li);
    });
}

/* ========================= GESTIÓN DE SOLICITANTES ========================= */
function renderSolicitantes() {
    const ul = qs('#listaSolicitantes');
    if (!ul) return;
    
    ul.innerHTML = '';
    
    const solicitantes = DB.solicitantes || [];
    
    if (solicitantes.length === 0) {
        ul.innerHTML = '<li class="no-items">No hay solicitantes registrados</li>';
        return;
    }
    
    solicitantes.forEach(solicitante => {
        const li = document.createElement('li');
        li.innerHTML = `
            <div>
                <strong>${solicitante.nombre}</strong>
                <div class="meta">${solicitante.rol} • ${solicitante.turno} • ${solicitante.area}</div>
            </div>
            <div>
                <button class="btn small ${solicitante.activo ? 'ghost' : 'success'}" 
                        onclick="toggleSolicitante('${solicitante.id}')">
                    ${solicitante.activo ? 'Desactivar' : 'Activar'}
                </button>
            </div>
        `;
        ul.appendChild(li);
    });
}

function addSolicitante() {
    try {
        const nombre = qs('#newSolicitanteNombre')?.value.trim() || '';
        const rol = qs('#newSolicitanteRol')?.value.trim() || '';
        const turno = qs('#newSolicitanteTurno')?.value || '';
        const area = qs('#newSolicitanteArea')?.value.trim() || '';
        
        if (!nombre || !rol || !turno || !area) {
            showToast('Complete todos los campos', 'error');
            return;
        }
        
        // Verificar si ya existe
        if ((DB.solicitantes || []).find(s => s.nombre.toLowerCase() === nombre.toLowerCase())) {
            showToast('El solicitante ya existe', 'error');
            return;
        }
        
        const nuevoSolicitante = {
            id: `US-${String((DB.solicitantes || []).length + 1).padStart(2, '0')}`,
            nombre: nombre,
            rol: rol,
            turno: turno,
            area: area,
            activo: true
        };
        
        if (!DB.solicitantes) DB.solicitantes = [];
        DB.solicitantes.push(nuevoSolicitante);
        saveDB();
        
        showToast('Solicitante agregado');
        
        // Limpiar y actualizar
        const inputs = ['#newSolicitanteNombre', '#newSolicitanteRol', '#newSolicitanteArea'];
        inputs.forEach(selector => {
            const input = qs(selector);
            if (input) input.value = '';
        });
        const turnoSelect = qs('#newSolicitanteTurno');
        if (turnoSelect) turnoSelect.value = '';
        
        fillSolicitantesSelect();
        renderSolicitantes();
    } catch (error) {
        ErrorHandler.handle(error, 'Agregar Solicitante');
    }
}

function toggleSolicitante(id) {
    try {
        const solicitante = (DB.solicitantes || []).find(s => s.id === id);
        if (solicitante) {
            solicitante.activo = !solicitante.activo;
            saveDB();
            fillSolicitantesSelect();
            renderSolicitantes();
            showToast(`Solicitante ${solicitante.activo ? 'activado' : 'desactivado'}`);
        }
    } catch (error) {
        ErrorHandler.handle(error, 'Toggle Solicitante');
    }
}

/* ========================= MÓDULO REPORTES ========================= */
function renderReportes() {
    const container = qs('#reportesContent');
    if (!container) return;
    
    const stats = {
        totalProductos: DB.productos?.length || 0,
        totalRequisiciones: DB.requisiciones?.length || 0,
        totalEntradas: DB.entradas?.length || 0,
        totalSalidas: DB.salidas?.length || 0,
        productosBajoStock: (DB.productos || []).filter(p => p.stock <= p.minStock).length,
        requisicionesPendientes: (DB.requisiciones || []).filter(r => r.status === 'Pendiente').length,
        totalMovimientos: DB.movimientos?.length || 0
    };
    
    container.innerHTML = `
        <div class="card">
            <h3>Estadísticas Generales</h3>
            <div class="form-grid">
                <div class="stat-card">
                    <div class="stat-number">${stats.totalProductos}</div>
                    <div class="stat-label">Total Productos</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">${stats.totalRequisiciones}</div>
                    <div class="stat-label">Total Requisiciones</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">${stats.totalEntradas}</div>
                    <div class="stat-label">Total Entradas</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">${stats.totalSalidas}</div>
                    <div class="stat-label">Total Salidas</div>
                </div>
                <div class="stat-card warning">
                    <div class="stat-number">${stats.productosBajoStock}</div>
                    <div class="stat-label">Productos con Stock Bajo</div>
                </div>
                <div class="stat-card pending">
                    <div class="stat-number">${stats.requisicionesPendientes}</div>
                    <div class="stat-label">Requisiciones Pendientes</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">${stats.totalMovimientos}</div>
                    <div class="stat-label">Total Movimientos</div>
                </div>
            </div>
        </div>
        
        <div class="card">
            <h3>Productos con Stock Bajo</h3>
            <ul id="reporteStockBajo" class="list"></ul>
        </div>
        
        <div class="card">
            <h3>Últimas Requisiciones</h3>
            <ul id="reporteUltimasRequisiciones" class="list"></ul>
        </div>
        
        <div class="card">
            <h3>Acciones Rápidas</h3>
            <div style="display: flex; gap: 10px; flex-wrap: wrap;">
                <button class="btn" onclick="validateDataIntegrity()">🔍 Validar Integridad</button>
                <button class="btn ghost" onclick="exportarCSV()">📥 Exportar CSV</button>
                <button class="btn" onclick="backupData()">💾 Backup Completo</button>
            </div>
        </div>
    `;
    
    // Renderizar productos con stock bajo
    const stockBajoList = qs('#reporteStockBajo');
    if (stockBajoList) {
        const productosBajo = (DB.productos || []).filter(p => p.stock <= p.minStock);
        if (productosBajo.length === 0) {
            stockBajoList.innerHTML = '<li class="no-items">No hay productos con stock bajo</li>';
        } else {
            stockBajoList.innerHTML = productosBajo.map(producto => `
                <li>
                    <div>
                        <strong>${producto.productId}</strong>
                        <div>${producto.productName}</div>
                        <div class="meta">Stock: ${producto.stock} ${producto.unit} • Mínimo: ${producto.minStock} ${producto.unit}</div>
                    </div>
                    <div>
                        <button class="btn small" onclick="viewProductHistory('${producto.productId}')">Historial</button>
                    </div>
                </li>
            `).join('');
        }
    }
    
    // Renderizar últimas requisiciones
    const requisicionesList = qs('#reporteUltimasRequisiciones');
    if (requisicionesList) {
        const ultimasRequisiciones = (DB.requisiciones || []).slice(-5).reverse();
        if (ultimasRequisiciones.length === 0) {
            requisicionesList.innerHTML = '<li class="no-items">No hay requisiciones recientes</li>';
        } else {
            requisicionesList.innerHTML = ultimasRequisiciones.map(req => `
                <li>
                    <div>
                        <strong>${req.id}</strong>
                        <div class="meta">${formatDate(new Date(req.fecha))} • ${req.solicitante}</div>
                        <div class="meta">Estado: <span class="status-badge ${getStatusClass(req.status)}">${req.status}</span></div>
                    </div>
                </li>
            `).join('');
        }
    }
}

/* ========================= ATAJOS DE TECLADO ========================= */
function showKeyboardShortcuts() {
    const shortcuts = `
🎯 ATAJOS DE TECLADO - SISTEMA DE ALMACÉN

📦 GESTIÓN DE PRODUCTOS
Ctrl + N      → Nuevo producto
Ctrl + F      → Buscar productos
ESC           → Cerrar formulario

📋 NAVEGACIÓN RÁPIDA  
Alt + 1       → Vista Productos
Alt + 2       → Vista Entradas  
Alt + 3       → Vista Requisiciones
Alt + 4       → Vista Salidas
Alt + 5       → Vista Reportes

💾 OPERACIONES DEL SISTEMA
Ctrl + S      → Backup rápido
Ctrl + Shift + S → Limpiar sistema
F1            → Mostrar esta ayuda

🔍 BÚSQUEDAS ESPECIALES (en campo de búsqueda)
"stock:bajo"     → Productos con stock mínimo
"stock:critico"  → Productos con stock crítico
"stock:cero"     → Productos sin stock
"marca:nombre"   → Productos por marca

⚠️  Los atajos funcionan en cualquier parte del sistema
    `;
    
    // Modal mejorado para ayuda
    const modal = document.createElement('div');
    modal.className = 'modal';
    modal.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(0,0,0,0.5);
        display: flex;
        align-items: center;
        justify-content: center;
        z-index: 10000;
    `;
    
    const modalContent = document.createElement('div');
    modalContent.className = 'modal-content';
    modalContent.style.cssText = `
        background: white;
        padding: 25px;
        border-radius: 12px;
        max-width: 500px;
        max-height: 80vh;
        overflow-y: auto;
        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
    `;
    
    modalContent.innerHTML = `
        <div style="display: flex; justify-content: between; align-items: center; margin-bottom: 20px;">
            <h3 style="margin: 0; color: var(--primary);">⌨️ Ayuda de Teclado</h3>
            <button onclick="this.closest('.modal').remove()" style="background: none; border: none; font-size: 20px; cursor: pointer;">×</button>
        </div>
        <pre style="white-space: pre-wrap; font-family: system-ui; font-size: 13px; line-height: 1.4; background: #f8fafc; padding: 20px; border-radius: 8px;">${shortcuts}</pre>
        <div style="margin-top: 20px; text-align: center;">
            <button onclick="this.closest('.modal').remove()" class="btn">Cerrar</button>
        </div>
    `;
    
    modal.appendChild(modalContent);
    document.body.appendChild(modal);
    
    modal.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal.remove();
        }
    });
}

// Agregar botón de ayuda en el topbar
function addHelpButton() {
    const topRight = qs('.top-right');
    if (topRight && !qs('#helpButton')) {
        const helpButton = document.createElement('button');
        helpButton.id = 'helpButton';
        helpButton.className = 'btn small ghost';
        helpButton.innerHTML = '⌨️ Ayuda';
        helpButton.title = 'Mostrar atajos de teclado (F1)';
        helpButton.onclick = showKeyboardShortcuts;
        topRight.appendChild(helpButton);
    }
}

/* ========================= NAVEGACIÓN E INICIALIZACIÓN ========================= */
function switchView(viewName) {
    // Ocultar todas las vistas
    qsa('.content').forEach(view => {
        view.classList.add('hidden');
    });
    
    // Remover activo de todos los botones
    qsa('.menu-item').forEach(btn => {
        btn.classList.remove('active');
    });
    
    // Mostrar vista seleccionada
    const viewElement = qs(`#view-${viewName}`);
    if (viewElement) {
        viewElement.classList.remove('hidden');
    }
    
    const menuButton = qs(`[data-view="${viewName}"]`);
    if (menuButton) {
        menuButton.classList.add('active');
    }
    
    const titleElement = qs('#pageTitle');
    if (titleElement) {
        titleElement.textContent = getViewTitle(viewName);
    }
    
    // Renderizar la vista correspondiente
    switch(viewName) {
        case 'productos':
            renderProductos();
            break;
        case 'requisiciones':
            renderRequisiciones();
            fillSolicitantesSelect();
            fillProductsForRequisition();
            renderSolicitantes();
            break;
        case 'entradas':
            renderEntradas();
            fillProveedoresSelect();
            break;
        case 'salidas':
            renderSalidas();
            break;
        case 'reportes':
            renderReportes();
            break;
    }
}

function getViewTitle(viewName) {
    const titles = {
        'productos': 'Gestión de Productos',
        'entradas': 'Registro de Entradas (Facturas)',
        'salidas': 'Registro de Salidas (Entregas)',
        'requisiciones': 'Gestión de Requisiciones',
        'reportes': 'Reportes y Estadísticas'
    };
    return titles[viewName] || viewName;
}

// Inicialización
document.addEventListener('DOMContentLoaded', function() {
    loadDB();
    
    // Ejecutar validación de integridad
    setTimeout(() => {
        validateDataIntegrity();
    }, 1000);
    
    // Agregar estilos para notificaciones
    addNotificationStyles();
    
    // Agregar botón de ayuda
    addHelpButton();
    
    // Configurar navegación
    qsa('.menu-item').forEach(btn => {
        btn.addEventListener('click', function() {
            const viewName = this.getAttribute('data-view');
            if (viewName) {
                switchView(viewName);
            }
        });
    });
    
    // Configurar eventos de productos
    const showAddProductBtn = qs('#btnShowAddProduct');
    if (showAddProductBtn) {
        showAddProductBtn.addEventListener('click', showAddProductForm);
    }
    
    const addProductBtn = qs('#btnAddProduct');
    if (addProductBtn) {
        addProductBtn.addEventListener('click', addProduct);
    }
    
    const cancelAddBtn = qs('#btnCancelAdd');
    if (cancelAddBtn) {
        cancelAddBtn.addEventListener('click', hideAddProductForm);
    }
    
    const searchProducto = qs('#searchProducto');
    if (searchProducto) {
        searchProducto.placeholder = 'Buscar por ID, nombre, marca... Ej: "stock:bajo"';
        
        searchProducto.addEventListener('input', function() {
            const value = this.value.toLowerCase().trim();
            
            // Soporte para comandos de búsqueda avanzada
            if (value === 'stock:bajo' || value === 'stock bajo') {
                const productosBajoStock = DB.productos.filter(p => p.stock <= p.minStock);
                renderProductosFiltrados(productosBajoStock);
            } else if (value === 'stock:critico' || value === 'stock crítico') {
                const productosCritico = DB.productos.filter(p => p.stock < p.minStock * 0.5);
                renderProductosFiltrados(productosCritico);
            } else if (value === 'stock:cero' || value === 'sin stock') {
                const productosSinStock = DB.productos.filter(p => p.stock === 0);
                renderProductosFiltrados(productosSinStock);
            } else if (value.startsWith('marca:')) {
                const marca = value.replace('marca:', '').trim();
                const productosMarca = DB.productos.filter(p => 
                    p.marca && p.marca.toLowerCase().includes(marca)
                );
                renderProductosFiltrados(productosMarca);
            } else {
                renderProductos();
            }
        });
        
        searchProducto.title = 'Comandos: stock:bajo, stock:critico, marca:nombre';
    }
    
    const excelInput = qs('#excelInput');
    if (excelInput) {
        excelInput.addEventListener('change', importarExcel);
    }
    
    // Configurar exportar CSV
    const exportCSVBtn = qs('#btnExportCSV');
    if (exportCSVBtn) {
        exportCSVBtn.addEventListener('click', exportarCSV);
    }
    
    // Configurar eventos de backup/restore
    const backupBtn = qs('#btnBackup');
    if (backupBtn) {
        backupBtn.addEventListener('click', backupData);
    }
    
    const restoreBtn = qs('#btnRestore');
    if (restoreBtn) {
        restoreBtn.addEventListener('click', () => {
            const input = qs('#inputRestoreJSON');
            if (input) input.click();
        });
    }
    
    const restoreInput = qs('#inputRestoreJSON');
    if (restoreInput) {
        restoreInput.addEventListener('change', restoreData);
    }
    
    // Configurar botón limpiar sistema
    const limpiarBtn = qs('#btnLimpiarSistema');
    if (limpiarBtn) {
        limpiarBtn.addEventListener('click', limpiarSistema);
    }
    
    // Configurar eventos de requisiciones
    const addReqItemBtn = qs('#btnAddReqItem');
    if (addReqItemBtn) {
        addReqItemBtn.addEventListener('click', addReqItem);
    }
    
    const createReqBtn = qs('#btnCreateReq');
    if (createReqBtn) {
        createReqBtn.addEventListener('click', createRequisicion);
    }
    
    const filterStatus = qs('#filterStatus');
    if (filterStatus) {
        filterStatus.addEventListener('change', renderRequisiciones);
    }
    
    // Configurar eventos de entradas
    const addEntradaItemBtn = qs('#btnAddEntradaItem');
    if (addEntradaItemBtn) {
        addEntradaItemBtn.addEventListener('click', addEntradaItem);
    }
    
    const addEntradaBtn = qs('#btnAddEntrada');
    if (addEntradaBtn) {
        addEntradaBtn.addEventListener('click', addEntrada);
    }
    
    // Configurar eventos de solicitantes
    const addSolicitanteBtn = qs('#btnAddSolicitante');
    if (addSolicitanteBtn) {
        addSolicitanteBtn.addEventListener('click', addSolicitante);
    }
    
    const addSolicitanteQuickBtn = qs('#btnAddSolicitanteQuick');
    if (addSolicitanteQuickBtn) {
        addSolicitanteQuickBtn.addEventListener('click', () => {
            const nombre = prompt('Nombre del nuevo solicitante:');
            const rol = prompt('Rol del solicitante:');
            const turno = prompt('Turno (Matutino/Vespertino):');
            const area = prompt('Área:');
            
            if (nombre && rol && turno && area) {
                const nuevoSolicitante = {
                    id: `US-${String((DB.solicitantes || []).length + 1).padStart(2, '0')}`,
                    nombre: nombre,
                    rol: rol,
                    turno: turno,
                    area: area,
                    activo: true
                };
                if (!DB.solicitantes) DB.solicitantes = [];
                DB.solicitantes.push(nuevoSolicitante);
                saveDB();
                fillSolicitantesSelect();
                renderSolicitantes();
                showToast('Solicitante agregado');
            }
        });
    }
    
    // Configurar atajos de teclado
    document.addEventListener('keydown', function(e) {
        // Ctrl + N: Nuevo producto (solo en vista productos)
        if ((e.ctrlKey || e.metaKey) && e.key === 'n') {
            e.preventDefault();
            const activeView = qs('.menu-item.active')?.dataset.view;
            if (activeView === 'productos') {
                showAddProductForm();
                setTimeout(() => qs('#newProductId')?.focus(), 100);
            }
        }
        
        // Ctrl + F: Buscar (en cualquier vista con campo de búsqueda)
        if ((e.ctrlKey || e.metaKey) && e.key === 'f') {
            e.preventDefault();
            const searchInput = qs('#searchProducto');
            if (searchInput) {
                searchInput.focus();
                searchInput.select();
            }
        }
        
        // Ctrl + S: Backup rápido
        if ((e.ctrlKey || e.metaKey) && e.key === 's') {
            e.preventDefault();
            backupData();
        }
        
        // Ctrl + Shift + S: Limpiar sistema (con confirmación)
        if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key === 'S') {
            e.preventDefault();
            limpiarSistema();
        }
        
        // ESC: Cerrar formularios modales
        if (e.key === 'Escape') {
            const addForm = qs('#addProductForm');
            if (addForm && !addForm.classList.contains('hidden')) {
                hideAddProductForm();
            }
            
            // Cerrar modales de historial
            const modals = qsa('.modal');
            modals.forEach(modal => modal.remove());
        }
        
        // Números + Alt: Navegación rápida entre vistas
        if (e.altKey && !isNaN(parseInt(e.key))) {
            const views = ['productos', 'entradas', 'requisiciones', 'salidas', 'reportes'];
            const index = parseInt(e.key) - 1;
            if (index >= 0 && index < views.length) {
                e.preventDefault();
                switchView(views[index]);
            }
        }
        
        // F1: Mostrar ayuda
        if (e.key === 'F1') {
            e.preventDefault();
            showKeyboardShortcuts();
        }
    });
    
    // Inicializar primera vista
    switchView('productos');
    
    // Inicializar items
    setTimeout(() => {
        addReqItem();
        addEntradaItem();
        
        // Ejecutar notificaciones iniciales
        checkLowStockNotifications();
    }, 100);
});