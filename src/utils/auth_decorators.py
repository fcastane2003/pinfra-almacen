"""
Decoradores de Autenticación y Autorización (RBAC)
Almacén PINFRA v2.0
"""

from functools import wraps
from flask import jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.models import Usuario, db


def require_role(*allowed_roles):
    """
    Decorador para requerir un rol específico
    Uso: @require_role('Admin', 'Supervisor')
    """

    def decorator(fn):
        @wraps(fn)
        @jwt_required()
        def wrapper(*args, **kwargs):
            usuario_id = int(get_jwt_identity())
            usuario = Usuario.query.get(usuario_id)

            if not usuario:
                return jsonify({"error": "Usuario no encontrado"}), 404

            if not usuario.activo:
                return jsonify({"error": "Usuario inactivo"}), 403

            # Verificar si el usuario tiene uno de los roles permitidos
            if usuario.rol_obj and usuario.rol_obj.nombre in allowed_roles:
                return fn(*args, **kwargs)

            return jsonify({"error": "Acceso denegado. Rol insuficiente"}), 403

        return wrapper

    return decorator


def require_permission(modulo, accion):
    """
    Decorador para requerir permisos específicos
    Uso: @require_permission('requisiciones', 'crear')
    """

    def decorator(fn):
        @wraps(fn)
        @jwt_required()
        def wrapper(*args, **kwargs):
            usuario_id = int(get_jwt_identity())
            usuario = Usuario.query.get(usuario_id)

            if not usuario:
                return jsonify({"error": "Usuario no encontrado"}), 404

            if not usuario.activo:
                return jsonify({"error": "Usuario inactivo"}), 403

            # Verificar si el rol tiene el permiso
            from src.models.usuarios import RolPrivilegio

            permiso = RolPrivilegio.query.filter_by(
                rol_id=usuario.rol_id, modulo=modulo, accion=accion, permitido=True
            ).first()

            if permiso:
                return fn(*args, **kwargs)

            return (
                jsonify(
                    {
                        "error": f"Acceso denegado. No tiene permiso para {accion} en {modulo}"
                    }
                ),
                403,
            )

        return wrapper

    return decorator


def require_auth():
    """
    Decorador simple para requerir autenticación
    Uso: @require_auth()
    """

    def decorator(fn):
        @wraps(fn)
        @jwt_required()
        def wrapper(*args, **kwargs):
            usuario_id = int(get_jwt_identity())
            usuario = Usuario.query.get(usuario_id)

            if not usuario:
                return jsonify({"error": "Usuario no encontrado"}), 404

            if not usuario.activo:
                return jsonify({"error": "Usuario inactivo"}), 403

            return fn(*args, **kwargs)

        return wrapper

    return decorator


def jwt_required_flexible():
    """
    Decorador flexible para JWT que acepta token en:
    1. Header: Authorization: Bearer <token>
    2. Query parameter: /?token=<token>
    3. Cookie: access_token_cookie (para páginas web)
    Uso: @jwt_required_flexible()

    Para páginas HTML, redirige al login si no hay token.
    Para APIs, devuelve error JSON.
    """

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            from flask import request, redirect, url_for
            from flask_jwt_extended import decode_token

            token = None
            is_html_request = "text/html" in request.headers.get("Accept", "")

            # Intentar obtener del header Authorization
            auth_header = request.headers.get("Authorization", "")
            if auth_header.startswith("Bearer "):
                token = auth_header[7:]  # Remover "Bearer "

            # Si no está en header, intentar obtener del query parameter
            if not token:
                token = request.args.get("token")

            # Si no está en query, intentar obtener de cookies
            if not token:
                token = request.cookies.get("access_token_cookie")

            if not token:
                # Para solicitudes HTML, redirigir al login
                if is_html_request:
                    return redirect("/login")
                return jsonify({"error": "Missing Authorization Header"}), 401

            try:
                decoded = decode_token(token)
                usuario_id = decoded.get("sub")

                if not usuario_id:
                    if is_html_request:
                        return redirect("/login")
                    return jsonify({"error": "Invalid token"}), 401

                # Verificar que el usuario existe y está activo
                usuario = Usuario.query.get(int(usuario_id))
                if not usuario or not usuario.activo:
                    if is_html_request:
                        return redirect("/login")
                    return jsonify({"error": "Usuario no encontrado o inactivo"}), 403

                return fn(*args, **kwargs)
            except Exception as e:
                if is_html_request:
                    return redirect("/login")
                return jsonify({"error": f"Invalid token: {str(e)}"}), 401

        return wrapper

    return decorator
