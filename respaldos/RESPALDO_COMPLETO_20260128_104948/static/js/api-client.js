/**

 * API Client para Almacén PINFRA v2.0

 * Funciones para consumir endpoints REST

 */



const API_BASE = '/api';



// Headers con JWT token

function getHeaders() {

    const token = localStorage.getItem('token');

    return {

        'Content-Type': 'application/json',

        'Authorization': token ? `Bearer ${token}` : ''

    };

}



// Inventario APIs

const Inventario = {

    getProductos: async (page = 1, per_page = 10, buscar = "", letra = "") => {

        let url = `${API_BASE}/inventario/productos?page=${page}&per_page=${per_page}`;

        if (buscar) {

            url += `&buscar=${encodeURIComponent(buscar)}`;

        }

        if (letra) {

            url += `&letra=${encodeURIComponent(letra)}`;

        }

        const response = await fetch(url, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    getProducto: async (id) => {

        const response = await fetch(`${API_BASE}/inventario/productos/${id}`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    crearProducto: async (data) => {

        const response = await fetch(`${API_BASE}/inventario/productos`, {

            method: 'POST',

            headers: getHeaders(),

            body: JSON.stringify(data)

        });

        return response.json();

    },

    

    actualizarProducto: async (id, data) => {

        const response = await fetch(`${API_BASE}/inventario/productos/${id}`, {

            method: 'PUT',

            headers: getHeaders(),

            body: JSON.stringify(data)

        });

        return response.json();

    },

    

    eliminarProducto: async (id) => {

        const response = await fetch(`${API_BASE}/inventario/productos/${id}`, {

            method: 'DELETE',

            headers: getHeaders()

        });

        return response.json();

    },

    

    getEstadisticas: async () => {

        const response = await fetch(`${API_BASE}/inventario/estadisticas`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    getCategorias: async () => {

        const response = await fetch(`${API_BASE}/inventario/categorias`, {

            headers: getHeaders()

        });

        return response.json();

    }

};



// Requisiciones APIs

const Requisiciones = {

    getRequisiciones: async (page = 1, per_page = 10) => {

        const response = await fetch(`${API_BASE}/requisiciones/requisiciones?page=${page}&per_page=${per_page}`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    getRequisicion: async (id) => {

        const response = await fetch(`${API_BASE}/requisiciones/requisiciones/${id}`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    crearRequisicion: async (data) => {

        const response = await fetch(`${API_BASE}/requisiciones/requisiciones`, {

            method: 'POST',

            headers: getHeaders(),

            body: JSON.stringify(data)

        });

        return response.json();

    },

    

    actualizarRequisicion: async (id, data) => {

        const response = await fetch(`${API_BASE}/requisiciones/requisiciones/${id}`, {

            method: 'PUT',

            headers: getHeaders(),

            body: JSON.stringify(data)

        });

        return response.json();

    },

    

    eliminarRequisicion: async (id) => {

        const response = await fetch(`${API_BASE}/requisiciones/requisiciones/${id}`, {

            method: 'DELETE',

            headers: getHeaders()

        });

        const data = await response.json();

        if (!response.ok) {

            return { error: data.error || data.msg || 'Error al eliminar requisición' };

        }

        return data;

    },

    

    aprobarRequisicion: async (id) => {

        const response = await fetch(`${API_BASE}/requisiciones/requisiciones/${id}/aprobar`, {

            method: 'POST',

            headers: getHeaders()

        });

        return response.json();

    },

    

    rechazarRequisicion: async (id) => {

        const response = await fetch(`${API_BASE}/requisiciones/requisiciones/${id}/rechazar`, {

            method: 'POST',

            headers: getHeaders()

        });

        return response.json();

    },

    

    getEstadisticas: async () => {

        const response = await fetch(`${API_BASE}/requisiciones/estadisticas`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    exportarPDF: async (id) => {

        const token = localStorage.getItem('token');

        if (token) {

            window.location.href = `${API_BASE}/requisiciones/requisiciones/${id}/exportar-pdf?token=${token}`;

        } else {

            window.location.href = `${API_BASE}/requisiciones/requisiciones/${id}/exportar-pdf`;

        }

    },

    

    exportarExcel: async (id) => {

        const token = localStorage.getItem('token');

        if (token) {

            window.location.href = `${API_BASE}/requisiciones/requisiciones/${id}/exportar-excel?token=${token}`;

        } else {

            window.location.href = `${API_BASE}/requisiciones/requisiciones/${id}/exportar-excel`;

        }

    },

    

    entregarRequisicion: async (id) => {

        const response = await fetch(`${API_BASE}/requisiciones/requisiciones/${id}/entregar`, {

            method: 'POST',

            headers: getHeaders(),

            body: JSON.stringify({})

        });

        return response.json();

    }

};



// Compras APIs

const Compras = {

    getOrdenes: async (page = 1, per_page = 10) => {

        const response = await fetch(`${API_BASE}/compras/ordenes?page=${page}&per_page=${per_page}`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    getOrden: async (id) => {

        const response = await fetch(`${API_BASE}/compras/ordenes/${id}`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    crearOrden: async (data) => {

        const response = await fetch(`${API_BASE}/compras/ordenes`, {

            method: 'POST',

            headers: getHeaders(),

            body: JSON.stringify(data)

        });

        return response.json();

    },

    

    actualizarOrden: async (id, data) => {

        const response = await fetch(`${API_BASE}/compras/ordenes/${id}`, {

            method: 'PUT',

            headers: getHeaders(),

            body: JSON.stringify(data)

        });

        return response.json();

    },

    

    eliminarOrden: async (id) => {

        const response = await fetch(`${API_BASE}/compras/ordenes/${id}`, {

            method: 'DELETE',

            headers: getHeaders()

        });

        return response.json();

    },

    

    recibirOrden: async (id) => {

        const response = await fetch(`${API_BASE}/compras/ordenes/${id}/recibir`, {

            method: 'POST',

            headers: getHeaders()

        });

        return response.json();

    },

    

    getEstadisticas: async () => {

        const response = await fetch(`${API_BASE}/compras/estadisticas`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    getProveedores: async (page = 1, per_page = 100) => {

        const response = await fetch(`${API_BASE}/compras/proveedores?page=${page}&per_page=${per_page}`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    getProveedor: async (id) => {

        const response = await fetch(`${API_BASE}/compras/proveedores/${id}`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    // Facturas

    getFacturas: async (page = 1, per_page = 10) => {

        const response = await fetch(`${API_BASE}/compras/facturas?page=${page}&per_page=${per_page}`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    getFactura: async (id) => {

        const response = await fetch(`${API_BASE}/compras/facturas/${id}`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    crearFactura: async (data) => {

        const response = await fetch(`${API_BASE}/compras/facturas`, {

            method: 'POST',

            headers: getHeaders(),

            body: JSON.stringify(data)

        });

        return response.json();

    },

    

    actualizarFactura: async (id, data) => {

        const response = await fetch(`${API_BASE}/compras/facturas/${id}`, {

            method: 'PUT',

            headers: getHeaders(),

            body: JSON.stringify(data)

        });

        return response.json();

    },

    

    eliminarFactura: async (id) => {

        const response = await fetch(`${API_BASE}/compras/facturas/${id}`, {

            method: 'DELETE',

            headers: getHeaders()

        });

        return response.json();

    }

};



// Facturas API (cliente)

const Facturas = Compras;



// Reportes APIs

const Reportes = {

    getResumen: async () => {

        const response = await fetch(`${API_BASE}/reportes/resumen`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    getProductosBajoStock: async () => {

        const response = await fetch(`${API_BASE}/reportes/productos-bajo-stock`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    getProductosMasVendidos: async (dias = 30) => {

        const response = await fetch(`${API_BASE}/reportes/productos-mas-vendidos?dias=${dias}`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    getMovimientos: async (page = 1, per_page = 20) => {

        const response = await fetch(`${API_BASE}/reportes/movimientos?page=${page}&per_page=${per_page}`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    getValorInventario: async () => {

        const response = await fetch(`${API_BASE}/reportes/valor-inventario`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    getTendencias: async (meses = 6) => {

        const response = await fetch(`${API_BASE}/reportes/tendencias?meses=${meses}`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    getComprasGastos: async (meses = 12) => {

        const response = await fetch(`${API_BASE}/reportes/compras-gastos?meses=${meses}`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    getRequisicionesEstado: async () => {

        const response = await fetch(`${API_BASE}/reportes/requisiciones-estado`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    exportarInventarioPDF: async () => {

        window.location.href = `${API_BASE}/reportes/inventario/exportar-pdf`;

    },

    

    exportarInventarioExcel: async () => {

        window.location.href = `${API_BASE}/reportes/inventario/exportar-excel`;

    }

};



// Usuarios APIs

const Usuarios = {

    getUsuarios: async (page = 1, per_page = 10) => {

        const response = await fetch(`${API_BASE}/usuarios/usuarios?page=${page}&per_page=${per_page}`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    getUsuario: async (id) => {

        const response = await fetch(`${API_BASE}/usuarios/usuarios/${id}`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    crearUsuario: async (data) => {

        const response = await fetch(`${API_BASE}/usuarios/usuarios`, {

            method: 'POST',

            headers: getHeaders(),

            body: JSON.stringify(data)

        });

        return response.json();

    },

    

    actualizarUsuario: async (id, data) => {

        const response = await fetch(`${API_BASE}/usuarios/usuarios/${id}`, {

            method: 'PUT',

            headers: getHeaders(),

            body: JSON.stringify(data)

        });

        return response.json();

    },

    

    eliminarUsuario: async (id) => {

        const response = await fetch(`${API_BASE}/usuarios/usuarios/${id}`, {

            method: 'DELETE',

            headers: getHeaders()

        });

        return response.json();

    },

    

    cambiarEstado: async (id) => {

        const response = await fetch(`${API_BASE}/usuarios/usuarios/${id}/cambiar-estado`, {

            method: 'POST',

            headers: getHeaders()

        });

        return response.json();

    },

    

    getRoles: async () => {

        const response = await fetch(`${API_BASE}/usuarios/roles`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    getEstadisticas: async () => {

        const response = await fetch(`${API_BASE}/usuarios/estadisticas`, {

            headers: getHeaders()

        });

        return response.json();

    }

};



// Configuración APIs

const Configuracion = {

    getInfoSistema: async () => {

        const response = await fetch(`${API_BASE}/configuracion/info-sistema`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    getConfiguraciones: async () => {

        const response = await fetch(`${API_BASE}/configuracion/configuraciones`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    getConfiguracion: async (key) => {

        const response = await fetch(`${API_BASE}/configuracion/configuraciones/${key}`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    actualizarConfiguracion: async (key, value) => {

        const response = await fetch(`${API_BASE}/configuracion/configuraciones/${key}`, {

            method: 'PUT',

            headers: getHeaders(),

            body: JSON.stringify({ value })

        });

        return response.json();

    },

    

    respaldar: async () => {

        const response = await fetch(`${API_BASE}/configuracion/respaldar`, {

            method: 'POST',

            headers: getHeaders()

        });

        return response.json();

    },

    

    restaurar: async (archivo) => {

        const response = await fetch(`${API_BASE}/configuracion/restaurar`, {

            method: 'POST',

            headers: getHeaders(),

            body: JSON.stringify({ archivo_respaldo: archivo })

        });

        return response.json();

    },

    

    getLogs: async (page = 1, per_page = 20) => {

        const response = await fetch(`${API_BASE}/configuracion/logs?page=${page}&per_page=${per_page}`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    getAuditoria: async () => {

        const response = await fetch(`${API_BASE}/configuracion/auditoria`, {

            headers: getHeaders()

        });

        return response.json();

    },

    

    getIntegraciones: async () => {

        const response = await fetch(`${API_BASE}/configuracion/integraciones`, {

            headers: getHeaders()

        });

        return response.json();

    }

};

