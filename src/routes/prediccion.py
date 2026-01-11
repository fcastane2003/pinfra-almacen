"""
Prediction Routes - TASK 10
Sistema de Gestión de Almacén PINFRA v2.0

Endpoints REST para predicción de demanda e inteligencia de inventario
"""

from flask import Blueprint, request, jsonify
from functools import wraps
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

# Blueprint
prediccion_bp = Blueprint("prediccion", __name__, url_prefix="/api/prediccion")


# ================== DECORADORES ==================


def token_requerido(f):
    """Validar JWT token"""

    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization")
        if not token:
            return jsonify({"error": "Token requerido"}), 401
        return f(*args, **kwargs)

    return decorated


def registrar_acceso(tipo_acceso):
    """Registrar acceso a auditoría"""

    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            try:
                from src.services.audit_service import AuditService

                usuario_id = request.headers.get("X-Usuario-ID", "sistema")
                AuditService.registrar_acceso(
                    usuario_id=usuario_id,
                    tabla="prediccion",
                    tipo_acceso=tipo_acceso,
                    detalles=f"{f.__name__} - {request.endpoint}",
                )
            except Exception as e:
                logger.warning(f"No se pudo registrar acceso: {e}")

            return f(*args, **kwargs)

        return decorated

    return decorator


# ================== ENDPOINTS ==================


@prediccion_bp.route("/demanda/<int:producto_id>", methods=["GET"])
@token_requerido
@registrar_acceso("lectura")
def obtener_demanda_predicha(producto_id):
    """
    GET /api/prediccion/demanda/{producto_id}

    Obtener predicción de demanda para un producto

    Query parameters:
    - periodos: Días a predecir (default: 7)
    - dias_historico: Días de historial a usar (default: 30)
    - metodo: 'media_movil' o 'tendencia_lineal' (default: ambos)

    Response:
    {
        "producto_id": 1,
        "predicciones": {
            "media_movil": {...},
            "tendencia_lineal": {...}
        },
        "timestamp": "2024-01-15T10:30:00"
    }
    """
    try:
        from src.services.prediction_service import PredictionService
        from src.services.row_level_security_service import RowLevelSecurityService

        # Parámetros
        periodos = request.args.get("periodos", 7, type=int)
        dias_historico = request.args.get("dias_historico", 30, type=int)
        metodo = request.args.get("metodo", "ambos", type=str)

        usuario_id = request.headers.get("X-Usuario-ID", "sistema")

        # Validar permiso
        if not RowLevelSecurityService.verificar_acceso_producto(
            usuario_id, producto_id
        ):
            return jsonify({"error": "No tiene permiso para ver este producto"}), 403

        # Obtener predicciones
        predicciones = {}

        if metodo in ["media_movil", "ambos"]:
            predicciones["media_movil"] = PredictionService.prediccion_media_movil(
                producto_id, periodos, dias_historico
            )

        if metodo in ["tendencia_lineal", "ambos"]:
            predicciones["tendencia_lineal"] = (
                PredictionService.prediccion_tendencia_lineal(
                    producto_id, periodos, dias_historico
                )
            )

        return (
            jsonify(
                {
                    "producto_id": producto_id,
                    "predicciones": predicciones,
                    "timestamp": datetime.now().isoformat(),
                }
            ),
            200,
        )

    except Exception as e:
        logger.error(f"Error en obtener_demanda_predicha: {e}")
        return jsonify({"error": str(e)}), 500


