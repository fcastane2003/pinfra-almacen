"""
Servicio de Autenticación
"""

from flask import Blueprint, request, jsonify, g
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    jwt_required,
    get_jwt_identity,
)
from datetime import datetime, timedelta
from src.models import Usuario, db
from src.utils.security import rate_limit
from src.utils.rate_limiter import rate_limit_login, rate_limit_api
from src.services.audit_service import SystemLogger

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/test-login", methods=["POST"])
def test_login():
    """Endpoint de prueba para login sin rate limiting"""
    try:
        data = request.get_json()

        if not data or not data.get("username") or not data.get("password"):
            return jsonify({"error": "Username y password requeridos"}), 400

        usuario = Usuario.query.filter_by(username=data["username"]).first()

        # Validaciones
        if not usuario:
            return jsonify({"error": "Usuario no encontrado"}), 401

        if not usuario.activo:
            return jsonify({"error": "Usuario inactivo"}), 401

        # Verificar contraseña
        if not usuario.verify_password(data["password"]):
            return jsonify({"error": "Contraseña inválida"}), 401

        # Reset intentos fallidos y bloqueo
        usuario.intentos_fallidos = 0
        usuario.bloqueado_hasta = None
        usuario.ultimo_login = datetime.utcnow()
        db.session.commit()

        # Guardar usuario_id en contexto para auditoría futura
        g.usuario_id = usuario.id
        g.usuario_nombre = usuario.nombre

        # Crear tokens JWT
        access_token = create_access_token(
            identity=str(usuario.id), expires_delta=timedelta(hours=8)
        )
        refresh_token = create_refresh_token(
            identity=str(usuario.id), expires_delta=timedelta(days=7)
        )

        return (
            jsonify(
                {
                    "access_token": access_token,
                    "refresh_token": refresh_token,
                    "usuario": {
                        "id": usuario.id,
                        "codigo": usuario.codigo,
                        "nombre": usuario.nombre,
                        "username": usuario.username,
                        "rol": usuario.rol_obj.nombre if usuario.rol_obj else None,
                        "email": usuario.email,
                    },
                }
            ),
            200,
        )

    except Exception as e:
        print(f"[ERROR TEST LOGIN] {str(e)}")
        import traceback

        traceback.print_exc()
        return jsonify({"error": f"Error en servidor: {str(e)}"}), 500


@auth_bp.route("/login", methods=["POST"])
def login():
    """Endpoint de login - Sin rate limit para permitir reintentos"""
    try:
        data = request.get_json()

        if not data or not data.get("username") or not data.get("password"):
            return jsonify({"error": "Username y password requeridos"}), 400

        usuario = Usuario.query.filter_by(username=data["username"]).first()

        # Validaciones
        if not usuario:
            return jsonify({"error": "Credenciales inválidas"}), 401

        if not usuario.activo:
            return jsonify({"error": "Usuario inactivo"}), 401

        # Verificar bloqueo temporal
        if usuario.bloqueado_hasta and usuario.bloqueado_hasta > datetime.utcnow():
            minutos = int(
                (usuario.bloqueado_hasta - datetime.utcnow()).total_seconds() / 60
            )
            return jsonify({"error": f"Usuario bloqueado por {minutos} minutos"}), 401

        # Verificar contraseña
        password_valida = usuario.verify_password(data["password"])

        if not password_valida:
            usuario.intentos_fallidos += 1

            # Bloquear después de 5 intentos
            if usuario.intentos_fallidos >= 5:
                usuario.bloqueado_hasta = datetime.utcnow() + timedelta(minutes=15)

            db.session.commit()
            intentos_restantes = 5 - usuario.intentos_fallidos
            return (
                jsonify(
                    {
                        "error": "Credenciales inválidas",
                        "intentos_restantes": max(0, intentos_restantes),
                    }
                ),
                401,
            )

        # Contraseña correcta - continuar con login exitoso
        print(f"[DEBUG LOGIN] CONTRASEÑA VÁLIDA - CONTINUANDO CON LOGIN EXITOSO")

        # Reset intentos fallidos y bloqueo
        usuario.intentos_fallidos = 0
        usuario.bloqueado_hasta = None
        usuario.ultimo_login = datetime.utcnow()
        db.session.commit()

        # Guardar usuario_id en contexto para auditoría futura
        g.usuario_id = usuario.id
        g.usuario_nombre = usuario.nombre

        # Registrar login exitoso en auditoría
        SystemLogger.log_action(
            accion="LOGIN",
            tabla="usuarios",
            resultado="SUCCESS",
            descripcion=f"Login exitoso: {usuario.username}",
            detalles={"usuario_id": usuario.id, "username": usuario.username},
            registro_id=usuario.id,
        )

        # Crear tokens JWT
        access_token = create_access_token(
            identity=str(usuario.id), expires_delta=timedelta(hours=8)
        )
        refresh_token = create_refresh_token(
            identity=str(usuario.id), expires_delta=timedelta(days=7)
        )

        # Crear respuesta con cookie para persistencia en recargas de página
        from flask import make_response

        response = make_response(
            jsonify(
                {
                    "access_token": access_token,
                    "refresh_token": refresh_token,
                    "usuario": {
                        "id": usuario.id,
                        "codigo": usuario.codigo,
                        "nombre": usuario.nombre,
                        "username": usuario.username,
                        "rol": usuario.rol_obj.nombre if usuario.rol_obj else None,
                        "email": usuario.email,
                    },
                }
            ),
            200,
        )

        # Establecer cookie httponly para el token (8 horas de duración)
        response.set_cookie(
            "access_token_cookie",
            access_token,
            max_age=8 * 60 * 60,  # 8 horas en segundos
            httponly=True,
            samesite="Lax",
            secure=False,  # Cambiar a True en producción con HTTPS
        )

        return response

    except Exception as e:
        print(f"[ERROR LOGIN] {str(e)}")
        import traceback

        traceback.print_exc()
        return jsonify({"error": f"Error en servidor: {str(e)}"}), 500


