"""
Modelos de auditoría y configuración para el sistema de almacén PINFRA

"""

from src.models.base import db, BaseModel
from datetime import datetime


class Auditoria(db.Model, BaseModel):
    __tablename__ = "auditorias"
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"))
    accion = db.Column(db.String(100))
    fecha = db.Column(db.DateTime, default=datetime.utcnow)
    descripcion = db.Column(db.String(200))


class AuditoriaLog(db.Model, BaseModel):
    __tablename__ = "auditoria_logs"
    id = db.Column(db.Integer, primary_key=True)
    auditoria_id = db.Column(db.Integer, db.ForeignKey("auditorias.id"))
    mensaje = db.Column(db.String(200))
    fecha = db.Column(db.DateTime, default=datetime.utcnow)


class ConfiguracionSistema(db.Model, BaseModel):
    __tablename__ = "configuracion_sistema"
    id = db.Column(db.Integer, primary_key=True)
    clave = db.Column(db.String(100), unique=True, nullable=False)
    valor = db.Column(db.String(200))
