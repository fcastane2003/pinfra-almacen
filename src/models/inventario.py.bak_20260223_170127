"""
Modelos de inventario para el sistema de almacén PINFRA
"""

from src.models.base import db, BaseModel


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
    nombre = db.Column(db.String(50), unique=True, nullable=False)
    productos = db.relationship("Producto", backref="unidad", lazy=True)


class Producto(db.Model, BaseModel):
    __tablename__ = "productos"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(200), nullable=False)
    codigo = db.Column(db.String(50), unique=True, nullable=False)
    cantidad_actual = db.Column(db.Float, default=0)
    precio_unitario = db.Column(db.Float, default=0)
    stock_minimo = db.Column(db.Float, default=0)
    marca_id = db.Column(db.Integer, db.ForeignKey("marcas.id"))
    categoria_id = db.Column(db.Integer, db.ForeignKey("categorias_producto.id"))
    unidad_id = db.Column(db.Integer, db.ForeignKey("unidades_medida.id"))
    area_id = db.Column(db.Integer, db.ForeignKey("areas.id"))
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"))
    ubicaciones = db.relationship("Ubicacion", backref="producto", lazy=True)
    lotes = db.relationship("Lote", backref="producto", lazy=True)
    movimientos = db.relationship("MovimientoInventario", backref="producto", lazy=True)


class Ubicacion(db.Model, BaseModel):
    __tablename__ = "ubicaciones"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    producto_id = db.Column(db.Integer, db.ForeignKey("productos.id"))


class Lote(db.Model, BaseModel):
    __tablename__ = "lotes"
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(50), nullable=False)
    producto_id = db.Column(db.Integer, db.ForeignKey("productos.id"))
    cantidad = db.Column(db.Float, default=0)


class MovimientoInventario(db.Model, BaseModel):
    __tablename__ = "movimientos_inventario"
    id = db.Column(db.Integer, primary_key=True)
    producto_id = db.Column(db.Integer, db.ForeignKey("productos.id"))
    cantidad = db.Column(db.Float, nullable=False)
    tipo = db.Column(db.String(50), nullable=False)  # entrada, salida, ajuste, etc.
    creado_en = db.Column(db.DateTime)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"))


class PoliticasInventario(db.Model, BaseModel):
    __tablename__ = "politicas_inventario"
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    descripcion = db.Column(db.Text)
    stock_minimo_global = db.Column(db.Numeric(10, 2))
    stock_maximo_global = db.Column(db.Numeric(10, 2))
    punto_reorden_global = db.Column(db.Numeric(10, 2))
    alerta_stock_bajo = db.Column(db.Boolean)
    alerta_stock_exceso = db.Column(db.Boolean)
    alerta_vencimiento = db.Column(db.Boolean)
    dias_anticipacion_vencimiento = db.Column(db.Integer)
    politica_rotacion = db.Column(db.String(20))
    permitir_stock_negativo = db.Column(db.Boolean)
    activo = db.Column(db.Boolean)
    creado_en = db.Column(db.DateTime)
    actualizado_en = db.Column(db.DateTime)
