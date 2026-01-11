"""
Modelos - Usuarios, Roles y Seguridad
Almacén PINFRA v2.0
"""
from src.models.base import BaseModel, db
from datetime import datetime
import bcrypt
import logging

logger = logging.getLogger(__name__)


class Rol(BaseModel):
    """Modelo de Rol del sistema"""
    __tablename__ = 'roles'
    
    codigo = db.Column(db.String(50), unique=True, nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.Text)
    nivel_jerarquia = db.Column(db.Integer)
    activo = db.Column(db.Boolean, default=True)
    
    # Relaciones
    usuarios = db.relationship('Usuario', backref='rol_obj', lazy=True)
    privilegios = db.relationship('RolPrivilegio', backref='rol', cascade='all, delete-orphan')
    
    def to_dict(self):
        data = super().to_dict()
        data.update({
            'codigo': self.codigo,
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'nivel_jerarquia': self.nivel_jerarquia,
            'activo': self.activo
        })
        return data


class Area(BaseModel):
    """Modelo de Área del sistema"""
    __tablename__ = 'areas'
    
    nombre = db.Column(db.String(100), unique=True, nullable=False)
    descripcion = db.Column(db.Text)
    responsable_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'))
    activo = db.Column(db.Boolean, default=True)
    
    def to_dict(self):
        data = super().to_dict()
        data.update({
            'nombre': self.nombre,
            'descripcion': self.descripcion,
            'activo': self.activo
        })
        return data


class Usuario(BaseModel):
    """Modelo de Usuario"""
    __tablename__ = 'usuarios'
    
    codigo = db.Column(db.String(10), unique=True, nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    
    rol_id = db.Column(db.Integer, db.ForeignKey('roles.id'))
    area_id = db.Column(db.Integer, db.ForeignKey('areas.id'))
    turno_id = db.Column(db.Integer, db.ForeignKey('turnos.id'))
    
    telefono = db.Column(db.String(20))
    activo = db.Column(db.Boolean, default=True)
    ultimo_login = db.Column(db.DateTime)
    intentos_fallidos = db.Column(db.Integer, default=0)
    bloqueado_hasta = db.Column(db.DateTime)
    debe_cambiar_password = db.Column(db.Boolean, default=False)
    
    def __init__(self, *args, **kwargs):
        # Permitir nombre_usuario como alias de username
        if 'nombre_usuario' in kwargs:
            kwargs['username'] = kwargs.pop('nombre_usuario')
        super().__init__(*args, **kwargs)
    
    def set_password(self, password):
        """Hashear y guardar contraseña"""
        self.password_hash = bcrypt.hashpw(
            password.encode('utf-8'),
            bcrypt.gensalt(rounds=12)
        ).decode('utf-8')
    
    def establecer_password(self, password):
        self.set_password(password)
    
    def verify_password(self, password):
        """Verificar contraseña"""
        try:
            # Manejar si password_hash es bytes o string
            hash_to_check = self.password_hash
            
            if isinstance(hash_to_check, str):
                hash_to_check = hash_to_check.encode('utf-8')
            
            return bcrypt.checkpw(
                password.encode('utf-8'),
                hash_to_check
            )
        except Exception as e:
            logger.error(f"Error verificando contraseña: {e}")
            return False
    
    def to_dict(self):
        data = super().to_dict()
        data.update({
            'codigo': self.codigo,
            'nombre': self.nombre,
            'email': self.email,
            'username': self.username,
            'rol': self.rol_obj.nombre if self.rol_obj else None,
            'telefono': self.telefono,
            'activo': self.activo,
            'ultimo_login': self.ultimo_login.isoformat() if self.ultimo_login else None
        })
        return data


class Turno(BaseModel):
    """Modelo de Turno"""
    __tablename__ = 'turnos'
    
    nombre = db.Column(db.String(50), unique=True, nullable=False)
    hora_inicio = db.Column(db.String(5))  # HH:MM
    hora_fin = db.Column(db.String(5))     # HH:MM
    activo = db.Column(db.Boolean, default=True)
    
    def to_dict(self):
        data = super().to_dict()
        data.update({
            'nombre': self.nombre,
            'hora_inicio': self.hora_inicio,
            'hora_fin': self.hora_fin,
            'activo': self.activo
        })
        return data


class RolPrivilegio(BaseModel):
    """Modelo de Privilegios por Rol"""
    __tablename__ = 'roles_privilegios'
    __table_args__ = (
        db.UniqueConstraint('rol_id', 'modulo', 'accion', name='uq_rol_modulo_accion'),
    )
    
    rol_id = db.Column(db.Integer, db.ForeignKey('roles.id'), nullable=False)
    modulo = db.Column(db.String(50), nullable=False)  # inventario, requisiciones, usuarios
    accion = db.Column(db.String(50), nullable=False)  # crear, leer, actualizar, eliminar
    permitido = db.Column(db.Boolean, default=False)
    
    def to_dict(self):
        data = super().to_dict()
        data.update({
            'rol_id': self.rol_id,
            'modulo': self.modulo,
            'accion': self.accion,
            'permitido': self.permitido
        })
        return data


class AuditoriaPermiso(BaseModel):
    """Modelo de Auditoría de Cambios de Permisos"""
    __tablename__ = 'auditoria_permisos'
    
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    accion = db.Column(db.String(100), nullable=False)  # ACTUALIZAR_PERMISOS, FORZAR_CAMBIOS, etc
    modulo = db.Column(db.String(50), nullable=False)   # multi o módulo específico
    cambios = db.Column(db.Text)  # JSON de cambios realizados
    detalles = db.Column(db.Text)  # Detalles adicionales
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    usuario = db.relationship('Usuario', backref='cambios_permisos')
    
    def to_dict(self):
        data = super().to_dict()
        data.update({
            'usuario_id': self.usuario_id,
            'accion': self.accion,
            'modulo': self.modulo,
            'cambios': self.cambios,
            'detalles': self.detalles,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        })
        return data


class Sesion(BaseModel):
    """Modelo de Sesión de Usuario"""
    __tablename__ = 'sesiones'
    
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=False)
    token = db.Column(db.String(500), unique=True, nullable=False)
    ip_address = db.Column(db.String(45))
    fecha_expiracion = db.Column(db.DateTime)
    activa = db.Column(db.Boolean, default=True)
    
    usuario = db.relationship('Usuario', backref='sesiones')
