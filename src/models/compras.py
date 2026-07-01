"""
Modelos - Compras y Facturas
Almacén PINFRA v2.0
"""
from src.models.base import BaseModel, db
from datetime import datetime


class Proveedor(BaseModel):
    """Modelo de Proveedor"""
    __tablename__ = 'proveedores'
    
    codigo = db.Column(db.String(20), unique=True, nullable=False)
    nombre = db.Column(db.String(200), nullable=False)
    contacto = db.Column(db.String(100))
    email = db.Column(db.String(100))
    telefono = db.Column(db.String(20))
    cuenta_bancaria = db.Column(db.String(50))
    rfc = db.Column(db.String(13))
    clabe = db.Column(db.String(18))
    banco = db.Column(db.String(100))
    terminos_pago = db.Column(db.String(50))
    dias_entrega = db.Column(db.Integer, default=5)
    activo = db.Column(db.Boolean, default=True)
    
    # Relaciones
    ordenes_compra = db.relationship('OrdenCompra', backref='proveedor', cascade='all, delete-orphan')


class OrdenCompra(BaseModel):
    """Modelo de Orden de Compra"""
    __tablename__ = 'ordenes_compra'
    
    numero = db.Column(db.String(50), unique=True, nullable=False)  # ORD-20241210-001
    proveedor_id = db.Column(db.Integer, db.ForeignKey('proveedores.id'), nullable=False)
    requisicion_id = db.Column(db.Integer, db.ForeignKey('requisiciones.id'))
    
    fecha_creacion = db.Column(db.Date, nullable=False)
    fecha_estimada_entrega = db.Column(db.Date)
    fecha_entrega_real = db.Column(db.Date)
    
    estado = db.Column(db.String(20), default='Creada')  # Creada, Aprobada, Facturada, Completada
    estado_pago = db.Column(db.String(20), default='Pendiente')  # Pendiente, Pagado
    fecha_pago = db.Column(db.DateTime)
    comprobante_pago_ruta = db.Column(db.String(500))
    total = db.Column(db.Numeric(12, 2))
    
    creado_por_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'))
    aprobado_por_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'))
    fecha_aprobacion = db.Column(db.DateTime)
    observaciones = db.Column(db.Text)
    
    # Evidencias de Orden de Compra
    evidencia_orden_ruta = db.Column(db.String(500))  # Ruta(s) de imágenes de la OC física
    
    # Relaciones
    creado_por = db.relationship('Usuario', foreign_keys=[creado_por_id], backref='ordenes_compra_creadas')
    aprobado_por = db.relationship('Usuario', foreign_keys=[aprobado_por_id], backref='ordenes_compra_aprobadas')
    requisicion = db.relationship('Requisicion', backref='ordenes_compra')
    detalles = db.relationship('OrdenCompraDetalle', backref='orden', cascade='all, delete-orphan')


class OrdenCompraDetalle(BaseModel):
    """Modelo de Detalle de Orden de Compra"""
    __tablename__ = 'ordenes_compra_detalle'
    
    orden_compra_id = db.Column(db.Integer, db.ForeignKey('ordenes_compra.id'), nullable=False)
    producto_id = db.Column(db.Integer, db.ForeignKey('productos.id'), nullable=False)
    
    cantidad = db.Column(db.Numeric(10, 2), nullable=False)
    costo_unitario = db.Column(db.Numeric(12, 6), nullable=False)
    
    # Relaciones
    producto = db.relationship('Producto', backref='ordenes_compra_detalles')


class Factura(BaseModel):
    """Modelo de Factura de Proveedor"""
    __tablename__ = 'facturas'
    
    numero_factura = db.Column(db.String(50), unique=True, nullable=False)
    numero_serie = db.Column(db.String(20))
    
    proveedor_id = db.Column(db.Integer, db.ForeignKey('proveedores.id'), nullable=False)
    orden_compra_id = db.Column(db.Integer, db.ForeignKey('ordenes_compra.id'))
    
    fecha_factura = db.Column(db.Date, nullable=False)
    fecha_recepcion = db.Column(db.Date, nullable=False)
    total = db.Column(db.Numeric(12, 2), default=0)
    
    estado = db.Column(db.String(20), default='Borrador')  # Borrador, Completada, Anulada
    procesada_inventario = db.Column(db.Boolean, default=False)
    
    recibido_por_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'))
    observaciones = db.Column(db.Text)
    archivo_factura_ruta = db.Column(db.String(255))
    
    # Evidencias de Factura (imágenes)
    evidencia_factura_ruta = db.Column(db.String(500))  # Ruta(s) de imágenes de la factura física
    
    # Relaciones
    proveedor = db.relationship('Proveedor', backref='facturas')
    orden_compra = db.relationship('OrdenCompra', backref='facturas')
    recibido_por = db.relationship('Usuario', backref='facturas_recibidas')
    detalles = db.relationship('FacturaDetalle', backref='factura', cascade='all, delete-orphan')


class FacturaDetalle(BaseModel):
    """Modelo de Detalle de Factura"""
    __tablename__ = 'facturas_detalle'
    
    factura_id = db.Column(db.Integer, db.ForeignKey('facturas.id'), nullable=False)
    producto_id = db.Column(db.Integer, db.ForeignKey('productos.id'), nullable=False)
    
    cantidad = db.Column(db.Numeric(10, 2), nullable=False)
    precio_unitario = db.Column(db.Numeric(10, 2), nullable=False)
    monto = db.Column(db.Numeric(10, 2), default=0)
    
    estado = db.Column(db.String(20), default='Recibido')  # Recibido, Parcial, Pendiente
    observaciones = db.Column(db.Text)
    
    # Relaciones
    producto = db.relationship('Producto', backref='facturas_detalles')
    
    def calcular_monto(self):
        """Calcula monto automáticamente"""
        self.monto = float(self.cantidad) * float(self.precio_unitario)
        return float(self.monto)


class PrecioHistorico(BaseModel):
    """Modelo de Histórico de Precios"""
    __tablename__ = 'precios_historico'
    
    producto_id = db.Column(db.Integer, db.ForeignKey('productos.id'), nullable=False)
    proveedor_id = db.Column(db.Integer, db.ForeignKey('proveedores.id'))
    
    costo_unitario = db.Column(db.Numeric(10, 2), nullable=False)
    fecha_cambio = db.Column(db.Date, nullable=False)
    
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'))
    motivo = db.Column(db.String(255))
    
    # Relaciones
    producto = db.relationship('Producto', backref='precios_historico')
    proveedor = db.relationship('Proveedor', backref='precios_historico')
    usuario = db.relationship('Usuario', backref='cambios_precio')
