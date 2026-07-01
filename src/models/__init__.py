"""
Inicialización de modelos
"""
from src.models.base import BaseModel, db
from src.models.usuarios import Rol, Usuario, Area, Turno, RolPrivilegio, Sesion
from src.models.inventario import (
    Marca, CategoriaProducto, UnidadMedida, Producto, Ubicacion, Lote,
    MovimientoInventario
)
from src.models.requisiciones import (
    Requisicion, RequisicionDetalle, RequisicionEstado, Entrega
)
from src.models.compras import (
    Proveedor, OrdenCompra, OrdenCompraDetalle, Factura, FacturaDetalle, PrecioHistorico
)
from src.models.proceso_compra import SolicitudCompra, PagoProveedor
from src.models.auditoria import Auditoria, ConfiguracionSistema
from src.models.alertas import Alerta, PrediccionDemanda

__all__ = [
    'db', 'BaseModel',
    'Rol', 'Usuario', 'Area', 'Turno', 'RolPrivilegio', 'Sesion',
    'Marca', 'CategoriaProducto', 'UnidadMedida', 'Producto', 'Ubicacion',
    'Lote', 'MovimientoInventario',
    'Requisicion', 'RequisicionDetalle', 'RequisicionEstado', 'Entrega',
    'Proveedor', 'OrdenCompra', 'OrdenCompraDetalle', 'Factura',
    'PrecioHistorico', 'SolicitudCompra', 'PagoProveedor',
    'Auditoria', 'ConfiguracionSistema',
    'Alerta', 'PrediccionDemanda'
]
