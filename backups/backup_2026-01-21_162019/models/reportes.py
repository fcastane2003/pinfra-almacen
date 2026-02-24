"""
Modelos - Reportes de Valuación de Inventario (PEPS, LIFO, Promedio)

Almacén PINFRA v2.0
"""

from src.models.base import BaseModel, db
from datetime import datetime


class ReporteValuacionInventario(BaseModel):
    """Reporte de valuación de inventario con tres métodos"""

    __tablename__ = "reportes_valuacion_inventario"

    __table_args__ = (
        db.Index("idx_reporte_producto_fecha", "producto_id", "fecha_reporte"),
        db.Index("idx_reporte_fecha", "fecha_reporte"),
    )

    # Referencias
    producto_id = db.Column(db.Integer, db.ForeignKey("productos.id"), nullable=False)

    # Datos PEPS (FIFO)
    valor_peps = db.Column(db.Numeric(12, 2), default=0)  # Total valuación PEPS
    cantidad_peps = db.Column(db.Numeric(10, 2), default=0)  # Cantidad según PEPS
    costo_promedio_peps = db.Column(db.Numeric(10, 2), default=0)  # Costo promedio PEPS

    # Datos LIFO (UEPS - Últimas Entradas Primeras Salidas)
    valor_lifo = db.Column(db.Numeric(12, 2), default=0)  # Total valuación LIFO
    cantidad_lifo = db.Column(db.Numeric(10, 2), default=0)  # Cantidad según LIFO
    costo_promedio_lifo = db.Column(db.Numeric(10, 2), default=0)  # Costo promedio LIFO

    # Datos Promedio Ponderado
    valor_promedio = db.Column(db.Numeric(12, 2), default=0)  # Total valuación Promedio
    cantidad_promedio = db.Column(
        db.Numeric(10, 2), default=0
    )  # Cantidad según Promedio
    costo_promedio_ponderado = db.Column(db.Numeric(10, 2), default=0)  # Costo promedio

    # Metadata
    fecha_reporte = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    periodo = db.Column(db.String(10))  # "2026-01" para enero 2026

    # Diferencias para análisis
    diferencia_peps_lifo = db.Column(db.Numeric(12, 2), default=0)  # PEPS - LIFO
    diferencia_peps_promedio = db.Column(
        db.Numeric(12, 2), default=0
    )  # PEPS - Promedio

    # Relaciones
    producto = db.relationship("Producto", backref="reportes_valuacion")

    def to_dict(self):
        data = super().to_dict()
        data.update(
            {
                "producto_id": self.producto_id,
                "producto_sku": self.producto.sku if self.producto else None,
                "producto_nombre": self.producto.nombre if self.producto else None,
                "valor_peps": float(self.valor_peps),
                "cantidad_peps": float(self.cantidad_peps),
                "costo_promedio_peps": float(self.costo_promedio_peps),
                "valor_lifo": float(self.valor_lifo),
                "cantidad_lifo": float(self.cantidad_lifo),
                "costo_promedio_lifo": float(self.costo_promedio_lifo),
                "valor_promedio": float(self.valor_promedio),
                "cantidad_promedio": float(self.cantidad_promedio),
                "costo_promedio_ponderado": float(self.costo_promedio_ponderado),
                "diferencia_peps_lifo": float(self.diferencia_peps_lifo),
                "diferencia_peps_promedio": float(self.diferencia_peps_promedio),
                "fecha_reporte": self.fecha_reporte.isoformat(),
                "periodo": self.periodo,
            }
        )
        return data


class HistorialConsumoLote(BaseModel):
    """Historial detallado de cada consumo de lote"""

    __tablename__ = "historial_consumo_lotes"

    __table_args__ = (
        db.Index("idx_historial_lote_fecha", "lote_id", "fecha_consumo"),
        db.Index("idx_historial_producto", "producto_id"),
        db.Index("idx_historial_requisicion", "requisicion_id"),
    )

    # Referencias
    lote_id = db.Column(db.Integer, db.ForeignKey("lotes.id"), nullable=False)
    producto_id = db.Column(db.Integer, db.ForeignKey("productos.id"), nullable=False)
    requisicion_id = db.Column(
        db.Integer, db.ForeignKey("requisiciones.id"), nullable=False
    )
    requisicion_detalle_id = db.Column(
        db.Integer, db.ForeignKey("requisiciones_detalle.id")
    )

    # Datos del consumo
    cantidad_consumida = db.Column(db.Numeric(10, 2), nullable=False)
    costo_unitario_en_consumo = db.Column(
        db.Numeric(10, 2), nullable=False
    )  # Costo del lote en ese momento
    costo_total_consumo = db.Column(db.Numeric(12, 2), nullable=False)

    # Orden FIFO
    orden_fifo = db.Column(db.Integer, nullable=False)  # 1=primer lote, 2=segundo, etc.

    # Información del lote al momento del consumo
    nombre_lote_snapshot = db.Column(db.String(100))  # "OC-859 - Fac-AB13267"
    fecha_entrada_lote = db.Column(db.Date)  # Cuando entró el lote

    # Información del usuario que entregó la requisición
    entregado_por_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"))

    # Metadata
    fecha_consumo = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    observaciones = db.Column(db.Text)

    # Relaciones
    lote = db.relationship("Lote", backref="historial_consumos")
    producto = db.relationship("Producto", backref="historial_consumos")
    requisicion = db.relationship("Requisicion", backref="historial_consumo_lotes")
    requisicion_detalle = db.relationship(
        "RequisicionDetalle", backref="historial_consumo"
    )
    entregado_por = db.relationship("Usuario", backref="consumos_entregados")

    def to_dict(self):
        data = super().to_dict()
        data.update(
            {
                "lote_id": self.lote_id,
                "producto_id": self.producto_id,
                "requisicion_id": self.requisicion_id,
                "cantidad_consumida": float(self.cantidad_consumida),
                "costo_unitario_en_consumo": float(self.costo_unitario_en_consumo),
                "costo_total_consumo": float(self.costo_total_consumo),
                "orden_fifo": self.orden_fifo,
                "nombre_lote_snapshot": self.nombre_lote_snapshot,
                "fecha_entrada_lote": (
                    self.fecha_entrada_lote.isoformat()
                    if self.fecha_entrada_lote
                    else None
                ),
                "fecha_consumo": self.fecha_consumo.isoformat(),
                "observaciones": self.observaciones,
            }
        )
        return data


