"""
Modelos de inventario para el sistema de almacén PINFRA
"""

from src.models.base import db, BaseModel
from sqlalchemy.ext.hybrid import hybrid_property
import warnings


class Marca(db.Model, BaseModel):
    __tablename__ = "marcas"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), unique=True, nullable=False)
    productos = db.relationship("Producto", backref="marca", lazy=True)


class CategoriaProducto(db.Model, BaseModel):
    __tablename__ = "categorias_producto"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), unique=True, nullable=False)
    productos = db.relationship("Producto", backref="categoria", lazy=True)


class UnidadMedida(db.Model, BaseModel):
    __tablename__ = "unidades_medida"
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(10), unique=True, nullable=False)
    nombre = db.Column(db.String(50), unique=True, nullable=False)
    descripcion = db.Column(db.Text, nullable=True)
    activo = db.Column(db.Boolean, default=True)
    creado_en = db.Column(db.DateTime)
    actualizado_en = db.Column(db.DateTime)
    productos = db.relationship("Producto", backref="unidad", lazy=True)


class Producto(db.Model, BaseModel):
    __tablename__ = "productos"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(200), nullable=False)
    cantidad_actual = db.Column("stock_actual", db.Float, default=0)
    sku = db.Column(db.String(50), unique=True, nullable=True)
    descripcion = db.Column(db.Text, nullable=True)
    # Normalizar: usar `costo_unitario` como nombre canónico (coincide con la columna)
    costo_unitario = db.Column("costo_unitario", db.Float, default=0)
    stock_minimo = db.Column(db.Float, default=0)
    stock_maximo = db.Column(db.Float, default=0)
    costo_promedio = db.Column("costo_promedio", db.Float, default=0)
    activo = db.Column(db.Boolean, default=True)
    creado_en = db.Column(db.DateTime)
    actualizado_en = db.Column(db.DateTime)
    marca_id = db.Column(db.Integer, db.ForeignKey("marcas.id"))
    categoria_id = db.Column(db.Integer, db.ForeignKey("categorias_producto.id"))
    unidad_id = db.Column(
        "unidad_medida_id", db.Integer, db.ForeignKey("unidades_medida.id")
    )
    # columnas area_id y usuario_id no presentes en la BD de respaldo
    ubicaciones = db.relationship("Ubicacion", backref="producto", lazy=True)
    lotes = db.relationship("Lote", backref="producto", lazy=True)
    movimientos = db.relationship("MovimientoInventario", backref="producto", lazy=True)

    @hybrid_property
    def stock_actual(self):
        return self.cantidad_actual

    @stock_actual.expression
    def stock_actual(cls):
        return cls.cantidad_actual

    @hybrid_property
    def codigo(self):
        # Compatibilidad con código antiguo que usa 'codigo'
        return self.sku

    @codigo.expression
    def codigo(cls):
        return cls.sku

    @property
    def unidad_medida(self):
        # alias para compatibilidad con código que espera 'unidad_medida'
        return self.unidad

    # Compatibilidad: exponer `costo_unitario` como alias para `precio_unitario`
    # Compatibilidad: `precio_unitario` era el nombre usado en código antiguo.
    # Exponerlo como alias con advertencia deprecatoria hacia `costo_unitario`.
    @property
    def precio_unitario(self):
        warnings.warn(
            "`precio_unitario` está deprecado; use `costo_unitario`.",
            DeprecationWarning,
        )
        return self.costo_unitario

    @precio_unitario.setter
    def precio_unitario(self, value):
        warnings.warn(
            "`precio_unitario` está deprecado; use `costo_unitario`.",
            DeprecationWarning,
        )
        self.costo_unitario = value


class Ubicacion(db.Model, BaseModel):
    __tablename__ = "ubicaciones"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    producto_id = db.Column(db.Integer, db.ForeignKey("productos.id"))


class Lote(db.Model, BaseModel):
    __tablename__ = "lotes"
    id = db.Column(db.Integer, primary_key=True)
    # Normalización: usar nombres canónicos que reflejan las columnas reales
    codigo_lote = db.Column("codigo_lote", db.String(50), nullable=False)
    producto_id = db.Column(db.Integer, db.ForeignKey("productos.id"))
    cantidad_disponible = db.Column("cantidad_disponible", db.Float, default=0)

    # Compatibilidad: exponer `codigo` y `cantidad` como alias deprecados
    @property
    def codigo(self):
        warnings.warn(
            "`Lote.codigo` está deprecado; use `codigo_lote`.", DeprecationWarning
        )
        return self.codigo_lote

    @codigo.setter
    def codigo(self, value):
        warnings.warn(
            "`Lote.codigo` está deprecado; use `codigo_lote`.", DeprecationWarning
        )
        self.codigo_lote = value

    @property
    def cantidad(self):
        warnings.warn(
            "`Lote.cantidad` está deprecado; use `cantidad_disponible`.",
            DeprecationWarning,
        )
        return self.cantidad_disponible

    @cantidad.setter
    def cantidad(self, value):
        warnings.warn(
            "`Lote.cantidad` está deprecado; use `cantidad_disponible`.",
            DeprecationWarning,
        )
        self.cantidad_disponible = value


class MovimientoInventario(db.Model, BaseModel):
    __tablename__ = "movimientos_inventario"
    id = db.Column(db.Integer, primary_key=True)
    producto_id = db.Column(db.Integer, db.ForeignKey("productos.id"))
    cantidad = db.Column(db.Float, nullable=False)
    tipo = db.Column(db.String(50), nullable=False)  # entrada, salida, ajuste, etc.
    creado_en = db.Column(db.DateTime)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"))


class PoliticasInventario(db.Model, BaseModel):
    """Modelo de Políticas de Inventario"""

    __tablename__ = "politicas_inventario"

    id = db.Column(db.Integer, primary_key=True)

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
