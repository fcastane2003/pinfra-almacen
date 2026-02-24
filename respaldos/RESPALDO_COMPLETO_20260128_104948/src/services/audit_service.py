"""
Sistema centralizado de logging y auditoría - TAREA 6
Almacén PINFRA v2.0

Proporciona:
- Registro automático de cambios en OCs, Requisiciones y Facturas
- Decoradores para capturar automáticamente cambios
- Endpoints para consultar historial de auditoría
- Integración con la tabla AuditoriaLog
"""

from functools import wraps
from datetime import datetime, timedelta
from flask import request, g
from src.models.auditoria import AuditoriaLog
from src.models import db
import logging
import time
import json

logger = logging.getLogger(__name__)


class SystemLogger:
    """Sistema centralizado de logging y auditoría"""

    @staticmethod
    def log_action(
        accion,
        tabla=None,
        resultado="SUCCESS",
        descripcion=None,
        detalles=None,
        registro_id=None,
        registros_afectados=1,
    ):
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
            usuario_id = getattr(g, "usuario_id", None)
            usuario_nombre = getattr(g, "usuario_nombre", None)
            ip_cliente = request.remote_addr if request else "UNKNOWN"
            user_agent = request.user_agent.string if request else "UNKNOWN"
            metodo_http = request.method if request else "UNKNOWN"
            endpoint = request.endpoint if request else "UNKNOWN"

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
                registros_afectados=registros_afectados,
            )

            db.session.add(log)
            db.session.commit()

            logger.info(f"[OK] Auditoría: {accion} en {tabla} - {resultado}")
            return log
        except Exception as e:
            logger.error(f"[ERROR] Error al registrar auditoría: {str(e)}")
            try:
                db.session.rollback()
            except:
                pass
            return None

    @staticmethod
    def log_error(accion, error_message, tabla=None, descripcion=None, detalles=None):
        """Registrar un error en auditoría"""
        try:
            usuario_id = getattr(g, "usuario_id", None)
            usuario_nombre = getattr(g, "usuario_nombre", None)
            ip_cliente = request.remote_addr if request else "UNKNOWN"

            log = AuditoriaLog(
                usuario_id=usuario_id,
                usuario_nombre=usuario_nombre,
                accion=accion,
                tabla=tabla,
                resultado="ERROR",
                descripcion=descripcion or "Error detectado",
                error_message=str(error_message)[:255],
                detalles=detalles or {},
                ip_cliente=ip_cliente,
                endpoint=request.endpoint if request else "UNKNOWN",
                metodo_http=request.method if request else "UNKNOWN",
            )

            db.session.add(log)
            db.session.commit()

            logger.error(f"[ERROR] Error registrado: {accion} - {error_message}")
            return log
        except Exception as e:
            logger.error(f"[ERROR] Error al registrar error de auditoría: {str(e)}")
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
            resultado = "SUCCESS"
            error_msg = None
            registros_afectados = 1

            try:
                # Ejecutar función
                response = f(*args, **kwargs)

                # Calcular duración
                duracion_ms = int((time.time() - start_time) * 1000)

                # Registrar
                try:
                    usuario_id = getattr(g, "usuario_id", None)
                    usuario_nombre = getattr(g, "usuario_nombre", None)
                    ip_cliente = request.remote_addr if request else "UNKNOWN"

                    log = AuditoriaLog(
                        usuario_id=usuario_id,
                        usuario_nombre=usuario_nombre,
                        accion=accion,
                        tabla=tabla,
                        resultado=resultado,
                        descripcion=descripcion,
                        detalles={"response_type": str(type(response).__name__)},
                        ip_cliente=ip_cliente,
                        user_agent=request.user_agent.string if request else "UNKNOWN",
                        metodo_http=request.method if request else "UNKNOWN",
                        endpoint=request.endpoint if request else "UNKNOWN",
                        duracion_ms=duracion_ms,
                        registros_afectados=registros_afectados,
                    )
                    db.session.add(log)
                    db.session.commit()
                except Exception as log_error:
                    logger.warning(
                        f"[WARN] No se pudo registrar auditoría: {log_error}"
                    )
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
                    usuario_id = getattr(g, "usuario_id", None)
                    usuario_nombre = getattr(g, "usuario_nombre", None)
                    ip_cliente = request.remote_addr if request else "UNKNOWN"

                    log = AuditoriaLog(
                        usuario_id=usuario_id,
                        usuario_nombre=usuario_nombre,
                        accion=accion,
                        tabla=tabla,
                        resultado="ERROR",
                        descripcion=descripcion,
                        error_message=error_msg,
                        ip_cliente=ip_cliente,
                        user_agent=request.user_agent.string if request else "UNKNOWN",
                        metodo_http=request.method if request else "UNKNOWN",
                        endpoint=request.endpoint if request else "UNKNOWN",
                        duracion_ms=duracion_ms,
                    )
                    db.session.add(log)
                    db.session.commit()
                except Exception as log_error:
                    logger.warning(
                        f"[WARN] No se pudo registrar error en auditoría: {log_error}"
                    )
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
        errores = AuditoriaLog.query.filter_by(resultado="ERROR").count()
        usuarios_unicos = db.session.query(AuditoriaLog.usuario_id).distinct().count()

        acciones = (
            db.session.query(
                AuditoriaLog.accion, db.func.count(AuditoriaLog.id).label("count")
            )
            .group_by(AuditoriaLog.accion)
            .all()
        )

        return {
            "total_logs": total_logs,
            "errores": errores,
            "usuarios_unicos": usuarios_unicos,
            "acciones": {accion: count for accion, count in acciones},
        }
    except Exception as e:
        logger.error(f"Error obteniendo resumen auditoría: {e}")
        return None


