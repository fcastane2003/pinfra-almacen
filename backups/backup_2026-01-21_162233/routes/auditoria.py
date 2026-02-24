"""
Rutas de Auditoría - TASK 6
Almacén PINFRA v2.0

Endpoints:
- GET /api/auditoria/requisiciones/<id> - Historial de requisición
- GET /api/auditoria/ordenes/<id> - Historial de orden de compra
- GET /api/auditoria/facturas/<id> - Historial de factura
- GET /api/auditoria/usuario/<id> - Acciones de usuario
- GET /api/auditoria/tabla/<nombre> - Cambios en tabla
- GET /api/auditoria/rango-fechas - Cambios en rango de fechas
- GET /api/auditoria/estadisticas - Estadísticas de auditoría
- GET /api/auditoria/errores - Errores recientes
"""

from flask import Blueprint, request, jsonify, g
from flask_restful import Api, Resource, abort
from datetime import datetime, timedelta
from functools import wraps
from flask_jwt_extended import jwt_required

from src.services.audit_service import AuditService
from src.models.auditoria import AuditoriaLog
from src.models import db
from src.utils.auth_decorators import require_role, jwt_required_flexible

# Crear blueprint
auditoria_bp = Blueprint("auditoria", __name__, url_prefix="/api/auditoria")
api = Api(auditoria_bp)


def require_admin_or_supervisor():
    """Decorator para requerir permisos de admin o supervisor para auditoría"""

    def decorator(f):
        @wraps(f)
        @jwt_required()
        def wrapper(*args, **kwargs):
            usuario = g.usuario
            # Admin y Supervisor pueden ver auditoría
            if usuario.rol.nombre not in ["Admin", "Supervisor"]:
                abort(403, description="Requiere permisos de Admin o Supervisor")
            return f(*args, **kwargs)

        return wrapper

    return decorator


class RequisicionHistorial(Resource):
    """Historial de auditoría de una requisición"""

    @require_admin_or_supervisor()
    def get(self, requisicion_id):
        """Obtiene el historial de cambios de una requisición"""
        try:
            historial = AuditService.obtener_historial_requisicion(
                requisicion_id, limite=request.args.get("limite", 50, type=int)
            )

            return {
                "success": True,
                "requisicion_id": requisicion_id,
                "total": len(historial),
                "cambios": historial,
            }, 200

        except Exception as e:
            return {"success": False, "error": str(e)}, 500


class OrdenCompraHistorial(Resource):
    """Historial de auditoría de una orden de compra"""

    @require_admin_or_supervisor()
    def get(self, orden_id):
        """Obtiene el historial de cambios de una orden de compra"""
        try:
            historial = AuditService.obtener_historial_orden_compra(
                orden_id, limite=request.args.get("limite", 50, type=int)
            )

            return {
                "success": True,
                "orden_id": orden_id,
                "total": len(historial),
                "cambios": historial,
            }, 200

        except Exception as e:
            return {"success": False, "error": str(e)}, 500


class FacturaHistorial(Resource):
    """Historial de auditoría de una factura"""

    @require_admin_or_supervisor()
    def get(self, factura_id):
        """Obtiene el historial de cambios de una factura"""
        try:
            historial = AuditService.obtener_historial_factura(
                factura_id, limite=request.args.get("limite", 50, type=int)
            )

            return {
                "success": True,
                "factura_id": factura_id,
                "total": len(historial),
                "cambios": historial,
            }, 200

        except Exception as e:
            return {"success": False, "error": str(e)}, 500


class UsuarioAcciones(Resource):
    """Acciones realizadas por un usuario"""

    @require_admin_or_supervisor()
    def get(self, usuario_id):
        """Obtiene todas las acciones de un usuario"""
        try:
            tabla = request.args.get("tabla")
            limite = request.args.get("limite", 100, type=int)

            acciones = AuditService.obtener_por_usuario(
                usuario_id, tabla=tabla, limite=limite
            )

            return {
                "success": True,
                "usuario_id": usuario_id,
                "total": len(acciones),
                "acciones": acciones,
            }, 200

        except Exception as e:
            return {"success": False, "error": str(e)}, 500


