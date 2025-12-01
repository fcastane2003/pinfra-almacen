// js/excel-worker.js - Web Worker para procesamiento de Excel
self.importScripts('../vendor/xlsx.full.min.js');

self.addEventListener('message', function(e) {
    const { type, data } = e.data;
    
    try {
        switch (type) {
            case 'PARSE_EXCEL':
                const result = parseExcelData(data);
                self.postMessage({ 
                    type: 'PARSE_SUCCESS', 
                    data: result 
                });
                break;
                
            case 'VALIDATE_DATA':
                const validated = validateData(data);
                self.postMessage({
                    type: 'VALIDATION_SUCCESS',
                    data: validated
                });
                break;
                
            default:
                self.postMessage({
                    type: 'ERROR',
                    error: 'Tipo de operación no soportado'
                });
        }
    } catch (error) {
        self.postMessage({
            type: 'ERROR',
            error: error.message
        });
    }
});

function parseExcelData(arrayBuffer) {
    try {
        const data = new Uint8Array(arrayBuffer);
        const workbook = XLSX.read(data, { type: 'array' });
        
        const result = {
            productos: processSheet(workbook, ['Productos', 'productos', 'Hoja1', 'Sheet1'], 'productos'),
            usuarios: processSheet(workbook, ['Usuarios', 'usuarios', 'Solicitantes', 'solicitantes', 'Hoja2', 'Sheet2'], 'usuarios'),
            proveedores: processSheet(workbook, ['Proveedores', 'proveedores', 'Hoja3', 'Sheet3'], 'proveedores'),
            metadata: {
                sheets: workbook.SheetNames,
                parsedAt: new Date().toISOString()
            }
        };
        
        return result;
    } catch (error) {
        throw new Error(`Error parsing Excel: ${error.message}`);
    }
}

function processSheet(workbook, possibleNames, type) {
    const sheetName = findSheetByName(workbook, possibleNames);
    if (!sheetName) return [];
    
    const worksheet = workbook.Sheets[sheetName];
    const jsonData = XLSX.utils.sheet_to_json(worksheet, { header: 1 });
    
    if (jsonData.length < 2) return [];
    
    const headers = jsonData[0].map(h => h ? String(h).trim().toLowerCase() : '');
    const rows = jsonData.slice(1);
    
    return rows.map((row, index) => {
        try {
            return createItem(row, headers, type, index);
        } catch (error) {
            console.warn(`Error en fila ${index + 2}:`, error);
            return null;
        }
    }).filter(item => item !== null);
}

function findSheetByName(workbook, possibleNames) {
    for (const name of possibleNames) {
        const found = workbook.SheetNames.find(sheet => 
            sheet.toLowerCase() === name.toLowerCase()
        );
        if (found) return found;
    }
    
    for (const sheetName of workbook.SheetNames) {
        const lowerSheetName = sheetName.toLowerCase();
        for (const name of possibleNames) {
            if (lowerSheetName.includes(name.toLowerCase())) {
                return sheetName;
            }
        }
    }
    
    return workbook.SheetNames.length > 0 ? workbook.SheetNames[0] : null;
}

function createItem(row, headers, type, index) {
    const baseItem = {
        id: '',
        nombre: '',
        fechaCreacion: new Date().toISOString(),
        fuente: 'excel_import'
    };
    
    switch (type) {
        case 'productos':
            return {
                ...baseItem,
                id: getCellValue(row, headers, ['id', 'código', 'codigo']) || `PROD_${Date.now()}_${index}`,
                nombre: getCellValue(row, headers, ['nombre', 'nombre de producto', 'producto']) || 'Producto sin nombre',
                descripcion: getCellValue(row, headers, ['descripción', 'descripcion', 'detalle']),
                marca: getCellValue(row, headers, ['marca', 'fabricante']),
                categoria: capitalizeFirst(getCellValue(row, headers, ['categoría', 'categoria', 'tipo']) || 'Limpieza'),
                cantidad: parseNumber(getCellValue(row, headers, ['cantidad', 'stock', 'existencia'])),
                unidad: getCellValue(row, headers, ['unidad', 'medida', 'um']) || 'Pza',
                stockMinimo: parseNumber(getCellValue(row, headers, ['stock mínimo', 'stock minimo', 'mínimo'])) || 1
            };
            
        case 'usuarios':
            return {
                ...baseItem,
                id: getCellValue(row, headers, ['id', 'código', 'codigo']) || `USER_${Date.now()}_${index}`,
                nombre: getCellValue(row, headers, ['nombre', 'usuario', 'empleado']) || 'Usuario sin nombre',
                rol: getCellValue(row, headers, ['rol', 'puesto', 'cargo']) || 'Auxiliar de Intendencia',
                turno: capitalizeFirst(getCellValue(row, headers, ['turno', 'horario']) || 'Matutino'),
                area: getCellValue(row, headers, ['área', 'area', 'departamento']) || 'Servicios Generales',
                ubicacion: getCellValue(row, headers, ['ubicación', 'ubicacion', 'sucursal']) || ''
            };
            
        case 'proveedores':
            return {
                ...baseItem,
                id: getCellValue(row, headers, ['id', 'código', 'codigo']) || `PROV_${Date.now()}_${index}`,
                nombre: getCellValue(row, headers, ['nombre', 'proveedor', 'empresa']) || 'Proveedor sin nombre',
                telefono: getCellValue(row, headers, ['teléfono', 'telefono', 'phone']) || '',
                email: getCellValue(row, headers, ['email', 'correo', 'mail']) || '',
                direccion: getCellValue(row, headers, ['dirección', 'direccion', 'address']) || ''
            };
            
        default:
            return baseItem;
    }
}

function getCellValue(row, headers, possibleNames) {
    const index = findColumnIndex(headers, possibleNames);
    if (index === -1 || index >= row.length) return '';
    
    const value = row[index];
    if (value === null || value === undefined || value === '') return '';
    
    return String(value).trim();
}

function findColumnIndex(headers, possibleNames) {
    for (const name of possibleNames) {
        const index = headers.findIndex(header => 
            header && header.toLowerCase().includes(name.toLowerCase())
        );
        if (index !== -1) return index;
    }
    return -1;
}

function parseNumber(value) {
    if (!value) return 0;
    let numValue = value;
    
    if (typeof numValue === 'string') {
        numValue = numValue.replace(/[^\d.-]/g, '');
    }
    
    const parsed = parseFloat(numValue);
    return isNaN(parsed) ? 0 : Math.max(0, parsed);
}

function capitalizeFirst(str) {
    if (!str) return '';
    return str.charAt(0).toUpperCase() + str.slice(1).toLowerCase();
}

function validateData(data) {
    // Validaciones básicas de seguridad
    return {
        ...data,
        productos: data.productos.map(prod => ({
            ...prod,
            nombre: sanitizeString(prod.nombre),
            descripcion: sanitizeString(prod.descripcion),
            marca: sanitizeString(prod.marca)
        })),
        usuarios: data.usuarios.map(user => ({
            ...user,
            nombre: sanitizeString(user.nombre),
            area: sanitizeString(user.area)
        })),
        proveedores: data.proveedores.map(prov => ({
            ...prov,
            nombre: sanitizeString(prov.nombre)
        }))
    };
}

function sanitizeString(str) {
    if (typeof str !== 'string') return '';
    return str.replace(/[<>]/g, '').substring(0, 500);
}