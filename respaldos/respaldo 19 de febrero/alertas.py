"""
Modelos de alertas y predicción de demanda para el sistema de almacén PINFRA
"""

from src.models.base import db, BaseModel
from datetime import datetime


class Alerta(db.Model, BaseModel):
    __tablename__ = "alertas"
    id = db.Column(db.Integer, primary_key=True)
    tipo = db.Column(db.String(100))
    mensaje = db.Column(db.String(200))
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    producto_id = db.Column(db.Integer, db.ForeignKey("productos.id"))


class PrediccionDemanda(db.Model, BaseModel):
    __tablename__ = "predicciones_demanda"
    id = db.Column(db.Integer, primary_key=True)
    producto_id = db.Column(db.Integer, db.ForeignKey("productos.id"))
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    cantidad_predicha = db.Column(db.Float)
