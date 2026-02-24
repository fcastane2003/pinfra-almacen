"""
Rutas de Reportes PEPS/LIFO/Promedio y Alertas de Inventario

Endpoints para análisis de valuación y gestión de alertas
"""

from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from src.services.servicio_reportes_valuacion import (
    ServicioReportesValuacion,
    ServicioAlertas,
)

reportes_peps_bp = Blueprint(
    "reportes_peps_valuacion", __name__, url_prefix="/api/reportes-peps"
)


@reportes_peps_bp.route("/analisis-peps", methods=["GET"])
@jwt_required()
def obtener_analisis_peps():
    """
    Obtiene análisis PEPS/FIFO completo
    GET /api/reportes-peps/analisis-peps?producto_id=1

    Retorna tabla con todos los lotes en orden PEPS
    """
    try:
        producto_id = request.args.get("producto_id", type=int)

        resultado = ServicioReportesValuacion.obtener_analisis_peps(producto_id)

        return jsonify(resultado), 200
    except Exception as e:
        current_app.logger.error(f"Error en análisis PEPS: {str(e)}")
        return jsonify({"error": str(e)}), 500


@reportes_peps_bp.route("/valuacion-comparativa/<int:producto_id>", methods=["GET"])
@jwt_required()
def obtener_valuacion_comparativa(producto_id):
    """
    Compara valuación PEPS vs LIFO vs Promedio
    GET /api/reportes-peps/valuacion-comparativa/1

    Retorna el valor total del inventario usando 3 métodos diferentes
    """
    try:
        resultado = ServicioReportesValuacion.generar_reporte_completo(producto_id)

        return jsonify(resultado), 200
    except Exception as e:
        current_app.logger.error(f"Error en valuación comparativa: {str(e)}")
        return jsonify({"error": str(e)}), 500


@reportes_peps_bp.route("/inventario-completo", methods=["GET"])
@jwt_required()
def obtener_inventario_completo_peps():
    """
    Obtiene análisis PEPS de TODO el inventario
    GET /api/reportes-peps/inventario-completo

    Similar al formato que mostró el usuario:
    ID, SKU, Producto, Lote, Fecha Entrada, Stock, Costo Unit., Valor Total
    """
    try:
        resultado = ServicioReportesValuacion.obtener_analisis_peps()

        return jsonify(resultado), 200
    except Exception as e:
        current_app.logger.error(f"Error en inventario completo: {str(e)}")
        return jsonify({"error": str(e)}), 500


@reportes_peps_bp.route("/historial-lote/<int:lote_id>", methods=["GET"])
@jwt_required()
def obtener_historial_consumo_lote(lote_id):
    """
    Obtiene historial completo de consumo de un lote
    GET /api/reportes-peps/historial-lote/5

    Muestra cuándo, cuánto y a qué costo se consumió del lote
    """
    try:
        historial = ServicioReportesValuacion.obtener_historial_lote(lote_id)

        return (
            jsonify(
                {
                    "lote_id": lote_id,
                    "historial": historial,
                    "total_consumos": len(historial),
                }
            ),
            200,
        )
    except Exception as e:
        current_app.logger.error(f"Error en historial de lote: {str(e)}")
        return jsonify({"error": str(e)}), 500


# ============================================================================
# ALERTAS DE INVENTARIO
# ============================================================================


@reportes_peps_bp.route("/alertas", methods=["GET"])
@jwt_required()
def obtener_alertas():
    """
    Obtiene todas las alertas activas
    GET /api/reportes-peps/alertas?tipo=stock_bajo&severity=CRÍTICA

    Parámetros opcionales:
    - tipo: stock_bajo, vencimiento_proximo, stock_agotado
    - severity: BAJA, MEDIA, ALTA, CRÍTICA
    """
    try:
        tipo = request.args.get("tipo")
        severity = request.args.get("severity")

        alertas = ServicioAlertas.obtener_alertas_activas(
            filtro_tipo=tipo, filtro_severity=severity
        )

        return jsonify({"total_alertas": len(alertas), "alertas": alertas}), 200
    except Exception as e:
        current_app.logger.error(f"Error obteniendo alertas: {str(e)}")
        return jsonify({"error": str(e)}), 500


@reportes_peps_bp.route("/alertas/<int:alerta_id>/resolver", methods=["POST"])
@jwt_required()
def resolver_alerta(alerta_id):
    """
    Marca una alerta como resuelta
    POST /api/reportes-peps/alertas/1/resolver
    """
    try:
        usuario_id = get_jwt_identity()

        if ServicioAlertas.resolver_alerta(alerta_id, usuario_id):
            return jsonify({"exito": True, "mensaje": "Alerta resuelta"}), 200
        else:
            return jsonify({"exito": False, "error": "Alerta no encontrada"}), 404
    except Exception as e:
        current_app.logger.error(f"Error resolviendo alerta: {str(e)}")
        return jsonify({"error": str(e)}), 500


@reportes_peps_bp.route("/verificar-alertas/<int:producto_id>", methods=["POST"])
@jwt_required()
def verificar_alertas_producto(producto_id):
    """
    Verifica y crea alertas para un producto específico
    POST /api/reportes-peps/verificar-alertas/1
    """
    try:
        ServicioAlertas.verificar_alertas_producto(producto_id)

        alertas = ServicioAlertas.obtener_alertas_activas()

        return (
            jsonify(
                {
                    "exito": True,
                    "mensaje": "Alertas verificadas",
                    "total_alertas_activas": len(alertas),
                }
            ),
            200,
        )
    except Exception as e:
        current_app.logger.error(f"Error verificando alertas: {str(e)}")
        return jsonify({"error": str(e)}), 500