class TablaHistorial(Resource):
    """Cambios en una tabla específica"""

    @require_admin_or_supervisor()
    def get(self, tabla):
        """Obtiene todos los cambios en una tabla"""
        try:
            limite = request.args.get("limite", 100, type=int)

            cambios = AuditService.obtener_por_tabla(tabla, limite=limite)

            return {
                "success": True,
                "tabla": tabla,
                "total": len(cambios),
                "cambios": cambios,
            }, 200

        except Exception as e:
            return {"success": False, "error": str(e)}, 500


class RangoFechasAuditoria(Resource):
    """Cambios en un rango de fechas"""

    @require_admin_or_supervisor()
    def get(self):
        """Obtiene cambios en un rango de fechas"""
        try:
            fecha_inicio_str = request.args.get("fecha_inicio")
            fecha_fin_str = request.args.get("fecha_fin")
            tabla = request.args.get("tabla")
            usuario_id = request.args.get("usuario_id", type=int)

            # Validar parámetros
            if not fecha_inicio_str or not fecha_fin_str:
                return {
                    "success": False,
                    "error": "Se requieren fecha_inicio y fecha_fin",
                }, 400

            # Parsear fechas
            try:
                fecha_inicio = datetime.fromisoformat(fecha_inicio_str)
                fecha_fin = datetime.fromisoformat(fecha_fin_str)
            except:
                return {
                    "success": False,
                    "error": "Formato de fecha inválido. Use ISO format: YYYY-MM-DD",
                }, 400

            cambios = AuditService.obtener_cambios_rango_fechas(
                fecha_inicio, fecha_fin, tabla=tabla, usuario_id=usuario_id
            )

            return {
                "success": True,
                "fecha_inicio": fecha_inicio.isoformat(),
                "fecha_fin": fecha_fin.isoformat(),
                "tabla": tabla,
                "usuario_id": usuario_id,
                "total": len(cambios),
                "cambios": cambios,
            }, 200

        except Exception as e:
            return {"success": False, "error": str(e)}, 500


class EstadisticasAuditoria(Resource):
    """Estadísticas de auditoría"""

    @require_admin_or_supervisor()
    def get(self):
        """Obtiene estadísticas de auditoría"""
        try:
            dias = request.args.get("dias", 30, type=int)

            stats = AuditService.estadisticas_auditoria(dias=dias)

            return {"success": True, "estadisticas": stats}, 200

        except Exception as e:
            return {"success": False, "error": str(e)}, 500


class ErroresRecientes(Resource):
    """Errores registrados recientemente"""

    @require_admin_or_supervisor()
    def get(self):
        """Obtiene los errores recientes"""
        try:
            limite = request.args.get("limite", 20, type=int)

            errores = AuditService.obtener_errores_recientes(limite=limite)

            return {"success": True, "total": len(errores), "errores": errores}, 200

        except Exception as e:
            return {"success": False, "error": str(e)}, 500


# Registrar recursos
api.add_resource(
    RequisicionHistorial,
    "/requisiciones/<int:requisicion_id>",
    endpoint="requisicion_historial",
)

api.add_resource(
    OrdenCompraHistorial, "/ordenes/<int:orden_id>", endpoint="orden_compra_historial"
)

api.add_resource(
    FacturaHistorial, "/facturas/<int:factura_id>", endpoint="factura_historial"
)

api.add_resource(
    UsuarioAcciones, "/usuario/<int:usuario_id>", endpoint="usuario_acciones"
)

api.add_resource(TablaHistorial, "/tabla/<string:tabla>", endpoint="tabla_historial")

api.add_resource(
    RangoFechasAuditoria, "/rango-fechas", endpoint="rango_fechas_auditoria"
)

api.add_resource(
    EstadisticasAuditoria, "/estadisticas", endpoint="estadisticas_auditoria"
)

api.add_resource(ErroresRecientes, "/errores", endpoint="errores_recientes")
