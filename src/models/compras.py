"""
Modelos de compras, proveedores, facturas y precios históricos para el sistema de almacén PINFRA
"""

from src.models.base import db, BaseModel
from datetime import datetime
from sqlalchemy.orm import synonym
import warnings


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
    # Compatibilidad con código que usa `fecha_creacion`
    fecha_creacion = synonym("creado_en")
    # Compatibilidad: algunos módulos usan `numero` y `total`
    numero = synonym("folio")
    total = synonym("monto_total")
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"))
    area_id = db.Column(db.Integer, db.ForeignKey("areas.id"))
    # Relación opcional a Usuario para acceso directo si el modelo Usuario existe
    usuario = db.relationship("Usuario", foreign_keys=[usuario_id], uselist=False)

    # Compatibilidad: algunos módulos esperan `creado_por` (id del usuario que creó)
    @property
    def creado_por(self):
        return self.usuario_id

    productos = db.relationship("OrdenCompraDetalle", backref="orden_compra", lazy=True)

    # Compatibilidad: alias `detalles` usado en partes del código
    @property
    def detalles(self):
        return self.productos

    # Mapeo de columna `observaciones` existente en la BD
    observaciones = db.Column(db.Text)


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
    # Compatibilidad con código y consultas que usan `fecha_factura`
    fecha_factura = synonym("fecha_emision")
    # Compatibilidad con nombres anteriores
    numero_factura = synonym("folio")
    total = synonym("monto_total")
    fecha_vencimiento = db.Column(db.DateTime)
    detalles = db.relationship("FacturaDetalle", backref="factura", lazy=True)
    # Relación a la orden de compra asociada (compatibilidad)
    orden_compra = db.relationship(
        "OrdenCompra", backref="facturas", foreign_keys=[orden_compra_id]
    )

    # Compatibilidad: exponer `proveedor` y `proveedor_id` a partir de la orden asociada
    @property
    def proveedor(self):
        if self.orden_compra:
            return self.orden_compra.proveedor
        return None

    @property
    def proveedor_id(self):
        if self.orden_compra:
            return self.orden_compra.proveedor_id
        return None

    # Compatibilidad: exponer `estado` y `fecha_recepcion` esperados por serializadores antiguos
    @property
    def estado(self):
        return self.estado_pago

    @property
    def fecha_recepcion(self):
        # A falta de una columna explícita, usar la fecha de emisión como recepción
        return self.fecha_emision

    @property
    def procesada_inventario(self):
        # Flag de compatibilidad; si no existe en la BD asumimos False
        return False

    @property
    def observaciones(self):
        # Compatibilidad: devolver cadena vacía si no existe la columna
        return ""

    # Normalización: exponer `estado_pago` como nombre canónico y mantener `estado`
    # como alias con aviso deprecatorio.
    @property
    def estado_pago_alias(self):
        warnings.warn(
            "`Factura.estado` está deprecado; use `estado_pago`.", DeprecationWarning
        )
        return self.estado_pago

    @estado_pago_alias.setter
    def estado_pago_alias(self, value):
        warnings.warn(
            "`Factura.estado` está deprecado; use `estado_pago`.", DeprecationWarning
        )
        self.estado_pago = value

    @property
    def recibido_por(self):
        # Compatibilidad: id/usuario que recibió la factura; devolver None si no existe
        return None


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

    evidencia_factura_ruta = db.Column(
        db.String(500)
    )  # Ruta(s) de imágenes de la factura física
    # Relaciones mínimas (evitar relaciones sin claves foráneas definidas)
    proveedor = db.relationship("Proveedor", backref="precios_historicos")
