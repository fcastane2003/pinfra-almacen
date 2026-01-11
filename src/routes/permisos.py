"""
API Routes para Gestión de Permisos
Almacén PINFRA v2.0 - Con Validaciones Avanzadas
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.models import db
from src.models.usuarios import Usuario, RolPrivilegio, Rol, AuditoriaPermiso
from src.utils.auth_decorators import require_role
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

permisos_bp = Blueprint('permisos', __name__, url_prefix='/api/permisos')

# Módulos disponibles
MODULOS = ['inventario', 'requisiciones', 'compras', 'usuarios', 'reportes', 'configuracion']

# Acciones disponibles por módulo
ACCIONES_POR_MODULO = {
    'inventario': ['crear', 'leer', 'actualizar', 'eliminar'],
    'requisiciones': ['crear', 'leer', 'actualizar', 'eliminar', 'validar', 'aprobar', 'registrar_entrega', 'confirmar_recepcion'],
    'compras': ['crear', 'leer', 'actualizar', 'eliminar', 'validar'],
    'usuarios': ['crear', 'leer', 'actualizar', 'eliminar', 'cambiar_rol'],
    'reportes': ['crear', 'leer', 'actualizar', 'eliminar'],
    'configuracion': ['crear', 'leer', 'actualizar', 'eliminar']
}

# Dependencias de permisos - si tiene X, debe tener Y
DEPENDENCIAS = {
    'actualizar': ['leer'],
    'eliminar': ['leer'],
    'aprobar': ['leer'],
    'validar': ['leer'],
    'registrar_entrega': ['leer'],
    'confirmar_recepcion': ['leer']
}

# Permisos críticos que no deben removerse del admin
PERMISOS_CRITICOS = {
    'Administrador': {
        'usuarios': ['crear', 'leer', 'actualizar', 'eliminar'],
        'requisiciones': ['aprobar', 'leer']
    }
}


def registrar_auditoria(usuario_id, accion, modulo, cambios, detalles=''):
    """Registrar cambios de permisos en auditoría"""
    try:
        auditoria = AuditoriaPermiso(
            usuario_id=usuario_id,
            accion=accion,
            modulo=modulo,
            cambios=cambios,
            detalles=detalles,
            timestamp=datetime.utcnow()
        )
        db.session.add(auditoria)
        db.session.commit()
    except Exception as e:
        logger.error(f"Error registrando auditoría: {e}")


def validar_cambios_permisos(usuario, permisos_nuevos, permisos_actuales):
    """
    VALIDACIONES INTELIGENTES:
    1. No permitir quitar permisos críticos a Admin
    2. Validar dependencias (si quita leer, quita todo)
    3. Validar que no se bloquee a sí mismo si es Admin
    4. Advertir sobre cambios peligrosos
    """
    advertencias = []
    errores = []
    cambios = {}
    
    rol_nombre = usuario.rol_obj.nombre if usuario.rol_obj else 'Sin rol'
    admin_actual = get_jwt_identity()
    
    for modulo, acciones in permisos_nuevos.items():
        if modulo not in MODULOS:
            continue
        
        for accion, permitido in acciones.items():
            accion_actual = permisos_actuales.get(modulo, {}).get(accion, False)
            
            if permitido == accion_actual:
                continue
            
            cambios[f"{modulo}:{accion}"] = {
                'antes': accion_actual,
                'despues': permitido
            }
            
            # VALIDACIÓN 1: No quitar permisos críticos a Admin
            if rol_nombre == 'Administrador':
                criticos = PERMISOS_CRITICOS.get('Administrador', {})
                if modulo in criticos and accion in criticos[modulo] and not permitido:
                    errores.append(
                        f"[ERROR] No se puede quitar el permiso '{accion}' en '{modulo}' del Administrador. "
                        f"Es un permiso crítico del sistema."
                    )
            
            # VALIDACIÓN 2: No quitar "leer" si tiene otros permisos
            if accion == 'leer' and not permitido:
                tiene_otros = any(
                    acciones.get(a, False) for a in ['crear', 'actualizar', 'eliminar', 'validar', 'aprobar']
                    if a != accion
                )
                if tiene_otros:
                    errores.append(
                        f"[WARN] No se puede quitar 'leer' de '{modulo}' si tiene otros permisos. "
                        f"Quita primero los otros permisos."
                    )
            
            # VALIDACIÓN 3: Advertencia si Admin se bloquea a sí mismo
            if int(admin_actual) == usuario.id and rol_nombre == 'Administrador' and not permitido:
                advertencias.append(
                    f"[WARN] ADVERTENCIA: Estás removiendo tu propio permiso '{accion}' en '{modulo}'. "
                    f"¡Podrías quedar bloqueado!"
                )
            
            # VALIDACIÓN 4: Advertencia sobre cambios en requisiciones
            if modulo == 'requisiciones' and accion == 'aprobar' and not permitido:
                otros_con_permiso = Usuario.query.filter(
                    Usuario.id != usuario.id,
                    Usuario.rol_obj.has(Rol.nombre.in_(['Administrador', 'Coordinador de Servicios Generales']))
                ).count()
                
                if otros_con_permiso == 0:
                    advertencias.append(
                        f"[WARN] CRÍTICO: Serías el último usuario que puede aprobar requisiciones. "
                        f"El sistema podría quedar bloqueado."
                    )
    
    return {
        'valido': len(errores) == 0,
        'errores': errores,
        'advertencias': advertencias,
        'cambios': cambios
    }


@permisos_bp.route('/usuario/<int:usuario_id>', methods=['GET'])
@jwt_required()
@require_role('Administrador')
def get_permisos_usuario(usuario_id):
    """Obtener matriz de permisos de un usuario"""
    try:
        usuario = Usuario.query.get(usuario_id)
        if not usuario:
            return jsonify({'error': 'Usuario no encontrado'}), 404
        
        # Compilar permisos actuales
        permisos = {}
        for modulo in MODULOS:
            permisos[modulo] = {}
            
            for accion in ACCIONES_POR_MODULO.get(modulo, []):
                # Buscar permiso en BD
                privilegio = RolPrivilegio.query.filter_by(
                    rol_id=usuario.rol_id,
                    modulo=modulo,
                    accion=accion
                ).first()
                
                permisos[modulo][accion] = privilegio.permitido if privilegio else False
        
        return jsonify({
            'usuario': {
                'id': usuario.id,
                'nombre': usuario.nombre,
                'username': usuario.username,
                'email': usuario.email,
                'rol': usuario.rol_obj.nombre if usuario.rol_obj else 'Sin rol'
            },
            'permisos': permisos
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@permisos_bp.route('/usuario/<int:usuario_id>/validar', methods=['POST'])
@jwt_required()
@require_role('Administrador')
def validar_cambios_permiso(usuario_id):
    """ANTES de guardar: Validar cambios propuestos (sin guardar)"""
    try:
        usuario = Usuario.query.get(usuario_id)
        if not usuario:
            return jsonify({'error': 'Usuario no encontrado'}), 404
        
        data = request.get_json()
        permisos_nuevos = data.get('permisos', {})
        
        # Obtener permisos actuales
        permisos_actuales = {}
        for modulo in MODULOS:
            permisos_actuales[modulo] = {}
            for accion in ACCIONES_POR_MODULO.get(modulo, []):
                privilegio = RolPrivilegio.query.filter_by(
                    rol_id=usuario.rol_id,
                    modulo=modulo,
                    accion=accion
                ).first()
                permisos_actuales[modulo][accion] = privilegio.permitido if privilegio else False
        
        # Validar cambios
        validacion = validar_cambios_permisos(usuario, permisos_nuevos, permisos_actuales)
        
        return jsonify(validacion), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@permisos_bp.route('/usuario/<int:usuario_id>', methods=['PUT'])
@jwt_required()
@require_role('Administrador')
def actualizar_permisos_usuario(usuario_id):
    """Actualizar permisos de un usuario (CON validaciones)"""
    try:
        usuario = Usuario.query.get(usuario_id)
        if not usuario:
            return jsonify({'error': 'Usuario no encontrado'}), 404
        
        admin_id = int(get_jwt_identity())
        data = request.get_json()
        permisos = data.get('permisos', {})
        forzar = data.get('forzar', False)  # Para forzar cambios con advertencias
        
        # Obtener permisos actuales para validación
        permisos_actuales = {}
        for modulo in MODULOS:
            permisos_actuales[modulo] = {}
            for accion in ACCIONES_POR_MODULO.get(modulo, []):
                privilegio = RolPrivilegio.query.filter_by(
                    rol_id=usuario.rol_id,
                    modulo=modulo,
                    accion=accion
                ).first()
                permisos_actuales[modulo][accion] = privilegio.permitido if privilegio else False
        
        # Validar cambios
        validacion = validar_cambios_permisos(usuario, permisos, permisos_actuales)
        
        # Si hay errores y no se fuerza, rechazar
        if not validacion['valido'] and not forzar:
            return jsonify({
                'error': 'Validación fallida',
                'errores': validacion['errores'],
                'advertencias': validacion['advertencias'],
                'cambios': validacion['cambios']
            }), 400
        
        # Si hay advertencias y se fuerza, registrar en auditoría
        if validacion['advertencias'] and forzar:
            registrar_auditoria(
                admin_id,
                'FORZAR_CAMBIOS_CON_ADVERTENCIAS',
                'multi',
                str(validacion['cambios']),
                f"Se forzaron cambios a pesar de advertencias: {'; '.join(validacion['advertencias'])}"
            )
        
        # Aplicar cambios
        cambios_registrados = []
        for modulo, acciones in permisos.items():
            if modulo not in MODULOS:
                continue
            
            for accion, permitido in acciones.items():
                if accion not in ACCIONES_POR_MODULO.get(modulo, []):
                    continue
                
                privilegio = RolPrivilegio.query.filter_by(
                    rol_id=usuario.rol_id,
                    modulo=modulo,
                    accion=accion
                ).first()
                
                if privilegio:
                    if privilegio.permitido != permitido:
                        privilegio.permitido = permitido
                        cambios_registrados.append(f"{modulo}:{accion}={permitido}")
                else:
                    privilegio = RolPrivilegio(
                        rol_id=usuario.rol_id,
                        modulo=modulo,
                        accion=accion,
                        permitido=permitido
                    )
                    db.session.add(privilegio)
                    cambios_registrados.append(f"{modulo}:{accion}=NUEVO:{permitido}")
        
        db.session.commit()
        
        # Registrar en auditoría
        registrar_auditoria(
            admin_id,
            'ACTUALIZAR_PERMISOS',
            'multi',
            str(validacion['cambios']),
            f"Usuario: {usuario.nombre} ({usuario.username})"
        )
        
        return jsonify({
            'mensaje': 'Permisos actualizados correctamente',
            'usuario_id': usuario_id,
            'cambios': cambios_registrados,
            'total_cambios': len(cambios_registrados)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@permisos_bp.route('/resumen', methods=['GET'])
@jwt_required()
@require_role('Administrador')
def resumen_permisos():
    """Obtener resumen de permisos por rol"""
    try:
        roles = Rol.query.all()
        resumen = {}
        
        for rol in roles:
            resumen[rol.nombre] = {
                'codigo': rol.codigo,
                'usuarios': len(rol.usuarios),
                'permisos': {}
            }
            
            for modulo in MODULOS:
                permisos_modulo = RolPrivilegio.query.filter_by(
                    rol_id=rol.id,
                    modulo=modulo,
                    permitido=True
                ).count()
                resumen[rol.nombre]['permisos'][modulo] = permisos_modulo
        
        return jsonify(resumen), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@permisos_bp.route('/matriz', methods=['GET'])
@jwt_required()
@require_role('Administrador')
def matriz_permisos_completa():
    """Obtener matriz completa de permisos por rol"""
    try:
        roles = Rol.query.all()
        matriz = {}
        
        for rol in roles:
            matriz[rol.nombre] = {}
            
            for modulo in MODULOS:
                matriz[rol.nombre][modulo] = {}
                
                for accion in ACCIONES_POR_MODULO.get(modulo, []):
                    privilegio = RolPrivilegio.query.filter_by(
                        rol_id=rol.id,
                        modulo=modulo,
                        accion=accion
                    ).first()
                    
                    matriz[rol.nombre][modulo][accion] = privilegio.permitido if privilegio else False
        
        return jsonify(matriz), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

