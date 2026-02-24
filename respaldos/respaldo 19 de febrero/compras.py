"""
Modelos de compras, proveedores, facturas y precios históricos para el sistema de almacén PINFRA
"""

from src.models.base import db, BaseModel
from datetime import datetime


class Proveedor(db.Model, BaseModel):
    __tablename__ = "proveedores"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), unique=True, nullable=False)
    contacto = db.Column(db.String(100))
    telefono = db.Column(db.String(50))
    email = db.Column(db.String(100))
    ordenes = db.relationship("OrdenCompra", backref="proveedor", lazy=True)


class OrdenCompra(db.Model, BaseModel):
    __tablename__ = "ordenes_compra"
    id = db.Column(db.Integer, primary_key=True)
    folio = db.Column(db.String(50), unique=True, nullable=False)
    proveedor_id = db.Column(db.Integer, db.ForeignKey("proveedores.id"))
    monto_total = db.Column(db.Float, default=0)
    estado = db.Column(db.String(50), default="Pendiente")
    creado_en = db.Column(db.DateTime, default=datetime.utcnow)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"))
    area_id = db.Column(db.Integer, db.ForeignKey("areas.id"))
    productos = db.relationship("OrdenCompraDetalle", backref="orden_compra", lazy=True)


class OrdenCompraDetalle(db.Model, BaseModel):
    __tablename__ = "orden_compra_detalles"
    id = db.Column(db.Integer, primary_key=True)
    orden_compra_id = db.Column(db.Integer, db.ForeignKey("ordenes_compra.id"))
    producto_id = db.Column(db.Integer, db.ForeignKey("productos.id"))
    cantidad = db.Column(db.Float, nullable=False)
    precio_unitario = db.Column(db.Float, nullable=False)


class Factura(db.Model, BaseModel):
    __tablename__ = "facturas"
    id = db.Column(db.Integer, primary_key=True)
    folio = db.Column(db.String(50), unique=True, nullable=False)
    orden_compra_id = db.Column(db.Integer, db.ForeignKey("ordenes_compra.id"))
    monto_total = db.Column(db.Float, default=0)
    estado_pago = db.Column(db.String(50), default="Pendiente")
    fecha_emision = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_vencimiento = db.Column(db.DateTime)
    detalles = db.relationship("FacturaDetalle", backref="factura", lazy=True)


class FacturaDetalle(db.Model, BaseModel):
    __tablename__ = "factura_detalles"
    id = db.Column(db.Integer, primary_key=True)
    factura_id = db.Column(db.Integer, db.ForeignKey("facturas.id"))
    producto_id = db.Column(db.Integer, db.ForeignKey("productos.id"))
    cantidad = db.Column(db.Float, nullable=False)
    precio_unitario = db.Column(db.Float, nullable=False)


class PrecioHistorico(db.Model, BaseModel):
    __tablename__ = "precios_historicos"
    id = db.Column(db.Integer, primary_key=True)
    producto_id = db.Column(db.Integer, db.ForeignKey("productos.id"))
    proveedor_id = db.Column(db.Integer, db.ForeignKey("proveedores.id"))
    precio = db.Column(db.Float, nullable=False)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
