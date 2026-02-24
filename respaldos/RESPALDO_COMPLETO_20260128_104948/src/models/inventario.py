"""

Modelos - Inventario (Productos, Lotes, Movimientos)

Almacén PINFRA v2.0

"""

from src.models.base import BaseModel, db

from datetime import datetime


class Marca(BaseModel):
    """Modelo de Marca de Productos"""

    __tablename__ = "marcas"

    nombre = db.Column(db.String(100), unique=True, nullable=False)

    descripcion = db.Column(db.Text)

    activo = db.Column(db.Boolean, default=True)


class CategoriaProducto(BaseModel):
    """Modelo de Categoría de Productos"""

    __tablename__ = "categorias_productos"

    nombre = db.Column(db.String(100), unique=True, nullable=False)

    descripcion = db.Column(db.Text)

    activo = db.Column(db.Boolean, default=True)


class UnidadMedida(BaseModel):
    """Modelo de Unidad de Medida"""

    __tablename__ = "unidades_medida"

    codigo = db.Column(db.String(10), unique=True, nullable=False)  # Lt, Pza, Kg

    nombre = db.Column(db.String(50), nullable=False)

    descripcion = db.Column(db.Text)

    activo = db.Column(db.Boolean, default=True)


class Producto(BaseModel):
    """Modelo de Producto"""

    __tablename__ = "productos"

    __table_args__ = (
        db.Index("idx_producto_sku", "sku"),
        db.Index("idx_producto_nombre", "nombre"),
        db.Index("idx_producto_categoria", "categoria_id"),
    )

    sku = db.Column(db.String(20), unique=True, nullable=False)

    nombre = db.Column(db.String(200), nullable=False)

    descripcion = db.Column(db.Text)

    marca_id = db.Column(db.Integer, db.ForeignKey("marcas.id"))

    categoria_id = db.Column(db.Integer, db.ForeignKey("categorias_productos.id"))

    unidad_medida_id = db.Column(db.Integer, db.ForeignKey("unidades_medida.id"))

    stock_actual = db.Column(db.Numeric(10, 2), default=0)

    stock_minimo = db.Column(db.Numeric(10, 2), default=0)

    stock_maximo = db.Column(db.Numeric(10, 2), default=0)

    costo_promedio = db.Column(db.Numeric(10, 2), default=0)

    costo_unitario = db.Column(db.Numeric(10, 2), default=0)

    activo = db.Column(db.Boolean, default=True)

    # Relaciones

    marca = db.relationship("Marca", backref="productos")

    categoria = db.relationship("CategoriaProducto", backref="productos")

    unidad_medida = db.relationship("UnidadMedida", backref="productos")

    lotes = db.relationship("Lote", backref="producto", cascade="all, delete-orphan")

    def to_dict(self):

        data = super().to_dict()

        data.update(
            {
                "sku": self.sku,
                "nombre": self.nombre,
                "descripcion": self.descripcion,
                "marca": self.marca.nombre if self.marca else None,
                "categoria": self.categoria.nombre if self.categoria else None,
                "unidad_medida": (
                    self.unidad_medida.codigo if self.unidad_medida else "Un"
                ),
                "unidad_medida_nombre": (
                    self.unidad_medida.nombre if self.unidad_medida else "Unidad"
                ),
                "stock_actual": float(self.stock_actual),
                "stock_minimo": float(self.stock_minimo),
                "stock_maximo": float(self.stock_maximo),
                "costo_promedio": float(self.costo_promedio),
                "activo": self.activo,
            }
        )

        return data


class Ubicacion(BaseModel):
    """Modelo de Ubicación Física en Almacén"""

    __tablename__ = "ubicaciones"

    codigo = db.Column(db.String(50), unique=True, nullable=False)  # ALAC-01-A-01

    nombre = db.Column(db.String(100), nullable=False)

    zona = db.Column(db.String(50))  # Zona A, B, C

    fila = db.Column(db.Integer)

    columna = db.Column(db.Integer)

    capacidad_volumen = db.Column(db.Numeric(10, 2))

    capacidad_peso = db.Column(db.Numeric(10, 2))

    activa = db.Column(db.Boolean, default=True)