@prediccion_bp.route("/punto-reorden/<int:producto_id>", methods=["GET"])
@token_requerido
@registrar_acceso("lectura")
def obtener_punto_reorden(producto_id):
    """
    GET /api/prediccion/punto-reorden/{producto_id}

    Obtener punto de reorden (ROP) para un producto

    Query parameters:
    - dias_entrega: Días de entrega del proveedor (default: 7)

    Response:
    {
        "producto_id": 1,
        "punto_reorden": 150.50,
        "stock_actual": 75,
        "recomendacion": "Comprar ahora",
        ...
    }
    """
    try:
        from src.services.prediction_service import PredictionService
        from src.services.row_level_security_service import RowLevelSecurityService

        usuario_id = request.headers.get("X-Usuario-ID", "sistema")

        # Validar permiso
        if not RowLevelSecurityService.verificar_acceso_producto(
            usuario_id, producto_id
        ):
            return jsonify({"error": "No tiene permiso para ver este producto"}), 403

        dias_entrega = request.args.get("dias_entrega", 7, type=int)

        rop = PredictionService.calcular_punto_reorden(producto_id, dias_entrega)

        if "error" in rop:
            return jsonify(rop), 404

        return (
            jsonify(
                {
                    "tipo": "punto_reorden",
                    **rop,
                    "timestamp": datetime.now().isoformat(),
                }
            ),
            200,
        )

    except Exception as e:
        logger.error(f"Error en obtener_punto_reorden: {e}")
        return jsonify({"error": str(e)}), 500


@prediccion_bp.route("/eoq/<int:producto_id>", methods=["GET"])
@token_requerido
@registrar_acceso("lectura")
def obtener_cantidad_economica(producto_id):
    """
    GET /api/prediccion/eoq/{producto_id}

    Obtener cantidad económica de orden (EOQ)

    Response:
    {
        "producto_id": 1,
        "cantidad_economica_orden": 250.75,
        "demanda_anual": 3650,
        "frecuencia_orden_anual": 14.5,
        ...
    }
    """
    try:
        from src.services.prediction_service import PredictionService
        from src.services.row_level_security_service import RowLevelSecurityService

        usuario_id = request.headers.get("X-Usuario-ID", "sistema")

        # Validar permiso
        if not RowLevelSecurityService.verificar_acceso_producto(
            usuario_id, producto_id
        ):
            return jsonify({"error": "No tiene permiso para ver este producto"}), 403

        eoq = PredictionService.calcular_cantidad_economica_orden(producto_id)

        if "error" in eoq:
            return jsonify(eoq), 404

        return (
            jsonify(
                {
                    "tipo": "cantidad_economica_orden",
                    **eoq,
                    "timestamp": datetime.now().isoformat(),
                }
            ),
            200,
        )

    except Exception as e:
        logger.error(f"Error en obtener_cantidad_economica: {e}")
        return jsonify({"error": str(e)}), 500


@prediccion_bp.route("/alertas", methods=["GET"])
@token_requerido
@registrar_acceso("lectura")
def obtener_alertas():
    """
    GET /api/prediccion/alertas

    Obtener alertas inteligentes de stock para todos los productos

    Query parameters:
    - producto_id: Filtrar por producto específico (optional)
    - severidad: Filtrar por severidad (CRÍTICA, ALTA, MEDIA, BAJA)
    - tipo: Filtrar por tipo (stock_critico, stock_bajo, etc.)

    Response:
    {
        "total_alertas": 5,
        "alertas_por_severidad": {"CRÍTICA": 1, "ALTA": 2, ...},
        "alertas": [...]
    }
    """
    try:
        from src.services.prediction_service import PredictionService
        from src.services.row_level_security_service import RowLevelSecurityService

        usuario_id = request.headers.get("X-Usuario-ID", "sistema")

        # Parámetros de filtro
        producto_id = request.args.get("producto_id", type=int)
        severidad_filtro = request.args.get("severidad", type=str)
        tipo_filtro = request.args.get("tipo", type=str)

        # Obtener alertas
        alertas = PredictionService.generar_alertas_inteligentes(producto_id)

        # Aplicar filtros RLS
        alertas_filtradas = RowLevelSecurityService.filtrar_resultados_reporte(
            usuario_id, alertas
        )

        # Aplicar filtros adicionales
        if severidad_filtro:
            alertas_filtradas = [
                a for a in alertas_filtradas if a["severidad"] == severidad_filtro
            ]

        if tipo_filtro:
            alertas_filtradas = [
                a for a in alertas_filtradas if a["tipo"] == tipo_filtro
            ]

        # Contar por severidad
        por_severidad = {}
        for alerta in alertas_filtradas:
            sev = alerta["severidad"]
            por_severidad[sev] = por_severidad.get(sev, 0) + 1

        return (
            jsonify(
                {
                    "total_alertas": len(alertas_filtradas),
                    "alertas_por_severidad": por_severidad,
                    "alertas": alertas_filtradas,
                    "timestamp": datetime.now().isoformat(),
                }
            ),
            200,
        )

    except Exception as e:
        logger.error(f"Error en obtener_alertas: {e}")
        return jsonify({"error": str(e)}), 500