class AlertaInventario(BaseModel):
    """Alertas de inventario (stock bajo, vencimiento próximo, etc.)"""

    __tablename__ = "alertas_inventario"

    __table_args__ = (
        db.Index("idx_alerta_producto_tipo", "producto_id", "tipo_alerta"),
        db.Index("idx_alerta_fecha", "fecha_alerta"),
        db.Index("idx_alerta_activa", "activa"),
    )

    # Referencias
    producto_id = db.Column(db.Integer, db.ForeignKey("productos.id"), nullable=False)
    lote_id = db.Column(
        db.Integer, db.ForeignKey("lotes.id")
    )  # Opcional, para alertas de lote específico

    # Tipo de alerta
    tipo_alerta = db.Column(
        db.String(50), nullable=False
    )  # "stock_bajo", "vencimiento_proximo", "stock_agotado"

    # Descripción
    titulo = db.Column(db.String(200), nullable=False)
    descripcion = db.Column(db.Text)

    # Valores críticos
    stock_actual = db.Column(db.Numeric(10, 2))  # Stock actual al momento de la alerta
    stock_minimo_requerido = db.Column(db.Numeric(10, 2))  # Umbral de alerta

    # Vencimiento
    fecha_vencimiento = db.Column(db.Date)  # Si aplica
    dias_para_vencer = db.Column(db.Integer)  # Días restantes

    # Control
    severity = db.Column(
        db.String(10), default="MEDIA"
    )  # "BAJA", "MEDIA", "ALTA", "CRÍTICA"
    activa = db.Column(db.Boolean, default=True)
    resuelta_en = db.Column(db.DateTime)  # Cuando se resolvió la alerta
    resuelto_por_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"))

    # Metadata
    fecha_alerta = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)

    # Relaciones
    producto = db.relationship("Producto", backref="alertas_stock")
    lote = db.relationship("Lote", backref="alertas_stock")
    resuelto_por = db.relationship("Usuario", backref="alertas_stock_resueltas")

    def to_dict(self):
        data = super().to_dict()
        data.update(
            {
                "producto_id": self.producto_id,
                "lote_id": self.lote_id,
                "tipo_alerta": self.tipo_alerta,
                "titulo": self.titulo,
                "descripcion": self.descripcion,
                "stock_actual": float(self.stock_actual) if self.stock_actual else None,
                "stock_minimo_requerido": (
                    float(self.stock_minimo_requerido)
                    if self.stock_minimo_requerido
                    else None
                ),
                "severity": self.severity,
                "activa": self.activa,
                "fecha_alerta": self.fecha_alerta.isoformat(),
                "fecha_vencimiento": (
                    self.fecha_vencimiento.isoformat()
                    if self.fecha_vencimiento
                    else None
                ),
                "dias_para_vencer": self.dias_para_vencer,
            }
        )
        return data


class ConfiguracionAlerta(BaseModel):
    """Configuración de umbrales de alertas por producto"""

    __tablename__ = "configuracion_alertas"

    # Referencias
    producto_id = db.Column(
        db.Integer, db.ForeignKey("productos.id"), nullable=False, unique=True
    )

    # Umbrales
    stock_minimo_alerta = db.Column(
        db.Numeric(10, 2), default=0
    )  # Stock mínimo para alertar
    stock_critico = db.Column(
        db.Numeric(10, 2), default=0
    )  # Stock crítico (alerta CRÍTICA)

    # Vencimiento
    dias_anticipacion_vencimiento = db.Column(
        db.Integer, default=30
    )  # Alertar X días antes del vencimiento

    # Control
    alertas_habilitadas = db.Column(db.Boolean, default=True)
    activa = db.Column(db.Boolean, default=True)

    # Relaciones
    producto = db.relationship(
        "Producto", backref="configuracion_alerta", uselist=False
    )

    def to_dict(self):
        data = super().to_dict()
        data.update(
            {
                "producto_id": self.producto_id,
                "stock_minimo_alerta": float(self.stock_minimo_alerta),
                "stock_critico": float(self.stock_critico),
                "dias_anticipacion_vencimiento": self.dias_anticipacion_vencimiento,
                "alertas_habilitadas": self.alertas_habilitadas,
            }
        )
        return data
