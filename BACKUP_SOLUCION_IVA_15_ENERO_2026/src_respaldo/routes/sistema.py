"""
API de Sistema - Salud y Monitoreo
Endpoints para monitorear el estado del sistema
"""
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from datetime import datetime
import os
from src.models import db
from src.models.usuarios import Usuario
from src.models.inventario import Producto
from src.models.requisiciones import Requisicion
from src.models.compras import OrdenCompra
from src.models.auditoria import AuditoriaLog
import logging

logger = logging.getLogger(__name__)

sistema_bp = Blueprint('sistema', __name__, url_prefix='/api/sistema')

# Tiempo de inicio del servidor
_start_time = datetime.utcnow()


@sistema_bp.route('/salud', methods=['GET'])
@jwt_required()
def get_sistema_salud():
    """Obtener estado de salud del sistema"""
    try:
        # Calcular uptime
        uptime = datetime.utcnow() - _start_time
        uptime_str = f"{uptime.days}d {uptime.seconds // 3600}h {(uptime.seconds % 3600) // 60}m"
        
        # Status de BD
        try:
            db_count = db.session.execute('SELECT 1').scalar()
            db_status = 'CONECTADO' if db_count else 'DESCONECTADO'
        except:
            db_status = 'DESCONECTADO'
        
        # Contar registros
        try:
            usuarios_count = Usuario.query.count()
            productos_count = Producto.query.count()
            requisiciones_count = Requisicion.query.count()
            ordenes_count = OrdenCompra.query.count()
            errores_count = AuditoriaLog.query.filter_by(resultado='ERROR').count()
        except:
            usuarios_count = productos_count = requisiciones_count = ordenes_count = errores_count = 0
        
        status_general = 'SALUDABLE' if errores_count < 10 else 'CON_PROBLEMAS' if errores_count < 50 else 'CRÍTICO'
        
        return jsonify({
            'status': status_general,
            'timestamp': datetime.utcnow().isoformat(),
            'uptime': uptime_str,
            'database': {
                'status': db_status,
                'usuarios': usuarios_count,
                'productos': productos_count,
                'requisiciones': requisiciones_count,
                'ordenes_compra': ordenes_count,
                'errores_recientes': errores_count
            },
            'version': '2.5.0',
            'ambiente': os.getenv('FLASK_ENV', 'development')
        }), 200
    except Exception as e:
        logger.error(f"Error en salud del sistema: {e}")
        return jsonify({
            'status': 'ERROR',
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500


@sistema_bp.route('/estadisticas', methods=['GET'])
@jwt_required()
def get_estadisticas():
    """Obtener estadísticas del sistema"""
    try:
        # Contar registros por tabla
        usuarios = Usuario.query.count()
        productos = Producto.query.count()
        requisiciones = Requisicion.query.count()
        ordenes = OrdenCompra.query.count()
        
        # Logs de auditoría
        total_acciones = AuditoriaLog.query.count()
        errores = AuditoriaLog.query.filter_by(resultado='ERROR').count()
        
        # Acciones más frecuentes
        from sqlalchemy import func
        acciones = db.session.query(
            AuditoriaLog.accion,
            func.count(AuditoriaLog.id).label('count')
        ).group_by(AuditoriaLog.accion).order_by(
            func.count(AuditoriaLog.id).desc()
        ).limit(10).all()
        
        return jsonify({
            'inventario': {
                'usuarios': usuarios,
                'productos': productos,
                'requisiciones': requisiciones,
                'ordenes_compra': ordenes
            },
            'auditoria': {
                'total_acciones': total_acciones,
                'errores': errores,
                'acciones_top': [{'accion': a, 'count': c} for a, c in acciones]
            },
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Error obteniendo estadísticas: {e}")
        return jsonify({'error': str(e)}), 500


@sistema_bp.route('/logs-recientes', methods=['GET'])
@jwt_required()
def get_logs_recientes():
    """Obtener logs de auditoría recientes"""
    try:
        limite = request.args.get('limite', 20, type=int)
        
        logs = AuditoriaLog.query.order_by(
            AuditoriaLog.timestamp.desc()
        ).limit(limite).all()
        
        return jsonify({
            'logs': [log.to_dict() for log in logs],
            'total': len(logs),
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except Exception as e:
        logger.error(f"Error obteniendo logs recientes: {e}")
        return jsonify({'error': str(e)}), 500


@sistema_bp.route('/version', methods=['GET'])
def get_version():
    """Obtener versión del sistema"""
    return jsonify({
        'version': '2.5.0',
        'nombre': 'Almacén PINFRA',
        'ambiente': os.getenv('FLASK_ENV', 'development'),
        'timestamp': datetime.utcnow().isoformat()
    }), 200
