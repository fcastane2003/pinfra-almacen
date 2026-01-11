"""
Modelos - Auditoría y Configuración
Almacén PINFRA v2.0
"""
from src.models.base import BaseModel, db
from datetime import datetime
import json


class Auditoria(BaseModel):
    """Modelo de Auditoría"""
    __tablename__ = 'auditoria'
    
    tabla_afectada = db.Column(db.String(100), nullable=False)
    tipo_accion = db.Column(db.String(20), nullable=False)  # INSERT, UPDATE, DELETE
    registro_id = db.Column(db.Integer)
    
    datos_anterior = db.Column(db.Text)  # JSON
    datos_nuevo = db.Column(db.Text)     # JSON
    
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'))
    fecha_accion = db.Column(db.DateTime, default=datetime.utcnow)
    ip_address = db.Column(db.String(45))
    observaciones = db.Column(db.Text)
    
    # Relaciones
    usuario = db.relationship('Usuario', backref='auditorias')


class AuditoriaLog(db.Model):
    """
    Modelo para registrar todas las acciones de auditoría en el sistema.
    Permite rastrear quién hizo qué, cuándo y desde dónde.
    Versión mejorada para 2025.
    """
    __tablename__ = 'auditoria_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), nullable=True, index=True)
    usuario_nombre = db.Column(db.String(100), nullable=True)
    
    # Información de la acción
    accion = db.Column(db.String(100), index=True)  # CREATE, UPDATE, DELETE, LOGIN, EXPORT, etc
    tabla = db.Column(db.String(50), index=True)
    registro_id = db.Column(db.Integer, index=True)
    
    # Detalles
    detalles = db.Column(db.JSON)
    resultado = db.Column(db.String(20), index=True)  # SUCCESS, ERROR, WARNING
    descripcion = db.Column(db.String(500))
    error_message = db.Column(db.String(255))
    
    # Información de la solicitud
    ip_cliente = db.Column(db.String(50), index=True)
    user_agent = db.Column(db.String(255))
    metodo_http = db.Column(db.String(10))
    endpoint = db.Column(db.String(255), index=True)
    
    # Impacto
    duracion_ms = db.Column(db.Integer)
    registros_afectados = db.Column(db.Integer, default=1)
    
    def to_dict(self):
        """Convertir a diccionario"""
        return {
            'id': self.id,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'usuario_id': self.usuario_id,
            'usuario_nombre': self.usuario_nombre,
            'accion': self.accion,
            'tabla': self.tabla,
            'registro_id': self.registro_id,
            'resultado': self.resultado,
            'descripcion': self.descripcion,
            'detalles': self.detalles,
            'ip_cliente': self.ip_cliente,
            'endpoint': self.endpoint,
            'duracion_ms': self.duracion_ms,
            'registros_afectados': self.registros_afectados
        }
    
    @staticmethod
    def get_por_usuario(usuario_id, limite=100):
        """Obtener logs de un usuario"""
        return AuditoriaLog.query.filter_by(usuario_id=usuario_id).order_by(
            AuditoriaLog.timestamp.desc()).limit(limite).all()
    
    @staticmethod
    def get_errores_recientes(limite=20):
        """Obtener errores recientes"""
        return AuditoriaLog.query.filter_by(resultado='ERROR').order_by(
            AuditoriaLog.timestamp.desc()).limit(limite).all()


class ConfiguracionSistema(BaseModel):
    """Modelo de Configuración del Sistema"""
    __tablename__ = 'config_sistema'
    
    clave = db.Column(db.String(100), unique=True, nullable=False)
    valor = db.Column(db.String(500))
    tipo = db.Column(db.String(20))  # string, integer, boolean, json
    descripcion = db.Column(db.Text)
    
    modificado_por_id = db.Column(db.Integer, db.ForeignKey('usuarios.id'))
    fecha_modificacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    modificado_por = db.relationship('Usuario', backref='cambios_config')
