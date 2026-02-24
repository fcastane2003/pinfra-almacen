"""
Utilidades de decoradores
"""
from functools import wraps
from flask import request
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from src.models import Usuario, RolPrivilegio


def login_required(f):
    """Decorador para verificar JWT"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            verify_jwt_in_request()
            return f(*args, **kwargs)
        except Exception as e:
            return {'error': 'No autorizado', 'message': str(e)}, 401
    return decorated_function


def rol_required(*permisos):
    """Decorador para verificar permisos por rol"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            try:
                verify_jwt_in_request()
                usuario_id = get_jwt_identity()
                usuario = Usuario.query.get(usuario_id)
                
                if not usuario or not usuario.activo:
                    return {'error': 'Usuario no válido'}, 401
                
                # Verificar permiso (simplificado para v1)
                if usuario.rol_obj.codigo == 'ADMIN':
                    return f(*args, **kwargs)
                
                # Verificar en tabla de permisos
                for permiso in permisos:
                    modulo, accion = permiso.split(':')
                    privilegio = RolPrivilegio.query.filter_by(
                        rol_id=usuario.rol_id,
                        modulo=modulo,
                        accion=accion,
                        permitido=True
                    ).first()
                    
                    if privilegio:
                        return f(*args, **kwargs)
                
                return {'error': 'Acceso denegado'}, 403
                
            except Exception as e:
                return {'error': 'Error de autorización', 'message': str(e)}, 401
        return decorated_function
    return decorator