class Lote(BaseModel):
    """Modelo de Lote (PEPS/FIFO)"""

    __tablename__ = "lotes"

    codigo_lote = db.Column(
        db.String(50), unique=True, nullable=False
    )  # OC-Inicial - Fac-Inicial, OC-859 - Fac-AB13267, etc

    producto_id = db.Column(db.Integer, db.ForeignKey("productos.id"), nullable=False)

    cantidad_inicial = db.Column(db.Numeric(10, 2), nullable=False)

    cantidad_disponible = db.Column(db.Numeric(10, 2), nullable=False)

    costo_unitario = db.Column(db.Numeric(10, 2), nullable=False)

    fecha_entrada = db.Column(db.Date, nullable=False)  # CRÍTICA para ordenamiento FIFO

    fecha_vencimiento = db.Column(db.Date)

    origen = db.Column(db.String(20))  # factura, ajuste, inicial

    referencia_id = db.Column(db.Integer)  # ID de factura u orden

    # ⭐ NUEVOS CAMPOS: Referencias directas a documentos origen
    orden_compra_id = db.Column(db.Integer, db.ForeignKey("ordenes_compra.id"))
    factura_id = db.Column(db.Integer, db.ForeignKey("facturas.id"))
    numero_oc = db.Column(db.String(50))  # Ej: "859"
    numero_factura = db.Column(db.String(50))  # Ej: "AB13267"

    ubicacion_id = db.Column(db.Integer, db.ForeignKey("ubicaciones.id"))

    creado_por_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"))

    observaciones = db.Column(db.Text)

    # Campos de Salida (Para Trazabilidad PEPS)
    fecha_salida = db.Column(db.DateTime)  # Cuándo salió completamente del almacén
    ubicacion_salida = db.Column(
        db.String(255)
    )  # De dónde fue tomado (referencia al lugar físico)

    # Relaciones
    # NOTA: No duplicar backref "producto" - está definido en Producto.lotes
    ubicacion = db.relationship("Ubicacion", backref="lotes")
    creado_por = db.relationship("Usuario", backref="lotes_creados")
    orden_compra = db.relationship("OrdenCompra", backref="lotes")
    factura = db.relationship("Factura", backref="lotes")


class MovimientoInventario(BaseModel):
    """Modelo de Movimiento de Inventario (Kardex)"""

    __tablename__ = "movimientos_inventario"

    tipo = db.Column(db.String(20), nullable=False)  # ENTRADA, SALIDA, AJUSTE

    producto_id = db.Column(db.Integer, db.ForeignKey("productos.id"), nullable=False)

    lote_id = db.Column(db.Integer, db.ForeignKey("lotes.id"))

    cantidad = db.Column(db.Numeric(10, 2), nullable=False)

    costo_unitario = db.Column(db.Numeric(10, 2))

    referencia_tipo = db.Column(db.String(50))  # factura, requisicion, ajuste

    referencia_id = db.Column(db.Integer)

    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False)

    usuario_recepcion_id = db.Column(
        db.Integer, db.ForeignKey("usuarios.id")
    )  # Quién recibió (para salidas)

    observaciones = db.Column(db.Text)

    fecha = db.Column(db.DateTime, default=datetime.utcnow)

    fecha_recepcion = db.Column(db.DateTime)  # Fecha de confirmación de recepción

    # Relaciones

    producto = db.relationship("Producto", backref="movimientos")

    lote = db.relationship("Lote", backref="movimientos")

    usuario = db.relationship(
        "Usuario", backref="movimientos", foreign_keys=[usuario_id]
    )  # Quién entregó

    usuario_recepcion = db.relationship(
        "Usuario", backref="movimientos_recibidos", foreign_keys=[usuario_recepcion_id]
    )  # Quién recibió


class PoliticasInventario(BaseModel):
    """Modelo de Políticas de Inventario"""

    __tablename__ = "politicas_inventario"

    nombre = db.Column(db.String(100), unique=True, nullable=False)

    descripcion = db.Column(db.Text)

    # Configuraciones de stock

    stock_minimo_global = db.Column(db.Numeric(10, 2), default=5)

    stock_maximo_global = db.Column(db.Numeric(10, 2), default=100)

    punto_reorden_global = db.Column(db.Numeric(10, 2), default=10)

    # Alertas

    alerta_stock_bajo = db.Column(db.Boolean, default=True)

    alerta_stock_exceso = db.Column(db.Boolean, default=True)

    alerta_vencimiento = db.Column(db.Boolean, default=True)

    dias_anticipacion_vencimiento = db.Column(db.Integer, default=30)

    # Políticas de rotación

    politica_rotacion = db.Column(db.String(20), default="PEPS")  # PEPS, UEPS, Promedio

    permitir_stock_negativo = db.Column(db.Boolean, default=False)

    activo = db.Column(db.Boolean, default=True)

    def to_dict(self):

        data = super().to_dict()

        data.update(
            {
                "nombre": self.nombre,
                "descripcion": self.descripcion,
                "stock_minimo_global": float(self.stock_minimo_global),
                "stock_maximo_global": float(self.stock_maximo_global),
                "punto_reorden_global": float(self.punto_reorden_global),
                "alerta_stock_bajo": self.alerta_stock_bajo,
                "alerta_stock_exceso": self.alerta_stock_exceso,
                "alerta_vencimiento": self.alerta_vencimiento,
                "dias_anticipacion_vencimiento": self.dias_anticipacion_vencimiento,
                "politica_rotacion": self.politica_rotacion,
                "permitir_stock_negativo": self.permitir_stock_negativo,
                "activo": self.activo,
            }
        )

        return data