def limpiar_auditoria_antigua(dias=90):
    """Limpiar logs de auditoría más antiguos que X días"""
    try:
        fecha_limite = datetime.utcnow() - timedelta(days=dias)
        deleted = (
            db.session.query(AuditoriaLog)
            .filter(AuditoriaLog.timestamp < fecha_limite)
            .delete()
        )
        db.session.commit()
        logger.info(f"[OK] Limpiada auditoría: {deleted} registros eliminados")
        return deleted
    except Exception as e:
        logger.error(f"Error limpiando auditoría: {e}")
        return 0


# ============================================================================
# MÉTODOS ESPECIALIZADOS PARA TASK 6 - Auditoría de Cambios
# ============================================================================


class AuditService:
    """Servicio especializado de auditoría para requisiciones, OCs y facturas"""

    @staticmethod
    def registrar_cambio_requisicion(
        requisicion_id,
        estado_anterior,
        estado_nuevo,
        usuario_id=None,
        observaciones=None,
        valores_anterior=None,
        valores_nuevo=None,
    ):
        """Registra cambio de estado en requisición"""
        usuario_id = usuario_id or getattr(g, "usuario_id", None)
        descripcion = (
            f"Requisición #{requisicion_id}: {estado_anterior} → {estado_nuevo}"
        )

        detalles = {
            "estado_anterior": estado_anterior,
            "estado_nuevo": estado_nuevo,
            "observaciones": observaciones,
        }

        if valores_anterior:
            detalles["valores_anterior"] = valores_anterior
        if valores_nuevo:
            detalles["valores_nuevo"] = valores_nuevo

        return SystemLogger.log_action(
            accion="UPDATE",
            tabla="requisiciones",
            resultado="SUCCESS",
            descripcion=descripcion,
            detalles=detalles,
            registro_id=requisicion_id,
            registros_afectados=1,
        )

    @staticmethod
    def registrar_cambio_orden_compra(
        orden_id,
        estado_anterior,
        estado_nuevo,
        usuario_id=None,
        observaciones=None,
        valores_anterior=None,
        valores_nuevo=None,
    ):
        """Registra cambio de estado en orden de compra"""
        usuario_id = usuario_id or getattr(g, "usuario_id", None)
        descripcion = f"Orden de Compra #{orden_id}: {estado_anterior} → {estado_nuevo}"

        detalles = {
            "estado_anterior": estado_anterior,
            "estado_nuevo": estado_nuevo,
            "observaciones": observaciones,
        }

        if valores_anterior:
            detalles["valores_anterior"] = valores_anterior
        if valores_nuevo:
            detalles["valores_nuevo"] = valores_nuevo

        return SystemLogger.log_action(
            accion="UPDATE",
            tabla="ordenes_compra",
            resultado="SUCCESS",
            descripcion=descripcion,
            detalles=detalles,
            registro_id=orden_id,
            registros_afectados=1,
        )

    @staticmethod
    def registrar_cambio_factura(
        factura_id,
        accion_tipo,
        descripcion,
        usuario_id=None,
        detalles=None,
        valores_anterior=None,
        valores_nuevo=None,
    ):
        """Registra cambio en factura"""
        usuario_id = usuario_id or getattr(g, "usuario_id", None)

        det = detalles or {}
        if valores_anterior:
            det["valores_anterior"] = valores_anterior
        if valores_nuevo:
            det["valores_nuevo"] = valores_nuevo

        return SystemLogger.log_action(
            accion=accion_tipo,
            tabla="facturas",
            resultado="SUCCESS",
            descripcion=descripcion,
            detalles=det,
            registro_id=factura_id,
            registros_afectados=1,
        )

    @staticmethod
    def obtener_historial_requisicion(requisicion_id, limite=50):
        """Obtiene el historial completo de cambios de una requisición"""
        logs = (
            AuditoriaLog.query.filter(
                (AuditoriaLog.tabla == "requisiciones")
                & (AuditoriaLog.registro_id == requisicion_id)
            )
            .order_by(AuditoriaLog.timestamp.desc())
            .limit(limite)
            .all()
        )

        return [log.to_dict() for log in logs]

    @staticmethod
    def obtener_historial_orden_compra(orden_id, limite=50):
        """Obtiene el historial completo de cambios de una OC"""
        logs = (
            AuditoriaLog.query.filter(
                (AuditoriaLog.tabla == "ordenes_compra")
                & (AuditoriaLog.registro_id == orden_id)
            )
            .order_by(AuditoriaLog.timestamp.desc())
            .limit(limite)
            .all()
        )

        return [log.to_dict() for log in logs]

    @staticmethod
    def obtener_historial_factura(factura_id, limite=50):
        """Obtiene el historial completo de cambios de una factura"""
        logs = (
            AuditoriaLog.query.filter(
                (AuditoriaLog.tabla == "facturas")
                & (AuditoriaLog.registro_id == factura_id)
            )
            .order_by(AuditoriaLog.timestamp.desc())
            .limit(limite)
            .all()
        )

        return [log.to_dict() for log in logs]

    @staticmethod
    def obtener_por_usuario(usuario_id, tabla=None, limite=100):
        """Obtiene acciones realizadas por un usuario específico"""
        query = AuditoriaLog.query.filter_by(usuario_id=usuario_id)

        if tabla:
            query = query.filter_by(tabla=tabla)

        logs = query.order_by(AuditoriaLog.timestamp.desc()).limit(limite).all()
        return [log.to_dict() for log in logs]

    @staticmethod
    def obtener_por_tabla(tabla, limite=100):
        """Obtiene todos los cambios en una tabla específica"""
        logs = (
            AuditoriaLog.query.filter_by(tabla=tabla)
            .order_by(AuditoriaLog.timestamp.desc())
            .limit(limite)
            .all()
        )

        return [log.to_dict() for log in logs]

    @staticmethod
    def obtener_cambios_rango_fechas(
        fecha_inicio, fecha_fin, tabla=None, usuario_id=None
    ):
        """Obtiene cambios en un rango de fechas"""
        query = AuditoriaLog.query.filter(
            (AuditoriaLog.timestamp >= fecha_inicio)
            & (AuditoriaLog.timestamp <= fecha_fin)
        )

        if tabla:
            query = query.filter_by(tabla=tabla)
        if usuario_id:
            query = query.filter_by(usuario_id=usuario_id)

        logs = query.order_by(AuditoriaLog.timestamp.desc()).all()
        return [log.to_dict() for log in logs]

    @staticmethod
    def estadisticas_auditoria(dias=30):
        """Obtiene estadísticas de auditoría del último período"""
        fecha_inicio = datetime.utcnow() - timedelta(days=dias)

        total_logs = AuditoriaLog.query.filter(
            AuditoriaLog.timestamp >= fecha_inicio
        ).count()

        errores = AuditoriaLog.query.filter(
            (AuditoriaLog.timestamp >= fecha_inicio)
            & (AuditoriaLog.resultado == "ERROR")
        ).count()

        # Acciones por tipo
        acciones = (
            db.session.query(
                AuditoriaLog.accion, db.func.count(AuditoriaLog.id).label("cantidad")
            )
            .filter(AuditoriaLog.timestamp >= fecha_inicio)
            .group_by(AuditoriaLog.accion)
            .all()
        )

        # Usuarios más activos
        usuarios_activos = (
            db.session.query(
                AuditoriaLog.usuario_nombre,
                db.func.count(AuditoriaLog.id).label("cantidad"),
            )
            .filter(AuditoriaLog.timestamp >= fecha_inicio)
            .group_by(AuditoriaLog.usuario_nombre)
            .order_by(db.func.count(AuditoriaLog.id).desc())
            .limit(5)
            .all()
        )

        # Tablas más modificadas
        tablas_modificadas = (
            db.session.query(
                AuditoriaLog.tabla, db.func.count(AuditoriaLog.id).label("cantidad")
            )
            .filter(AuditoriaLog.timestamp >= fecha_inicio)
            .group_by(AuditoriaLog.tabla)
            .order_by(db.func.count(AuditoriaLog.id).desc())
            .all()
        )

        return {
            "periodo_dias": dias,
            "total_logs": total_logs,
            "errores": errores,
            "tasa_error_pct": round(
                (errores / total_logs * 100) if total_logs > 0 else 0, 2
            ),
            "acciones": {accion: cantidad for accion, cantidad in acciones},
            "usuarios_top": [
                {"nombre": nombre, "acciones": cantidad}
                for nombre, cantidad in usuarios_activos
            ],
            "tablas_modificadas": [
                {"tabla": tabla, "cambios": cantidad}
                for tabla, cantidad in tablas_modificadas
            ],
        }

    @staticmethod
    def obtener_errores_recientes(limite=20):
        """Obtiene los errores registrados más recientemente"""
        logs = (
            AuditoriaLog.query.filter_by(resultado="ERROR")
            .order_by(AuditoriaLog.timestamp.desc())
            .limit(limite)
            .all()
        )

        return [log.to_dict() for log in logs]
