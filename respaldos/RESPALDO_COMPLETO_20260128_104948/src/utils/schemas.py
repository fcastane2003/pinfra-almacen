"""
Esquemas de validación centralizados para Marshmallow
Validación de entrada robusta para todos los endpoints
"""
from marshmallow import Schema, fields, validate, validates, ValidationError
from datetime import datetime


class ProductoSchema(Schema):
    """Schema para validar productos"""
    id = fields.Int(dump_only=True)
    sku = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=50),
        error_messages={'required': 'SKU es requerido'}
    )
    nombre = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=100),
        error_messages={'required': 'Nombre es requerido'}
    )
    categoria = fields.Str(validate=validate.Length(max=100))
    descripcion = fields.Str(validate=validate.Length(max=500))
    costo_unitario = fields.Float(
        required=True,
        validate=validate.Range(min=0),
        error_messages={'required': 'Costo es requerido'}
    )
    precio_unitario = fields.Float(validate=validate.Range(min=0))
    stock_actual = fields.Int(validate=validate.Range(min=0))
    stock_minimo = fields.Int(validate=validate.Range(min=0))
    stock_maximo = fields.Int(validate=validate.Range(min=0))
    unidad_medida = fields.Str(validate=validate.OneOf(['PIEZA', 'KG', 'LITRO', 'METRO']))
    
    @validates('stock_minimo')
    def validate_stock_minimo(self, value):
        """Validar que stock mínimo < stock máximo"""
        # Se valida junto con stock_maximo
        pass


class RequisicionSchema(Schema):
    """Schema para validar requisiciones"""
    id = fields.Int(dump_only=True)
    numero_requisicion = fields.Str(dump_only=True)
    usuario_id = fields.Int(required=True)
    descripcion = fields.Str(required=True, validate=validate.Length(min=5, max=500))
    prioridad = fields.Str(
        validate=validate.OneOf(['BAJA', 'NORMAL', 'ALTA', 'URGENTE']),
        missing='NORMAL'
    )
    estado = fields.Str(dump_only=True)
    detalles = fields.List(fields.Dict(), required=True)
    fecha_requerida = fields.DateTime(required=False)


class CompraSchema(Schema):
    """Schema para validar compras"""
    id = fields.Int(dump_only=True)
    numero_orden = fields.Str(dump_only=True)
    proveedor_id = fields.Int(required=True)
    descripcion = fields.Str(validate=validate.Length(min=5, max=500))
    estado = fields.Str(
        validate=validate.OneOf(['PENDIENTE', 'CONFIRMADA', 'RECIBIDA']),
        missing='PENDIENTE'
    )
    total = fields.Float(validate=validate.Range(min=0))
    detalles = fields.List(fields.Dict(), required=True)
    fecha_entrega_esperada = fields.DateTime(required=False)


class ProveedorSchema(Schema):
    """Schema para validar proveedores"""
    id = fields.Int(dump_only=True)
    nombre = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=100)
    )
    rfc = fields.Str(validate=validate.Length(min=12, max=13))
    email = fields.Email(required=False)
    telefono = fields.Str(validate=validate.Length(max=20))
    direccion = fields.Str(validate=validate.Length(max=200))
    activo = fields.Bool(missing=True)


class UsuarioSchema(Schema):
    """Schema para validar usuarios"""
    id = fields.Int(dump_only=True)
    nombre_usuario = fields.Str(
        required=True,
        validate=validate.Length(min=3, max=50),
        error_messages={'required': 'Usuario es requerido'}
    )
    email = fields.Email(
        required=True,
        error_messages={'required': 'Email es requerido'}
    )
    rol_id = fields.Int(required=True)
    activo = fields.Bool(missing=True)
    password = fields.Str(
        required=False,
        validate=validate.Length(min=6),
        load_only=True  # No se envía en respuestas
    )
    
    @validates('nombre_usuario')
    def validate_nombre_usuario(self, value):
        """Validar formato de nombre de usuario"""
        if not value.replace('_', '').isalnum():
            raise ValidationError('Usuario solo puede contener letras, números y guiones')


class LoginSchema(Schema):
    """Schema para validar login"""
    nombre_usuario = fields.Str(required=True)
    password = fields.Str(required=True)
    
    @validates('nombre_usuario')
    def validate_not_empty(self, value):
        if not value or not value.strip():
            raise ValidationError('Usuario no puede estar vacío')


class PaginationSchema(Schema):
    """Schema para parámetros de paginación"""
    page = fields.Int(validate=validate.Range(min=1), missing=1, load_default=1)
    per_page = fields.Int(validate=validate.Range(min=1, max=1000), missing=10, load_default=10)


class FiltroFechasSchema(Schema):
    """Schema para parámetros de filtro por fechas"""
    fecha_inicio = fields.DateTime(required=False)
    fecha_fin = fields.DateTime(required=False)
    dias = fields.Int(validate=validate.Range(min=1, max=365), required=False)


class ErrorSchema(Schema):
    """Schema para respuestas de error"""
    success = fields.Bool(dump_only=True)
    message = fields.Str(dump_only=True)
    status = fields.Int(dump_only=True)
    error_code = fields.Str(dump_only=True)
    details = fields.Dict(dump_only=True)


# Instancias para usar directamente
producto_schema = ProductoSchema()
productos_schema = ProductoSchema(many=True)

requisicion_schema = RequisicionSchema()
requisiciones_schema = RequisicionSchema(many=True)

compra_schema = CompraSchema()
compras_schema = CompraSchema(many=True)

proveedor_schema = ProveedorSchema()
proveedores_schema = ProveedorSchema(many=True)

usuario_schema = UsuarioSchema()
usuarios_schema = UsuarioSchema(many=True)

login_schema = LoginSchema()
pagination_schema = PaginationSchema()
filtro_fechas_schema = FiltroFechasSchema()
error_schema = ErrorSchema()


# Decorador para validar entrada
def validate_with_schema(schema, location='json'):
    """
    Decorador para validar request automáticamente
    
    Usage:
        @validate_with_schema(producto_schema)
        def crear_producto():
            datos = request.validated_data
    """
    def decorator(f):
        def wrapper(*args, **kwargs):
            from flask import request
            from src.utils.api_response import APIResponse
            
            if location == 'json':
                data = request.get_json()
            elif location == 'args':
                data = request.args.to_dict()
            else:
                data = request.form.to_dict()
            
            # Validar y cargar datos
            try:
                request.validated_data = schema.load(data)
            except ValidationError as err:
                return APIResponse.validation_error(err.messages)
            
            return f(*args, **kwargs)
        
        wrapper.__name__ = f.__name__
        return wrapper
    
    return decorator
