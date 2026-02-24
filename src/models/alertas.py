"""
Modelo de Alertas y Recomendaciones
Almacén PINFRA v2.0
"""

from src.models import db
from datetime import datetime


class Alerta(db.Model):
    """Modelo para alertas y recomendaciones del sistema"""

    __tablename__ = "alertas"

    id = db.Column(db.Integer, primary_key=True)
    tipo = db.Column(
        db.String(50)
    )  # 'stock_bajo', 'demanda_alta', 'recomendacion', 'aviso'
    titulo = db.Column(db.String(255))
    descripcion = db.Column(db.Text)
    prioridad = db.Column(db.String(20))  # 'baja', 'media', 'alta', 'critica'
    estado = db.Column(
        db.String(20), default="activa"
    )  # 'activa', 'resuelta', 'ignorada'
    producto_id = db.Column(db.Integer, db.ForeignKey("productos.id"), nullable=True)
    datos_adicionales = db.Column(db.JSON)  # Para almacenar datos contextuales
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    fecha_resolucion = db.Column(db.DateTime, nullable=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=True)

    # Relaciones
    producto = db.relationship("Producto", backref="alertas")
    usuario = db.relationship("Usuario", backref="alertas_resueltas")

    def __repr__(self):
        return f"<Alerta {self.id}: {self.titulo}>"

    def to_dict(self):
        return {
            "id": self.id,
            "tipo": self.tipo,
            "titulo": self.titulo,
            "descripcion": self.descripcion,
            "prioridad": self.prioridad,
            "estado": self.estado,
            "producto_id": self.producto_id,
            "datos_adicionales": self.datos_adicionales,
            "fecha_creacion": (
                self.fecha_creacion.isoformat() if self.fecha_creacion else None
            ),
            "fecha_resolucion": (
                self.fecha_resolucion.isoformat() if self.fecha_resolucion else None
            ),
            "usuario_id": self.usuario_id,
        }


class PrediccionDemanda(db.Model):
    """Modelo para predicción de demanda"""

    __tablename__ = "prediccion_demanda"

    id = db.Column(db.Integer, primary_key=True)
    producto_id = db.Column(db.Integer, db.ForeignKey("productos.id"), nullable=False)
    demanda_predicha = db.Column(
        db.Integer
    )  # Cantidad estimada para próximas 4 semanas
    confianza = db.Column(db.Float)  # % de confianza (0-100)
    tendencia = db.Column(db.String(20))  # 'aumentando', 'estable', 'disminuyendo'
    fecha_calculo = db.Column(db.DateTime, default=datetime.utcnow)
    periodo_inicio = db.Column(db.Date)
    periodo_fin = db.Column(db.Date)

    # Relación
    producto = db.relationship("Producto", backref="predicciones_demanda")

    def __repr__(self):
        return f"<PrediccionDemanda {self.producto_id}: {self.demanda_predicha}>"

    def to_dict(self):
        return {
            "id": self.id,
            "producto_id": self.producto_id,
            "demanda_predicha": self.demanda_predicha,
            "confianza": self.confianza,
            "tendencia": self.tendencia,
            "fecha_calculo": (
                self.fecha_calculo.isoformat() if self.fecha_calculo else None
            ),
            "periodo_inicio": (
                self.periodo_inicio.isoformat() if self.periodo_inicio else None
            ),
            "periodo_fin": self.periodo_fin.isoformat() if self.periodo_fin else None,
        }
