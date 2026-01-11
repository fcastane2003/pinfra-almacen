"""
Helpers comunes para rutas
Almacén PINFRA v2.0
"""
from flask import request, jsonify
from flask_jwt_extended import get_jwt_identity
from src.models import db
from src.utils.validators import create_error_response, create_success_response
import logging

logger = logging.getLogger(__name__)


def get_pagination_params():
    """Obtener parámetros de paginación del request"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    return page, per_page


def get_current_user():
    """Obtener usuario actual desde JWT"""
    try:
        user_id = get_jwt_identity()
        from src.models.usuarios import Usuario
        return Usuario.query.get(user_id)
    except Exception as e:
        logger.error(f"Error obteniendo usuario actual: {e}")
        return None


def handle_db_operation(operation_func, success_message="Operación exitosa", error_message="Error en operación"):
    """Wrapper para operaciones de base de datos con manejo de errores"""
    try:
        result = operation_func()
        db.session.commit()
        logger.info(success_message)
        return create_success_response(result, success_message)
    except Exception as e:
        db.session.rollback()
        logger.error(f"{error_message}: {e}")
        return create_error_response(f"{error_message}: {str(e)}", 500)


def validate_and_get_data(required_fields):
    """Validar y obtener datos del request JSON"""
    data = request.get_json()
    if not data:
        return None, create_error_response("Datos JSON requeridos", 400)
    
    from src.utils.validators import validate_required_fields
    valid, message = validate_required_fields(data, required_fields)
    if not valid:
        return None, create_error_response(message, 400)
    
    return data, None


def log_user_action(action, details=None):
    """Registrar acción del usuario en auditoría"""
    try:
        user = get_current_user()
        if user:
            from src.models.auditoria import Auditoria
            auditoria = Auditoria(
                usuario_id=user.id,
                accion=action,
                detalles=details
            )
            db.session.add(auditoria)
            db.session.commit()
    except Exception as e:
        logger.error(f"Error registrando auditoría: {e}")


def require_permission(permission):
    """Decorador para verificar permisos (placeholder)"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            # Implementar lógica de permisos aquí
            return func(*args, **kwargs)
        return wrapper
    return decorator


def register_error_handlers(app):
    """Registrar manejadores de errores globales"""
    @app.errorhandler(404)
    def not_found(error):
        return create_error_response("Recurso no encontrado", 404)

    @app.errorhandler(405)
    def method_not_allowed(error):
        return create_error_response("Método no permitido", 405)

    @app.errorhandler(500)
    def internal_error(error):
        logger.error(f"Error interno del servidor: {error}")
        return create_error_response("Error interno del servidor", 500)

    @app.errorhandler(400)
    def bad_request(error):
        return create_error_response("Solicitud incorrecta", 400)

    @app.errorhandler(401)
    def unauthorized(error):
        return create_error_response("No autorizado", 401)

    @app.errorhandler(403)
    def forbidden(error):
        return create_error_response("Acceso prohibido", 403)