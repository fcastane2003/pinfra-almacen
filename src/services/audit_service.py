"""
Sistema centralizado de logging y auditoría
Permite registrar todas las acciones en la BD con un decorador simple
"""
from functools import wraps
from datetime import datetime
from flask import request, g
from src.models.auditoria import AuditoriaLog
from src.models import db
import logging
import time

logger = logging.getLogger(__name__)


class SystemLogger:
    """Sistema centralizado de logging y auditoría"""
    
    @staticmethod
    def log_action(accion, tabla=None, resultado='SUCCESS', descripcion=None, 
                   detalles=None, registro_id=None, registros_afectados=1):
        """
        Registrar una acción en la auditoría
        
        Args:
            accion: CREATE, UPDATE, DELETE, LOGIN, EXPORT, etc.
            tabla: Tabla afectada (opcional)
            resultado: SUCCESS, ERROR, WARNING
            descripcion: Descripción de la acción
            detalles: Datos adicionales (dict)
            registro_id: ID del registro afectado
            registros_afectados: Cantidad de registros modificados
        """
        try:
            usuario_id = getattr(g, 'usuario_id', None)
            usuario_nombre = getattr(g, 'usuario_nombre', None)
            ip_cliente = request.remote_addr if request else 'UNKNOWN'
            user_agent = request.user_agent.string if request else 'UNKNOWN'
            metodo_http = request.method if request else 'UNKNOWN'
            endpoint = request.endpoint if request else 'UNKNOWN'
            
            log = AuditoriaLog(
                usuario_id=usuario_id,
                usuario_nombre=usuario_nombre,
                accion=accion,
                tabla=tabla,
                registro_id=registro_id,
                resultado=resultado,
                descripcion=descripcion,
                detalles=detalles or {},
                ip_cliente=ip_cliente,
                user_agent=user_agent,
                metodo_http=metodo_http,
                endpoint=endpoint,
                registros_afectados=registros_afectados
            )
            
            db.session.add(log)
            db.session.commit()
            
            logger.info(f"✅ Auditoría: {accion} en {tabla} - {resultado}")
            return log
        except Exception as e:
            logger.error(f"❌ Error al registrar auditoría: {str(e)}")
            try:
                db.session.rollback()
            except:
                pass
            return None
    
    @staticmethod
    def log_error(accion, error_message, tabla=None, descripcion=None, detalles=None):
        """Registrar un error en auditoría"""
        try:
            usuario_id = getattr(g, 'usuario_id', None)
            usuario_nombre = getattr(g, 'usuario_nombre', None)
            ip_cliente = request.remote_addr if request else 'UNKNOWN'
            
            log = AuditoriaLog(
                usuario_id=usuario_id,
                usuario_nombre=usuario_nombre,
                accion=accion,
                tabla=tabla,
                resultado='ERROR',
                descripcion=descripcion or 'Error detectado',
                error_message=str(error_message)[:255],
                detalles=detalles or {},
                ip_cliente=ip_cliente,
                endpoint=request.endpoint if request else 'UNKNOWN',
                metodo_http=request.method if request else 'UNKNOWN'
            )
            
            db.session.add(log)
            db.session.commit()
            
            logger.error(f"❌ Error registrado: {accion} - {error_message}")
            return log
        except Exception as e:
            logger.error(f"❌ Error al registrar error de auditoría: {str(e)}")
            try:
                db.session.rollback()
            except:
                pass
            return None


