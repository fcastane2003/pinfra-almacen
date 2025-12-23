"""
Rutas de módulos principales
Almacén PINFRA v2.0
"""
from flask import Blueprint, render_template, request, current_app, jsonify
from flask_jwt_extended import decode_token
from functools import wraps

modulos_bp = Blueprint('modulos', __name__)


def jwt_required_flexible():
    """
    Decorator flexible para JWT: acepta token en header Authorization o como parámetro query
    Útil para navegación desde navegador donde no se pueden agregar headers personalizados
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            token = None
            
            # 1. Intentar obtener token de header Authorization
            auth_header = request.headers.get('Authorization')
            if auth_header and auth_header.startswith('Bearer '):
                token = auth_header[7:]  # Remover 'Bearer '
            
            # 2. Si no está en header, intentar desde query parameter
            if not token:
                token = request.args.get('token')
            
            # 3. Validar que tenemos un token
            if not token:
                return jsonify({'msg': 'Missing Authorization Header'}), 401
            
            # 4. Decodificar y validar el token
            try:
                # Decodificar token usando la clave secreta de Flask
                decoded = decode_token(token)
                # Si llegamos aquí, el token es válido
            except Exception as e:
                return jsonify({'msg': f'Invalid token: {str(e)}'}), 401
            
            return fn(*args, **kwargs)
        
        return wrapper
    return decorator


@modulos_bp.route('/inventario')
@jwt_required_flexible()
def inventario():
    """Página del módulo de inventario"""
    return render_template('modules/inventario.html')


@modulos_bp.route('/requisiciones')
@jwt_required_flexible()
def requisiciones():
    """Página del módulo de requisiciones"""
    return render_template('modules/requisiciones.html')


@modulos_bp.route('/compras')
@jwt_required_flexible()
def compras():
    """Página del módulo de compras - v2.0"""
    return render_template('modules/compras_v2.html')


@modulos_bp.route('/proveedores')
@jwt_required_flexible()
def proveedores():
    """Página del módulo de proveedores"""
    return render_template('modules/proveedores.html')


@modulos_bp.route('/reportes')
@jwt_required_flexible()
def reportes():
    """Página del módulo de reportes"""
    return render_template('modules/reportes.html')


@modulos_bp.route('/usuarios')
@jwt_required_flexible()
def usuarios():
    """Página del módulo de usuarios"""
    return render_template('modules/usuarios.html')


@modulos_bp.route('/permisos')
@jwt_required_flexible()
def permisos():
    """Página del módulo de gestión de permisos"""
    return render_template('modules/permisos-mejorado.html')


@modulos_bp.route('/configuracion')
@jwt_required_flexible()
def configuracion():
    """Página del módulo de configuración"""
    return render_template('modules/configuracion.html')


@modulos_bp.route('/ia')
@jwt_required_flexible()
def ia():
    """Página del módulo de inteligencia artificial"""
    return render_template('modules/ia.html')


@modulos_bp.route('/alertas-recomendaciones')
@jwt_required_flexible()
def alertas_recomendaciones():
    """Página del módulo de alertas y recomendaciones"""
    return render_template('modules/alertas_recomendaciones.html')
