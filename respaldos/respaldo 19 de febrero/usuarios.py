"""
Modelos de usuarios, roles, áreas y privilegios para el sistema de almacén PINFRA
"""

from src.models.base import db, BaseModel
from werkzeug.security import generate_password_hash, check_password_hash


class Rol(db.Model, BaseModel):
    __tablename__ = "roles"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), unique=True, nullable=False)
    codigo = db.Column(db.String(20), unique=True, nullable=False)
    descripcion = db.Column(db.String(200))
    privilegios = db.relationship("RolPrivilegio", backref="rol", lazy=True)
    usuarios = db.relationship("Usuario", backref="rol", lazy=True)


class Area(db.Model, BaseModel):
    __tablename__ = "areas"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), unique=True, nullable=False)
    descripcion = db.Column(db.String(200))
    usuarios = db.relationship("Usuario", backref="area", lazy=True)


class Usuario(db.Model, BaseModel):
    __tablename__ = "usuarios"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    activo = db.Column(db.Boolean, default=True)
    rol_id = db.Column(db.Integer, db.ForeignKey("roles.id"))
    area_id = db.Column(db.Integer, db.ForeignKey("areas.id"))
    turno_id = db.Column(db.Integer, db.ForeignKey("turnos.id"))
    # Otros campos relevantes...

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class RolPrivilegio(db.Model, BaseModel):
    __tablename__ = "rol_privilegios"
    id = db.Column(db.Integer, primary_key=True)
    rol_id = db.Column(db.Integer, db.ForeignKey("roles.id"))
    privilegio = db.Column(db.String(100), nullable=False)


class Turno(db.Model, BaseModel):
    __tablename__ = "turnos"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), unique=True, nullable=False)
    descripcion = db.Column(db.String(200))
    usuarios = db.relationship("Usuario", backref="turno", lazy=True)


class Sesion(db.Model, BaseModel):
    __tablename__ = "sesiones"
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"))
    inicio = db.Column(db.DateTime)
    fin = db.Column(db.DateTime)


class AuditoriaPermiso(db.Model, BaseModel):
    __tablename__ = "auditoria_permisos"
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"))
    accion = db.Column(db.String(100))
    fecha = db.Column(db.DateTime)
