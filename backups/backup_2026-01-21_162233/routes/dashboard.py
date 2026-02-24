"""Dashboard API Routes - TASK 8"""

from flask import Blueprint, request, jsonify
from datetime import datetime
import logging
from src.services.dashboard_service import DashboardService

logger = logging.getLogger(__name__)
dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/kpis", methods=["GET"])
def obtener_kpis():
    try:
        kpis = DashboardService.obtener_resumen_ejecutivo()
        return jsonify({"status": "success", "data": kpis}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@dashboard_bp.route("/inventario", methods=["GET"])
def obtener_inventario_kpis():
    try:
        dias = request.args.get("dias", 30, type=int)
        kpis = {
            "total": DashboardService.obtener_kpi_inventario_total(),
            "alertas": DashboardService.obtener_kpi_stock_bajo(dias),
            "rotacion": DashboardService.obtener_kpi_rotacion_inventario(dias),
        }
        return jsonify({"status": "success", "data": kpis}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@dashboard_bp.route("/requisiciones", methods=["GET"])
def obtener_requisiciones_kpis():
    try:
        dias = request.args.get("dias", 30, type=int)
        kpis = {
            "por_estado": DashboardService.obtener_kpi_requisiciones_por_estado(),
            "flujo": DashboardService.obtener_kpi_flujo_requisiciones(dias),
            "tiempos_ciclo": DashboardService.obtener_kpi_tiempos_ciclo(),
        }
        return jsonify({"status": "success", "data": kpis}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@dashboard_bp.route("/compras", methods=["GET"])
def obtener_compras_kpis():
    try:
        kpis = {
            "por_proveedor": DashboardService.obtener_kpi_ordenes_por_proveedor(),
            "por_estado": DashboardService.obtener_kpi_compras_por_estado(),
        }
        return jsonify({"status": "success", "data": kpis}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@dashboard_bp.route("/finanzas", methods=["GET"])
def obtener_finanzas_kpis():
    try:
        meses = request.args.get("meses", 6, type=int)
        kpis = {
            "facturas_pendientes": DashboardService.obtener_kpi_facturas_pendientes(),
            "gastos_mensuales": DashboardService.obtener_kpi_gastos_mensuales(meses),
        }
        return jsonify({"status": "success", "data": kpis}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@dashboard_bp.route("/rendimiento", methods=["GET"])
def obtener_rendimiento_kpis():
    try:
        kpis = {
            "tiempos_ciclo": DashboardService.obtener_kpi_tiempos_ciclo(),
            "eficiencia_usuarios": DashboardService.obtener_kpi_eficiencia_usuarios(),
        }
        return jsonify({"status": "success", "data": kpis}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@dashboard_bp.route("/alertas", methods=["GET"])
def obtener_alertas():
    try:
        filtro = request.args.get("filtro", "todas")
        alertas = []

        if filtro in ["stock", "todas"]:
            stock_bajo = DashboardService.obtener_kpi_stock_bajo()
            if stock_bajo.get("total_alertas", 0) > 0:
                alertas.append(
                    {
                        "tipo": "stock_bajo",
                        "severidad": "warning",
                        "cantidad": stock_bajo["total_alertas"],
                        "valor": stock_bajo["valor_total_riesgo"],
                    }
                )

        if filtro in ["pagos", "todas"]:
            facturas = DashboardService.obtener_kpi_facturas_pendientes()
            if facturas.get("total_pendientes", 0) > 0:
                alertas.append(
                    {
                        "tipo": "facturas_pendientes",
                        "severidad": "info",
                        "cantidad": facturas["total_pendientes"],
                        "monto": facturas["monto_pendiente"],
                    }
                )

        return (
            jsonify(
                {
                    "status": "success",
                    "data": {"alertas": alertas, "total": len(alertas)},
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@dashboard_bp.route("/health", methods=["GET"])
def health_check():
    return (
        jsonify(
            {
                "status": "healthy",
                "service": "dashboard",
                "timestamp": datetime.now().isoformat(),
            }
        ),
        200,
    )