@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    """Endpoint para refrescar access token"""
    usuario_id = get_jwt_identity()

    new_access_token = create_access_token(
        identity=str(usuario_id), expires_delta=timedelta(hours=8)
    )

    return {"token": new_access_token}, 200


@auth_bp.route("/logout", methods=["POST"])
@jwt_required()
def logout():
    """Endpoint de logout"""
    from flask import make_response

    # Crear respuesta y eliminar la cookie del token
    response = make_response({"message": "Sesión cerrada"}, 200)
    response.delete_cookie("access_token_cookie")

    return response


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_current_user():
    """Obtener usuario actual"""
    usuario_id = int(get_jwt_identity())
    usuario = Usuario.query.get(usuario_id)

    if not usuario:
        return {"error": "Usuario no encontrado"}, 404

    return {"usuario": usuario.to_dict()}, 200


@auth_bp.route("/cambiar-password", methods=["POST"])
@jwt_required()
def cambiar_password():
    """Cambiar contraseña del usuario actual"""
    usuario_id = int(get_jwt_identity())
    usuario = Usuario.query.get(usuario_id)

    if not usuario:
        return {"error": "Usuario no encontrado"}, 404

    data = request.get_json()

    if not data or not data.get("password_actual") or not data.get("password_nueva"):
        return {"error": "password_actual y password_nueva requeridos"}, 400

    # Verificar que la contraseña actual sea correcta
    if not usuario.verify_password(data["password_actual"]):
        return {"error": "Contraseña actual incorrecta"}, 401

    # Validar longitud de la nueva contraseña
    if len(data["password_nueva"]) < 6:
        return {"error": "La nueva contraseña debe tener al menos 6 caracteres"}, 400

    # Establecer la nueva contraseña
    usuario.set_password(data["password_nueva"])

    # Si existe el campo debe_cambiar_password, marcarlo como falso
    if hasattr(usuario, "debe_cambiar_password"):
        usuario.debe_cambiar_password = False

    db.session.commit()

    return {
        "message": "Contraseña cambiada exitosamente",
        "usuario": {
            "id": usuario.id,
            "username": usuario.username,
            "nombre": usuario.nombre,
            "email": usuario.email,
        },
    }, 200


@auth_bp.route("/csrf-token", methods=["GET"])
def get_csrf_token():
    """
    Endpoint para obtener token CSRF
    Disponible sin autenticación para ser usado en formularios de login
    """
    try:
        from flask_wtf.csrf import generate_csrf

        token = generate_csrf()
        return jsonify({"csrf_token": token}), 200
    except ImportError:
        return jsonify({"error": "CSRF protection no configurado"}), 500


@auth_bp.route("/turnos", methods=["GET"])
@jwt_required()
def get_turnos():
    """
    Endpoint para obtener lista de turnos disponibles
    """
    try:
        from src.models.usuarios import Turno

        turnos = Turno.query.filter_by(activo=True).all()
        return (
            jsonify(
                {
                    "turnos": [
                        {
                            "id": t.id,
                            "nombre": t.nombre,
                            "hora_inicio": (
                                str(t.hora_inicio) if t.hora_inicio else None
                            ),
                            "hora_fin": str(t.hora_fin) if t.hora_fin else None,
                        }
                        for t in turnos
                    ]
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500
