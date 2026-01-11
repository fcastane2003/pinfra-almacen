"""
API Routes para Módulo de Usuarios
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from src.models import db
from src.models.usuarios import Usuario, Rol
from src.utils.security import rate_limit
from src.utils.rate_limiter import rate_limit_api
from sqlalchemy import func

usuarios_bp = Blueprint('usuarios', __name__, url_prefix='/api/usuarios')


@usuarios_bp.route('/roles', methods=['GET'])
@jwt_required()
def get_roles():
    """Obtener lista de todos los roles disponibles"""
    try:
        roles = Rol.query.filter_by(activo=True).order_by(Rol.nivel_jerarquia).all()
        
        return jsonify([{
            'id': rol.id,
            'codigo': rol.codigo,
            'nombre': rol.nombre,
            'descripcion': rol.descripcion,
            'nivel_jerarquia': rol.nivel_jerarquia
        } for rol in roles]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@usuarios_bp.route('/usuarios', methods=['GET'])
@jwt_required()
def get_usuarios():
    """Obtener lista de usuarios"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        pagination = Usuario.query.paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'data': [{
                'id': u.id,
                'username': u.username,
                'nombre': u.nombre,
                'email': u.email,
                'rol': u.rol_obj.nombre if u.rol_obj else 'Sin rol',
                'activo': u.activo,
                'fecha_creacion': u.creado_en.strftime('%d/%m/%Y')
            } for u in pagination.items],
            'total': pagination.total,
            'pages': pagination.pages,
            'current_page': page
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@usuarios_bp.route('/usuarios/<int:id>', methods=['GET'])
@jwt_required()
def get_usuario(id):
    """Obtener detalles de un usuario"""
    try:
        usuario = Usuario.query.get(id)
        if not usuario:
            return jsonify({'error': 'Usuario no encontrado'}), 404
        
        return jsonify({
            'id': usuario.id,
            'username': usuario.username,
            'nombre': usuario.nombre,
            'email': usuario.email,
            'rol': usuario.rol_obj.nombre if usuario.rol_obj else 'Sin rol',
            'activo': usuario.activo,
            'fecha_creacion': usuario.creado_en.isoformat()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@usuarios_bp.route('/usuarios', methods=['POST'])
@jwt_required()
@rate_limit(max_requests=3, window_seconds=300)
def crear_usuario():
    """Crear nuevo usuario"""
    try:
        data = request.get_json()
        
        # Validar campos requeridos
        if not data.get('username') or not data.get('nombre') or not data.get('email'):
            return jsonify({'error': 'Campos requeridos: username, nombre, email'}), 400
        
        if Usuario.query.filter_by(username=data.get('username')).first():
            return jsonify({'error': 'Usuario ya existe'}), 409
        
        if Usuario.query.filter_by(email=data.get('email')).first():
            return jsonify({'error': 'Email ya registrado'}), 409
        
        # Obtener el rol
        rol_id = None
        if 'rol' in data and data['rol']:
            # Buscar por código o nombre
            rol_obj = Rol.query.filter_by(codigo=data['rol']).first()
            if not rol_obj:
                rol_obj = Rol.query.filter_by(nombre=data['rol']).first()
            if rol_obj:
                rol_id = rol_obj.id
            else:
                return jsonify({'error': f"Rol '{data['rol']}' no encontrado"}), 400
        
        # Si no se especifica rol, usar el rol de Almacenero por defecto (id=4)
        if not rol_id:
            default_rol = Rol.query.filter_by(codigo='ALMACENERO').first()
            rol_id = default_rol.id if default_rol else 4
        
        # Generar código único si no viene en data
        codigo = data.get('codigo', f"USR{Usuario.query.count() + 1:04d}")
        
        nuevo = Usuario(
            codigo=codigo,
            username=data.get('username'),
            nombre=data.get('nombre'),
            email=data.get('email'),
            rol_id=rol_id,
            activo=data.get('activo', True)
        )
        
        if 'password' in data and data['password']:
            nuevo.set_password(data['password'])
        else:
            return jsonify({'error': 'Contraseña es requerida'}), 400
        
        db.session.add(nuevo)
        db.session.commit()
        return jsonify({'id': nuevo.id, 'mensaje': 'Usuario creado exitosamente'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@usuarios_bp.route('/usuarios/<int:id>', methods=['PUT'])
@jwt_required()
@rate_limit(max_requests=10, window_seconds=600)
def actualizar_usuario(id):
    """Actualizar usuario"""
    try:
        usuario = Usuario.query.get(id)
        if not usuario:
            return jsonify({'error': 'Usuario no encontrado'}), 404
        
        data = request.get_json()
        
        if 'nombre' in data:
            usuario.nombre = data['nombre']
        if 'email' in data:
            usuario.email = data['email']
        if 'username' in data:
            # Verificar que el nuevo username no exista
            if Usuario.query.filter_by(username=data['username']).filter(Usuario.id != id).first():
                return jsonify({'error': 'El username ya está en uso'}), 409
            usuario.username = data['username']
        if 'rol' in data:
            # Buscar el rol por código o nombre
            rol_obj = Rol.query.filter_by(codigo=data['rol']).first()
            if not rol_obj:
                rol_obj = Rol.query.filter_by(nombre=data['rol']).first()
            if rol_obj:
                usuario.rol_id = rol_obj.id
            else:
                return jsonify({'error': f"Rol '{data['rol']}' no encontrado"}), 400
        if 'activo' in data:
            usuario.activo = data['activo']
        if 'password' in data and data['password']:
            usuario.set_password(data['password'])
        
        db.session.commit()
        return jsonify({'mensaje': 'Usuario actualizado exitosamente'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@usuarios_bp.route('/usuarios/<int:id>', methods=['DELETE'])
@jwt_required()
@rate_limit(max_requests=5, window_seconds=1800)
def eliminar_usuario(id):
    """Eliminar usuario"""
    try:
        usuario = Usuario.query.get(id)
        if not usuario:
            return jsonify({'error': 'Usuario no encontrado'}), 404
        
        db.session.delete(usuario)
        db.session.commit()
        return jsonify({'mensaje': 'Usuario eliminado exitosamente'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@usuarios_bp.route('/usuarios/<int:id>/cambiar-estado', methods=['POST'])
def cambiar_estado_usuario(id):
    """Cambiar estado de usuario"""
    try:
        usuario = Usuario.query.get(id)
        if not usuario:
            return jsonify({'error': 'Usuario no encontrado'}), 404
        
        usuario.activo = not usuario.activo
        db.session.commit()
        return jsonify({'mensaje': 'Estado actualizado'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@usuarios_bp.route('/estadisticas', methods=['GET'])
@jwt_required()
def get_estadisticas():
    """Obtener estadísticas de usuarios"""
    try:
        total = Usuario.query.count()
        activos = Usuario.query.filter_by(activo=True).count()
        inactivos = Usuario.query.filter_by(activo=False).count()
        
        por_rol = db.session.query(
            Rol.nombre,
            func.count(Usuario.id).label('cantidad')
        ).outerjoin(Usuario).group_by(Rol.nombre).all()
        
        return jsonify({
            'total': total,
            'activos': activos,
            'inactivos': inactivos,
            'por_rol': [{
                'rol': rol,
                'cantidad': cant
            } for rol, cant in por_rol]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
