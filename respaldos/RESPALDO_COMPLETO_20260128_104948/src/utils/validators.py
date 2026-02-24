"""
Validadores comunes para la aplicación
Almacén PINFRA v2.0
"""

import re
from flask import jsonify
from datetime import datetime


def validate_email(email):
    """Validar formato de email"""
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return re.match(pattern, email) is not None


def validate_password(password):
    """Validar fortaleza de contraseña"""
    if len(password) < 8:
        return False, "La contraseña debe tener al menos 8 caracteres"

    if not re.search(r"[A-Z]", password):
        return False, "La contraseña debe contener al menos una letra mayúscula"

    if not re.search(r"[a-z]", password):
        return False, "La contraseña debe contener al menos una letra minúscula"

    if not re.search(r"[0-9]", password):
        return False, "La contraseña debe contener al menos un número"

    return True, "Contraseña válida"


def validate_required_fields(data, required_fields):
    """Validar campos requeridos"""
    missing = []
    for field in required_fields:
        if field not in data or not data[field]:
            missing.append(field)

    if missing:
        return False, f"Campos requeridos faltantes: {', '.join(missing)}"

    return True, "Campos válidos"


def validate_numeric(value, min_val=None, max_val=None):
    """Validar valor numérico"""
    try:
        num = float(value)
        if min_val is not None and num < min_val:
            return False, f"El valor debe ser mayor o igual a {min_val}"
        if max_val is not None and num > max_val:
            return False, f"El valor debe ser menor o igual a {max_val}"
        return True, num
    except (ValueError, TypeError):
        return False, "El valor debe ser numérico"


def validate_date(date_str, format="%Y-%m-%d"):
    """Validar formato de fecha"""
    try:
        datetime.strptime(date_str, format)
        return True, "Fecha válida"
    except ValueError:
        return False, f"Formato de fecha inválido. Use {format}"


def create_error_response(message, status_code=400):
    """Crear respuesta de error estándar"""
    return (
        jsonify(
            {
                "success": False,
                "error": message,
                "timestamp": datetime.utcnow().isoformat(),
            }
        ),
        status_code,
    )


def create_success_response(data=None, message="Operación exitosa"):
    """Crear respuesta de éxito estándar"""
    response = {
        "success": True,
        "message": message,
        "timestamp": datetime.utcnow().isoformat(),
    }
    if data:
        response["data"] = data
    return jsonify(response), 200


# ============================================================================
# ESQUEMAS MARSHMALLOW PARA VALIDACIÓN DE ENTRADA
# ============================================================================

from marshmallow import Schema, fields, validate, ValidationError, pre_load


class RequisicionSchema(Schema):
    """Esquema para validación de requisiciones."""

    id = fields.Int(dump_only=True)
    numero_requisicion = fields.Str(
        required=True, validate=validate.Length(min=1, max=50)
    )
    descripcion = fields.Str(required=True, validate=validate.Length(min=1, max=500))
    cantidad = fields.Float(required=True, validate=validate.Range(min=0.01))
    precio_unitario = fields.Float(required=True, validate=validate.Range(min=0))
    estado = fields.Str(
        validate=validate.OneOf(["pendiente", "aprobada", "rechazada", "completada"]),
        allow_none=True,
    )
    usuario_id = fields.Int(required=True)


class ProductoSchema(Schema):
    """Esquema para validación de productos."""

    id = fields.Int(dump_only=True)
    nombre = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    codigo = fields.Str(required=True, validate=validate.Length(min=1, max=50))
    descripcion = fields.Str(allow_none=True)
    cantidad_stock = fields.Float(required=True, validate=validate.Range(min=0))
    precio_unitario = fields.Float(required=True, validate=validate.Range(min=0))
    fecha_entrada = fields.DateTime(format="%Y-%m-%d", required=True)
    categoria = fields.Str(validate=validate.Length(min=1, max=50), allow_none=True)


class CompraSchema(Schema):
    """Esquema para validación de compras."""

    id = fields.Int(dump_only=True)
    numero_compra = fields.Str(required=True, validate=validate.Length(min=1, max=50))
    proveedor_id = fields.Int(required=True)
    total = fields.Float(required=True, validate=validate.Range(min=0))
    estado = fields.Str(
        validate=validate.OneOf(["pendiente", "confirmada", "entregada", "cancelada"]),
        allow_none=True,
    )


class FiltroReporteSchema(Schema):
    """Esquema para validación de filtros en reportes."""

    fecha_inicio = fields.DateTime(format="%Y-%m-%d", allow_none=True)
    fecha_fin = fields.DateTime(format="%Y-%m-%d", allow_none=True)
    estado = fields.Str(allow_none=True)
    proveedor_id = fields.Int(allow_none=True)
    pagina = fields.Int(validate=validate.Range(min=1), load_default=1)
    limite = fields.Int(validate=validate.Range(min=1, max=1000), load_default=50)

    @pre_load
    def validar_fechas(self, data, **kwargs):
        """Valida que fecha_inicio sea anterior a fecha_fin."""
        if data.get("fecha_inicio") and data.get("fecha_fin"):
            try:
                inicio = datetime.strptime(data["fecha_inicio"], "%Y-%m-%d")
                fin = datetime.strptime(data["fecha_fin"], "%Y-%m-%d")
                if inicio > fin:
                    raise ValidationError("fecha_inicio debe ser anterior a fecha_fin")
            except (TypeError, ValueError):
                pass
        return data


class PermisoSchema(Schema):
    """Esquema para validación de permisos."""

    id = fields.Int(dump_only=True)
    nombre = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    descripcion = fields.Str(allow_none=True)
    modulo = fields.Str(required=True)
    accion = fields.Str(
        required=True,
        validate=validate.OneOf(
            ["crear", "leer", "actualizar", "eliminar", "exportar"]
        ),
    )


class AlertaSchema(Schema):
    """Esquema para validación de alertas."""

    id = fields.Int(dump_only=True)
    titulo = fields.Str(required=True, validate=validate.Length(min=1, max=200))
    descripcion = fields.Str(required=True, validate=validate.Length(min=1, max=1000))
    tipo = fields.Str(
        required=True,
        validate=validate.OneOf(["critica", "advertencia", "info", "exito"]),
    )
    usuario_id = fields.Int(required=True)


# Instancias de esquemas para usar en endpoints
requisicion_schema = RequisicionSchema()
producto_schema = ProductoSchema()
compra_schema = CompraSchema()
filtro_reporte_schema = FiltroReporteSchema()
permiso_schema = PermisoSchema()
alerta_schema = AlertaSchema()