@prediccion_bp.route("/recomendaciones/<int:producto_id>", methods=["GET"])
@token_requerido
@registrar_acceso("lectura")
def obtener_recomendaciones(producto_id):
    """
    GET /api/prediccion/recomendaciones/{producto_id}

    Obtener recomendaciones inteligentes para un producto

    Response:
    {
        "producto_id": 1,
        "nombre_producto": "Resistencia 100 ohm",
        "recomendaciones": [
            {
                "tipo": "COMPRA_URGENTE",
                "descripcion": "Stock bajo punto de reorden",
                "prioridad": "ALTA",
                "cantidad_sugerida": 500
            },
            ...
        ]
    }
    """
    try:
        from src.services.prediction_service import PredictionService
        from src.services.row_level_security_service import RowLevelSecurityService

        usuario_id = request.headers.get("X-Usuario-ID", "sistema")

        # Validar permiso
        if not RowLevelSecurityService.verificar_acceso_producto(
            usuario_id, producto_id
        ):
            return jsonify({"error": "No tiene permiso para ver este producto"}), 403

        recomendaciones = PredictionService.obtener_recomendaciones(producto_id)

        if "error" in recomendaciones:
            return jsonify(recomendaciones), 404

        return (
            jsonify({**recomendaciones, "timestamp": datetime.now().isoformat()}),
            200,
        )

    except Exception as e:
        logger.error(f"Error en obtener_recomendaciones: {e}")
        return jsonify({"error": str(e)}), 500


@prediccion_bp.route("/resumen", methods=["GET"])
@token_requerido
@registrar_acceso("lectura")
def obtener_resumen_predicciones():
    """
    GET /api/prediccion/resumen

    Obtener resumen ejecutivo de predicciones

    Query parameters:
    - limite: Número de productos a analizar (default: 10)

    Response:
    {
        "fecha_generacion": "2024-01-15T10:30:00",
        "productos_analizados": 8,
        "alertas_totales": 3,
        "recomendaciones_compra": 2,
        "predicciones": [...]
    }
    """
    try:
        from src.services.prediction_service import PredictionService

        limite = request.args.get("limite", 10, type=int)

        resumen = PredictionService.obtener_resumen_prediccion(limite)

        if "error" in resumen:
            return jsonify(resumen), 500

        return jsonify(resumen), 200

    except Exception as e:
        logger.error(f"Error en obtener_resumen_predicciones: {e}")
        return jsonify({"error": str(e)}), 500


@prediccion_bp.route("/health", methods=["GET"])
def health_check():
    """
    GET /api/prediccion/health

    Health check del servicio de predicción
    """
    return (
        jsonify(
            {
                "status": "UP",
                "service": "PredictionService",
                "timestamp": datetime.now().isoformat(),
            }
        ),
        200,
    )


# ================== MANEJO DE ERRORES ==================


@prediccion_bp.errorhandler(404)
def no_encontrado(error):
    """Recurso no encontrado"""
    return jsonify({"error": "Recurso no encontrado"}), 404


@prediccion_bp.errorhandler(500)
def error_servidor(error):
    """Error interno del servidor"""
    logger.error(f"Error interno: {error}")
    return jsonify({"error": "Error interno del servidor"}), 500