def log_action(accion, tabla=None, descripcion=None):
    """
    Decorador para registrar acciones automáticamente
    
    Ejemplo:
        @log_action('CREATE', tabla='productos', descripcion='Crear nuevo producto')
        def crear_producto():
            return APIResponse.created({...})
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            start_time = time.time()
            resultado = 'SUCCESS'
            error_msg = None
            registros_afectados = 1
            
            try:
                # Ejecutar función
                response = f(*args, **kwargs)
                
                # Calcular duración
                duracion_ms = int((time.time() - start_time) * 1000)
                
                # Registrar
                try:
                    usuario_id = getattr(g, 'usuario_id', None)
                    usuario_nombre = getattr(g, 'usuario_nombre', None)
                    ip_cliente = request.remote_addr if request else 'UNKNOWN'
                    
                    log = AuditoriaLog(
                        usuario_id=usuario_id,
                        usuario_nombre=usuario_nombre,
                        accion=accion,
                        tabla=tabla,
                        resultado=resultado,
                        descripcion=descripcion,
                        detalles={'response_type': str(type(response).__name__)},
                        ip_cliente=ip_cliente,
                        user_agent=request.user_agent.string if request else 'UNKNOWN',
                        metodo_http=request.method if request else 'UNKNOWN',
                        endpoint=request.endpoint if request else 'UNKNOWN',
                        duracion_ms=duracion_ms,
                        registros_afectados=registros_afectados
                    )
                    db.session.add(log)
                    db.session.commit()
                except Exception as log_error:
                    logger.warning(f"⚠️ No se pudo registrar auditoría: {log_error}")
                    try:
                        db.session.rollback()
                    except:
                        pass
                
                return response
            
            except Exception as e:
                duracion_ms = int((time.time() - start_time) * 1000)
                error_msg = str(e)[:255]
                
                # Registrar error
                try:
                    usuario_id = getattr(g, 'usuario_id', None)
                    usuario_nombre = getattr(g, 'usuario_nombre', None)
                    ip_cliente = request.remote_addr if request else 'UNKNOWN'
                    
                    log = AuditoriaLog(
                        usuario_id=usuario_id,
                        usuario_nombre=usuario_nombre,
                        accion=accion,
                        tabla=tabla,
                        resultado='ERROR',
                        descripcion=descripcion,
                        error_message=error_msg,
                        ip_cliente=ip_cliente,
                        user_agent=request.user_agent.string if request else 'UNKNOWN',
                        metodo_http=request.method if request else 'UNKNOWN',
                        endpoint=request.endpoint if request else 'UNKNOWN',
                        duracion_ms=duracion_ms
                    )
                    db.session.add(log)
                    db.session.commit()
                except Exception as log_error:
                    logger.warning(f"⚠️ No se pudo registrar error en auditoría: {log_error}")
                    try:
                        db.session.rollback()
                    except:
                        pass
                
                raise e
        
        return decorated_function
    return decorator


# Funciones auxiliares
def get_auditoria_resumen():
    """Obtener resumen de auditoría del sistema"""
    try:
        total_logs = AuditoriaLog.query.count()
        errores = AuditoriaLog.query.filter_by(resultado='ERROR').count()
        usuarios_unicos = db.session.query(
            AuditoriaLog.usuario_id
        ).distinct().count()
        
        acciones = db.session.query(
            AuditoriaLog.accion,
            db.func.count(AuditoriaLog.id).label('count')
        ).group_by(AuditoriaLog.accion).all()
        
        return {
            'total_logs': total_logs,
            'errores': errores,
            'usuarios_unicos': usuarios_unicos,
            'acciones': {accion: count for accion, count in acciones}
        }
    except Exception as e:
        logger.error(f"Error obteniendo resumen auditoría: {e}")
        return None


def limpiar_auditoria_antigua(dias=90):
    """Limpiar logs de auditoría más antiguos que X días"""
    try:
        from datetime import timedelta
        fecha_limite = datetime.utcnow() - timedelta(days=dias)
        deleted = db.session.query(AuditoriaLog).filter(
            AuditoriaLog.timestamp < fecha_limite
        ).delete()
        db.session.commit()
        logger.info(f"✅ Limpiada auditoría: {deleted} registros eliminados")
        return deleted
    except Exception as e:
        logger.error(f"Error limpiando auditoría: {e}")
        return 0
