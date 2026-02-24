"""

Modelos - Requisiciones y Flujo de Aprobación

Almacén PINFRA v2.0

"""

from src.models.base import BaseModel, db

from datetime import datetime


class Requisicion(BaseModel):
    """Modelo de Requisición"""

    __tablename__ = "requisiciones"

    __table_args__ = (
        db.Index("idx_requisicion_numero", "numero"),
        db.Index("idx_requisicion_estado", "estado"),
        db.Index("idx_requisicion_fecha", "fecha_solicitud"),
    )

    numero = db.Column(db.String(50), unique=True, nullable=False)  # REQ/AAMMDD-NNN

    solicitante_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)

    supervisor_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"))

    coordinador_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"))

    almacen_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"))

    semana = db.Column(db.Integer)  # Semana del año (1-52)

    turno_id = db.Column(db.Integer, db.ForeignKey("turnos.id"))

    area_id = db.Column(db.Integer, db.ForeignKey("areas.id"))

    ubicacion_destino = db.Column(db.String(255))

    destino = db.Column(db.String(255))  # Destino único para toda la requisición

    fecha_solicitud = db.Column(db.DateTime, default=datetime.utcnow)

    fecha_aprobacion = db.Column(db.DateTime)

    fecha_entrega = db.Column(db.DateTime)

    estado = db.Column(
        db.String(20), default="Borrador"
    )  # Borrador, Pendiente, Validada, Aprobada, Entregada, Completada, Rechazada

    tipo_entrega = db.Column(db.String(20), default="Total")  # Total, Parcial

    razon_rechazo = db.Column(db.Text)

    observaciones = db.Column(db.Text)  # Campo para observaciones generales

    # Relaciones

    solicitante = db.relationship(
        "Usuario", foreign_keys=[solicitante_id], backref="requisiciones_solicitadas"
    )

    supervisor = db.relationship(
        "Usuario", foreign_keys=[supervisor_id], backref="requisiciones_validadas"
    )

    coordinador = db.relationship(
        "Usuario", foreign_keys=[coordinador_id], backref="requisiciones_aprobadas"
    )

    almacen = db.relationship(
        "Usuario", foreign_keys=[almacen_id], backref="requisiciones_preparadas"
    )

    turno = db.relationship("Turno", backref="requisiciones")

    area = db.relationship("Area", backref="requisiciones")

    detalles = db.relationship(
        "RequisicionDetalle", backref="requisicion", cascade="all, delete-orphan"
    )

    estados_historial = db.relationship(
        "RequisicionEstado", backref="requisicion", cascade="all, delete-orphan"
    )


class RequisicionDetalle(BaseModel):
    """Modelo de Detalle de Requisición"""

    __tablename__ = "requisiciones_detalle"

    requisicion_id = db.Column(
        db.Integer, db.ForeignKey("requisiciones.id"), nullable=False
    )

    producto_id = db.Column(db.Integer, db.ForeignKey("productos.id"), nullable=False)

    cantidad_solicitada = db.Column(db.Numeric(10, 2), nullable=False)

    cantidad_entregada = db.Column(db.Numeric(10, 2), default=0)

    lotes_utilizados = db.Column(db.Text)  # JSON con lotes aplicados (PEPS)

    observaciones = db.Column(db.Text)

    # Relaciones

    producto = db.relationship("Producto", backref="requisiciones_detalles")


class RequisicionEstado(BaseModel):
    """Modelo de Historial de Estados de Requisición"""

    __tablename__ = "requisiciones_estados"

    requisicion_id = db.Column(
        db.Integer, db.ForeignKey("requisiciones.id"), nullable=False
    )

    estado_anterior = db.Column(db.String(20))

    estado_nuevo = db.Column(db.String(20), nullable=False)

    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"))

    comentarios = db.Column(db.Text)


class RequisicionDetalleLote(BaseModel):
    """
    Modelo que registra el CONSUMO FIFO de lotes en requisiciones.

    Cuando una requisición se marca como Entregada, se registra aquí
    exactamente qué cantidad de cada lote se consumió y en qué orden (FIFO).

    Esta tabla es CRÍTICA para trazabilidad y auditoría del inventario.
    """

    __tablename__ = "requisiciones_detalle_lotes"

    __table_args__ = (
        db.Index("idx_requisicion_detalle_lote", "requisicion_id", "lote_id"),
        db.Index("idx_lote_consumo", "lote_id", "orden_consumo"),
    )

    # Link a requisición
    requisicion_id = db.Column(
        db.Integer, db.ForeignKey("requisiciones.id"), nullable=False
    )
    requisicion_detalle_id = db.Column(
        db.Integer, db.ForeignKey("requisiciones_detalle.id"), nullable=False
    )

    producto_id = db.Column(db.Integer, db.ForeignKey("productos.id"), nullable=False)

    # ⭐ CRÍTICO: Qué lote específico se consumió
    lote_id = db.Column(db.Integer, db.ForeignKey("lotes.id"), nullable=False)

    # Cantidad consumida de este lote específico
    cantidad_consumida = db.Column(db.Numeric(10, 2), nullable=False)

    # Costo unitario del lote (congelado en el momento del consumo)
    costo_unitario = db.Column(db.Numeric(10, 2), nullable=False)

    # Costo total = cantidad_consumida × costo_unitario
    costo_total = db.Column(db.Numeric(12, 2), nullable=False)

    # Orden en que se consumieron (1=primero, 2=segundo, etc)
    orden_consumo = db.Column(db.Integer, nullable=False)

    # Fecha cuando se registró el consumo
    fecha_consumo = db.Column(db.DateTime(), default=datetime.utcnow, nullable=False)

    # Relaciones
    requisicion = db.relationship("Requisicion", backref="lotes_consumidos")
    requisicion_detalle = db.relationship(
        "RequisicionDetalle", backref="lotes_consumidos_detalle"
    )
    lote = db.relationship("Lote", backref="consumos_en_requisiciones")


class Entrega(BaseModel):
    """Modelo de Entrega/Confirmación de Requisición"""

    __tablename__ = "entregas"

    requisicion_id = db.Column(
        db.Integer, db.ForeignKey("requisiciones.id"), nullable=False
    )

    fecha_entrega = db.Column(db.DateTime, default=datetime.utcnow)

    entregado_por_id = db.Column(
        db.Integer, db.ForeignKey("usuarios.id"), nullable=False
    )

    recibido_por_id = db.Column(
        db.Integer, db.ForeignKey("usuarios.id"), nullable=False
    )

    tipo_entrega = db.Column(db.String(20))  # Total, Parcial

    observaciones = db.Column(db.Text)

    firma_entrega = db.Column(db.LargeBinary)  # firma digital

    # Relaciones

    requisicion = db.relationship("Requisicion", backref="entregas")

    entregado_por = db.relationship(
        "Usuario", foreign_keys=[entregado_por_id], backref="entregas_realizadas"
    )

    recibido_por = db.relationship(
        "Usuario", foreign_keys=[recibido_por_id], backref="entregas_recibidas"
    )
