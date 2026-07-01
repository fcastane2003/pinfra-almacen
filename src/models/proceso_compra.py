"""
Modelos para el proceso de compra end-to-end.
Fase 3: capa de dominio para solicitudes de compra y pagos.
"""
from src.models.base import BaseModel, db
from datetime import datetime


class SolicitudCompra(BaseModel):
    """Puente entre requisición y orden de compra."""
    __tablename__ = 'solicitudes_compra'
    __table_args__ = (
        db.Index('idx_solicitudes_compra_estado', 'estado'),
        db.Index('idx_solicitudes_compra_requisicion', 'requisicion_id'),
    )

    requisicion_id = db.Column(db.Integer, db.ForeignKey('requisiciones.id'), nullable=False)
    orden_compra_id = db.Column(db.Integer, db.ForeignKey('ordenes_compra.id'))
    estado = db.Column(db.String(30), nullable=False, default='BORRADOR')
    observaciones = db.Column(db.Text)

    fecha_envio_compras = db.Column(db.DateTime)
    fecha_aprobacion_compras = db.Column(db.DateTime)

    creado_por_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'))
    actualizado_por_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'))

    requisicion = db.relationship('Requisicion', backref='solicitudes_compra')
    orden_compra = db.relationship('OrdenCompra', backref='solicitudes_compra')
    creado_por = db.relationship('Usuario', foreign_keys=[creado_por_id], backref='solicitudes_compra_creadas')
    actualizado_por = db.relationship('Usuario', foreign_keys=[actualizado_por_id], backref='solicitudes_compra_actualizadas')

    def to_dict(self):
        data = super().to_dict()
        data.update({
            'requisicion_id': self.requisicion_id,
            'orden_compra_id': self.orden_compra_id,
            'estado': self.estado,
            'observaciones': self.observaciones,
            'fecha_envio_compras': self.fecha_envio_compras.isoformat() if self.fecha_envio_compras else None,
            'fecha_aprobacion_compras': self.fecha_aprobacion_compras.isoformat() if self.fecha_aprobacion_compras else None,
            'creado_por_id': self.creado_por_id,
            'actualizado_por_id': self.actualizado_por_id
        })
        return data


class PagoProveedor(BaseModel):
    """Registro de pagos a proveedores para trazabilidad CxP."""
    __tablename__ = 'pagos_proveedor'
    __table_args__ = (
        db.Index('idx_pagos_proveedor_estado', 'estado'),
        db.Index('idx_pagos_proveedor_factura', 'factura_id'),
    )

    factura_id = db.Column(db.Integer, db.ForeignKey('facturas.id'), nullable=False)
    proveedor_id = db.Column(db.Integer, db.ForeignKey('proveedores.id'), nullable=False)

    monto_pagado = db.Column(db.Numeric(12, 2), nullable=False)
    fecha_pago = db.Column(db.Date, nullable=False)
    metodo_pago = db.Column(db.String(50))
    referencia_pago = db.Column(db.String(100))
    comprobante_ruta = db.Column(db.String(500))
    estado = db.Column(db.String(20), nullable=False, default='Pendiente')
    registrado_por_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'))

    factura = db.relationship('Factura', backref='pagos_proveedor')
    proveedor = db.relationship('Proveedor', backref='pagos_proveedor')
    registrado_por = db.relationship('Usuario', backref='pagos_registrados')

    def to_dict(self):
        data = super().to_dict()
        data.update({
            'factura_id': self.factura_id,
            'proveedor_id': self.proveedor_id,
            'monto_pagado': float(self.monto_pagado),
            'fecha_pago': self.fecha_pago.isoformat() if self.fecha_pago else None,
            'metodo_pago': self.metodo_pago,
            'referencia_pago': self.referencia_pago,
            'comprobante_ruta': self.comprobante_ruta,
            'estado': self.estado,
            'registrado_por_id': self.registrado_por_id
        })
        return data
