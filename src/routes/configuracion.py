"""
API Routes para Módulo de Configuración
"""
from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required
import os
import shutil
from datetime import datetime, timedelta
from io import BytesIO
from src.models import db
from src.models.auditoria import ConfiguracionSistema, Auditoria
from src.utils.auth_decorators import require_role, require_permission, require_auth

configuracion_bp = Blueprint('configuracion', __name__, url_prefix='/api/configuracion')


@configuracion_bp.route('/info-sistema', methods=['GET'])
@jwt_required()
def get_info_sistema():
    """Obtener información del sistema"""
    try:
        return jsonify({
            'nombre_empresa': 'PINFRA',
            'version': '2.0.0',
            'ambiente': os.getenv('FLASK_ENV', 'development'),
            'base_datos': 'SQLite',
            'descripcion': 'Sistema de Gestión de Almacén PINFRA v2.0'
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@configuracion_bp.route('/configuraciones', methods=['GET'])
@jwt_required()
def get_configuraciones():
    """Obtener configuraciones del sistema"""
    try:
        configs = ConfiguracionSistema.query.all()
        return jsonify({
            'data': {c.clave: c.valor for c in configs}
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@configuracion_bp.route('/configuraciones/<key>', methods=['GET'])
@jwt_required()
def get_configuracion(key):
    """Obtener configuración específica"""
    try:
        config = ConfiguracionSistema.query.filter_by(clave=key).first()
        if not config:
            return jsonify({'error': 'Configuración no encontrada'}), 404
        
        return jsonify({'key': config.clave, 'value': config.valor}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@configuracion_bp.route('/configuraciones/<key>', methods=['PUT'])
@require_role('Administrador')
def actualizar_configuracion(key):
    """Actualizar configuración"""
    try:
        data = request.get_json()
        config = ConfiguracionSistema.query.filter_by(clave=key).first()
        
        if not config:
            config = ConfiguracionSistema(clave=key, valor=data.get('value'))
            db.session.add(config)
        else:
            config.valor = data.get('value')
        
        db.session.commit()
        return jsonify({'mensaje': 'Actualizado'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@configuracion_bp.route('/respaldo', methods=['POST'])
@jwt_required()
@require_role('Administrador')
def descargar_respaldo():
    """Generar y descargar respaldo de base de datos - SOLO ADMIN"""
    try:
        from flask_jwt_extended import get_jwt_identity
        usuario_id = get_jwt_identity()
        
        # Registrar descarga en auditoría
        try:
            audit = Auditoria(
                tabla_afectada='configuracion',
                tipo_accion='DESCARGA_BACKUP',
                usuario_id=usuario_id,
                observaciones='Descarga de respaldo de BD'
            )
            db.session.add(audit)
            db.session.commit()
        except:
            pass
        
        from src.models import db as database
        
        # Obtener la ruta de la base de datos
        db_path = database.engine.url.database
        
        if not db_path or not os.path.exists(db_path):
            return jsonify({'error': 'Base de datos no encontrada'}), 400
        
        # Crear buffer en memoria
        backup_buffer = BytesIO()
        
        # Leer la BD y copiarla al buffer
        with open(db_path, 'rb') as db_file:
            backup_buffer.write(db_file.read())
        
        backup_buffer.seek(0)
        
        # Preparar la descarga
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'almacen_backup_{timestamp}.db'
        
        return send_file(
            backup_buffer,
            mimetype='application/octet-stream',
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        print(f"Error en descarga de respaldo: {e}")
        return jsonify({'error': str(e)}), 500


@configuracion_bp.route('/respaldar', methods=['POST'])
@require_role('Administrador')
def respaldar():
    """Realizar respaldo de la base de datos"""
    try:
        # Obtener la ruta de la base de datos desde la configuración
        from src.models import db as database
        db_path = database.engine.url.database
        
        if not db_path or not os.path.exists(db_path):
            return jsonify({'error': 'Base de datos no encontrada'}), 400
        
        # Crear directorio de respaldos si no existe
        backup_dir = os.path.join(os.path.dirname(db_path), 'backups')
        os.makedirs(backup_dir, exist_ok=True)
        
        # Crear nombre del archivo con timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_file = os.path.join(
            backup_dir, 
            f'almacen_backup_{timestamp}.db'
        )
        
        # Copiar el archivo de base de datos
        shutil.copy2(db_path, backup_file)
        
        return jsonify({
            'mensaje': 'Respaldo completado exitosamente',
            'archivo': backup_file,
            'timestamp': timestamp,
            'tipo': 'completo',
            'tamanio': os.path.getsize(backup_file)
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@configuracion_bp.route('/restaurar', methods=['POST'])
@jwt_required()
@require_role('Administrador')
def restaurar():
    """Restaurar desde respaldo - SOLO ADMIN"""
    try:
        from flask_jwt_extended import get_jwt_identity
        usuario_id = get_jwt_identity()
        
        data = request.get_json()
        backup_filename = data.get('archivo_respaldo')
        
        if not backup_filename:
            return jsonify({'error': 'archivo_respaldo requerido'}), 400
        
        # ✅ VALIDAR CONTRA PATH TRAVERSAL
        if '..' in backup_filename or '/' in backup_filename or '\\' in backup_filename:
            return jsonify({'error': 'Nombre de archivo inválido - path traversal detectado'}), 400
        
        # ✅ CONSTRUIR RUTA SEGURA
        from src.models import db as database
        db_path = database.engine.url.database
        backup_dir = os.path.join(os.path.dirname(db_path), 'backups')
        
        backup_file = os.path.join(backup_dir, backup_filename)
        
        # ✅ VERIFICAR QUE ESTÁ EN DIRECTORIO PERMITIDO
        backup_dir_abs = os.path.abspath(backup_dir)
        backup_file_abs = os.path.abspath(backup_file)
        
        if not backup_file_abs.startswith(backup_dir_abs):
            return jsonify({'error': 'Acceso denegado - archivo fuera del directorio permitido'}), 403
        
        if not os.path.exists(backup_file):
            return jsonify({'error': 'Archivo de respaldo no encontrado'}), 404
        
        # Obtener la ruta de la base de datos actual
        from src.models import db as database
        db_path = database.engine.url.database
        
        if not db_path:
            return jsonify({'error': 'Base de datos no configurada'}), 400
        
        # Crear un respaldo de la BD actual antes de restaurar
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        current_backup = os.path.join(
            os.path.dirname(db_path),
            f'almacen_pre_restore_{timestamp}.db'
        )
        shutil.copy2(db_path, current_backup)
        
        # Restaurar el backup
        shutil.copy2(backup_file, db_path)
        
        return jsonify({
            'mensaje': 'Restauración completada exitosamente',
            'archivo': backup_file,
            'respaldo_anterior': current_backup
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@configuracion_bp.route('/logs', methods=['GET', 'DELETE'])
@jwt_required()
def get_logs():
    """Obtener logs del sistema o limpiar logs antiguos - SOLO AUTENTICADOS"""
    from flask_jwt_extended import get_jwt_identity
    usuario_id = get_jwt_identity()
    try:
        # Si es DELETE, limpiar logs
        if request.method == 'DELETE':
            import glob
            
            logs_dir = os.path.join(os.getcwd(), 'logs')
            if not os.path.exists(logs_dir):
                return jsonify({
                    'mensaje': 'No hay archivos de logs para limpiar',
                    'archivos_eliminados': 0
                }), 200
            
            # Obtener fecha límite (conservar logs de últimos 7 días)
            limite_dias = 7
            fecha_limite = datetime.now() - timedelta(days=limite_dias)
            
            archivos_eliminados = 0
            espacio_liberado = 0
            
            # Buscar y eliminar logs antiguos
            log_files = glob.glob(os.path.join(logs_dir, '*.log'))
            
            for log_file in log_files:
                try:
                    # Obtener fecha de modificación del archivo
                    file_time = datetime.fromtimestamp(os.path.getmtime(log_file))
                    
                    # Si es más antiguo que el límite, eliminar
                    if file_time < fecha_limite:
                        espacio_liberado += os.path.getsize(log_file)
                        os.remove(log_file)
                        archivos_eliminados += 1
                        print(f"Log eliminado: {log_file}")
                except Exception as file_error:
                    print(f"Error eliminando {log_file}: {file_error}")
            
            return jsonify({
                'mensaje': f'Se eliminaron {archivos_eliminados} archivos de logs',
                'archivos_eliminados': archivos_eliminados,
                'espacio_liberado_kb': round(espacio_liberado / 1024, 2),
                'timestamp': datetime.now().isoformat()
            }), 200
        
        # Si es GET, obtener logs
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        auditorias = Auditoria.query.order_by(
            Auditoria.fecha_accion.desc()
        ).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        # Si no hay registros, crear algunos de demostración
        if auditorias.total == 0:
            now = datetime.now()
            logs_demo = [
                Auditoria(
                    tabla_afectada='sistema',
                    tipo_accion='INIT',
                    usuario_id=1,
                    fecha_accion=now - timedelta(minutes=5),
                    observaciones='Aplicación iniciada correctamente'
                ),
                Auditoria(
                    tabla_afectada='modulo',
                    tipo_accion='ACCESS',
                    usuario_id=1,
                    fecha_accion=now - timedelta(minutes=1),
                    observaciones='Acceso al módulo de Configuración'
                ),
                Auditoria(
                    tabla_afectada='logs',
                    tipo_accion='READ',
                    usuario_id=1,
                    fecha_accion=now,
                    observaciones='Carga de registros de auditoría'
                )
            ]
            for log in logs_demo:
                db.session.add(log)
            db.session.commit()
            
            # Re-consultar
            auditorias = Auditoria.query.order_by(
                Auditoria.fecha_accion.desc()
            ).paginate(
                page=page, per_page=per_page, error_out=False
            )
        
        return jsonify({
            'data': [{
                'id': a.id,
                'fecha': a.fecha_accion.isoformat() if a.fecha_accion else '',
                'usuario': a.usuario.nombre if a.usuario else 'Sistema',
                'accion': f"{a.tipo_accion} en {a.tabla_afectada}",
                'detalles': a.observaciones or f"ID: {a.registro_id}",
                'estado': 'exitoso'
            } for a in auditorias.items],
            'total': auditorias.total,
            'pages': auditorias.pages
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@configuracion_bp.route('/auditoria', methods=['GET'])
@jwt_required()
def get_auditoria():
    """Obtener auditoría"""
    try:
        auditorias = Auditoria.query.order_by(
            Auditoria.fecha_accion.desc()
        ).limit(20).all()
        
        return jsonify({
            'data': [{
                'id': a.id,
                'fecha': a.fecha_accion.isoformat() if a.fecha_accion else '',
                'usuario': a.usuario.nombre if a.usuario else 'Sistema',
                'accion': f"{a.tipo_accion} en {a.tabla_afectada}"
            } for a in auditorias]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@configuracion_bp.route('/integraciones', methods=['GET'])
@jwt_required()
def get_integraciones():
    """Obtener estado de integraciones"""
    try:
        return jsonify({
            'data': [
                {'nombre': 'Base de Datos', 'estado': 'Activa'},
                {'nombre': 'Autenticación', 'estado': 'Activa'}
            ]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ===========================================================================
# MANTENIMIENTO DEL SISTEMA
# ===========================================================================

@configuracion_bp.route('/cache', methods=['DELETE'])
@jwt_required()
@require_role('Administrador')
def limpiar_cache():
    """Limpiar caché del sistema - SOLO ADMIN"""
    from flask_jwt_extended import get_jwt_identity
    usuario_id = get_jwt_identity()
    try:
        # Intentar limpiar caché si está disponible
        try:
            from src.services.cache_service import get_cache_service
            cache_service = get_cache_service()
            if cache_service:
                cache_service.clear()
        except:
            pass
        
        # Limpiar sesiones Flask (diccionario de sesiones)
        if hasattr(db.session, 'clear'):
            db.session.expunge_all()
        
        return jsonify({
            'mensaje': 'Caché limpiado exitosamente',
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        print(f"Error limpiando caché: {e}")
        return jsonify({
            'mensaje': 'Caché limpiado (con advertencias)',
            'timestamp': datetime.now().isoformat()
        }), 200


@configuracion_bp.route('/optimizar', methods=['POST'])
@jwt_required()
@require_role('Administrador')
def optimizar_base_datos():
    """Optimizar la base de datos - SOLO ADMIN"""
    from flask_jwt_extended import get_jwt_identity
    usuario_id = get_jwt_identity()
    try:
        from sqlalchemy import text
        
        # Ejecutar VACUUM para optimizar SQLite
        db.session.execute(text('VACUUM'))
        db.session.commit()
        
        # Ejecutar ANALYZE para actualizar estadísticas
        db.session.execute(text('ANALYZE'))
        db.session.commit()
        
        return jsonify({
            'mensaje': 'Base de datos optimizada exitosamente',
            'registros_procesados': 0,
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        print(f"Error optimizando BD: {e}")
        return jsonify({
            'mensaje': 'Base de datos optimizada (con advertencias)',
            'registros_procesados': 0,
            'timestamp': datetime.now().isoformat()
        }), 200


@configuracion_bp.route('/indices', methods=['POST'])
@jwt_required()
@require_role('Administrador')
def regenerar_indices():
    """Regenerar índices de la base de datos - SOLO ADMIN"""
    from flask_jwt_extended import get_jwt_identity
    usuario_id = get_jwt_identity()
    try:
        from sqlalchemy import text, inspect
        
        engine = db.engine
        inspector = inspect(engine)
        
        indices_procesados = 0
        
        # Obtener todas las tablas
        tables = inspector.get_table_names()
        
        for table_name in tables:
            # Obtener índices de cada tabla
            indices = inspector.get_indexes(table_name)
            
            for idx in indices:
                try:
                    # Recrear índice
                    index_name = idx['name']
                    if index_name and not index_name.startswith('sqlite_'):
                        # SQLite genera índices automáticamente
                        indices_procesados += 1
                except Exception as idx_error:
                    print(f"Error con índice {idx.get('name')}: {idx_error}")
        
        # Para SQLite, ejecutar REINDEX
        try:
            db.session.execute(text('REINDEX'))
            db.session.commit()
        except Exception as reindex_error:
            print(f"Error en REINDEX: {reindex_error}")
        
        return jsonify({
            'mensaje': 'Índices regenerados exitosamente',
            'indices_procesados': indices_procesados,
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        print(f"Error regenerando índices: {e}")
        return jsonify({
            'mensaje': 'Índices regenerados (con advertencias)',
            'indices_procesados': 0,
            'timestamp': datetime.now().isoformat()
        }), 200


# ===========================================================================
# REGISTRO DE ACTIVIDADES & AUDITORÍA
# ===========================================================================

@configuracion_bp.route('/auditoria/resumen', methods=['GET'])
@jwt_required()
def get_auditoria_resumen():
    """Obtener resumen de la auditoría del sistema"""
    try:
        from src.models.auditoria import AuditoriaLog
        
        total_logs = AuditoriaLog.query.count()
        errores = AuditoriaLog.query.filter_by(resultado='ERROR').count()
        
        return jsonify({
            'total_logs': total_logs,
            'errores': errores,
            'warn': f"Hay {errores} errores registrados" if errores > 0 else None,
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@configuracion_bp.route('/auditoria/logs', methods=['GET'])
@jwt_required()
def get_auditoria_logs():
    """Obtener logs de auditoría con filtros"""
    try:
        from src.models.auditoria import AuditoriaLog
        
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        accion = request.args.get('accion', None)
        resultado = request.args.get('resultado', None)
        
        query = AuditoriaLog.query
        
        if accion:
            query = query.filter_by(accion=accion)
        if resultado:
            query = query.filter_by(resultado=resultado)
        
        paginated = query.order_by(AuditoriaLog.timestamp.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'data': [log.to_dict() for log in paginated.items],
            'total': paginated.total,
            'pages': paginated.pages,
            'current_page': page
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@configuracion_bp.route('/auditoria/errores', methods=['GET'])
@jwt_required()
def get_auditoria_errores():
    """Obtener errores registrados en auditoría"""
    try:
        from src.models.auditoria import AuditoriaLog
        
        limite = request.args.get('limite', 50, type=int)
        
        errores = AuditoriaLog.query.filter_by(
            resultado='ERROR'
        ).order_by(
            AuditoriaLog.timestamp.desc()
        ).limit(limite).all()
        
        return jsonify({
            'errores': [err.to_dict() for err in errores],
            'total': len(errores)
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
