"""
Modelos de requisiciones y órdenes de compra para el sistema de almacén PINFRA
"""

from src.models.base import db, BaseModel
from datetime import datetime
from sqlalchemy.orm import synonym


class Requisicion(db.Model, BaseModel):
    __tablename__ = "requisiciones"
    id = db.Column(db.Integer, primary_key=True)
    folio = db.Column(db.String(50), unique=True, nullable=False)
    descripcion = db.Column(db.String(200))
    estado = db.Column(db.String(50), default="Pendiente")
    creado_en = db.Column(db.DateTime, default=datetime.utcnow)
    # Alias compatible con código que referencia `fecha_creacion`
    fecha_creacion = synonym("creado_en")
    # Compatibilidad: nombre antiguo `numero`
    numero = synonym("folio")
    actualizado_en = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"))
    area_id = db.Column(db.Integer, db.ForeignKey("areas.id"))
    usuario_aprobacion_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"))
    productos = db.relationship("RequisicionProducto", backref="requisicion", lazy=True)


class RequisicionProducto(db.Model, BaseModel):
    __tablename__ = "requisicion_productos"
    id = db.Column(db.Integer, primary_key=True)
    requisicion_id = db.Column(db.Integer, db.ForeignKey("requisiciones.id"))
    producto_id = db.Column(db.Integer, db.ForeignKey("productos.id"))
    cantidad = db.Column(db.Float, nullable=False)


class RequisicionDetalle(db.Model, BaseModel):
    __tablename__ = "requisicion_detalles"
    id = db.Column(db.Integer, primary_key=True)
    requisicion_id = db.Column(db.Integer, db.ForeignKey("requisiciones.id"))
    producto_id = db.Column(db.Integer, db.ForeignKey("productos.id"))
    cantidad = db.Column(db.Float, nullable=False)
    observaciones = db.Column(db.String(200))


class RequisicionEstado(db.Model, BaseModel):
    __tablename__ = "requisicion_estados"
    id = db.Column(db.Integer, primary_key=True)
    requisicion_id = db.Column(db.Integer, db.ForeignKey("requisiciones.id"))
    estado = db.Column(db.String(50), nullable=False)
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"))


class Entrega(db.Model, BaseModel):
    __tablename__ = "entregas"
    id = db.Column(db.Integer, primary_key=True)
    requisicion_id = db.Column(db.Integer, db.ForeignKey("requisiciones.id"))
    fecha_entrega = db.Column(db.DateTime)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"))
    observaciones = db.Column(db.String(200))
