"""
Inicialización de routes
"""

from .auth import auth_bp
from .inventario import inventario_bp
from .requisiciones import requisiciones_bp
from .usuarios import usuarios_bp
from .compras import compras_bp
from .reportes import reportes_bp
from .configuracion import configuracion_bp
from .modulos import modulos_bp
from .permisos import permisos_bp
from .proveedores import proveedores_bp
from .alertas import alertas_bp
from .sistema import sistema_bp
from .ia import ia_bp
from .proceso_compra import proceso_compra_bp

__all__ = [
    'auth_bp', 'inventario_bp', 'requisiciones_bp', 'usuarios_bp',
    'compras_bp', 'reportes_bp', 'configuracion_bp', 'modulos_bp',
    'permisos_bp', 'proveedores_bp', 'alertas_bp', 'sistema_bp', 'ia_bp',
    'proceso_compra_bp'
]
