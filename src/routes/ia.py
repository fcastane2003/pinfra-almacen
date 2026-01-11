"""
API Routes para Módulo de IA - Análisis de Indicadores
Cálculo de KPIs, flujos y recomendaciones inteligentes
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from datetime import datetime, timedelta
from src.models import db
from src.models.inventario import Producto
from src.models.compras import OrdenCompra, OrdenCompraDetalle
from src.models.requisiciones import Requisicion, RequisicionDetalle
from sqlalchemy import func

ia_bp = Blueprint("ia", __name__, url_prefix="/api/ia")


@ia_bp.route("/indicadores", methods=["GET"])
@jwt_required()
def get_indicadores():
    """Obtener KPIs principales del sistema"""
    try:
        # Valor total del almacén
        productos = Producto.query.all()
        valor_total = sum(
            float(p.stock_actual or 0) * float(p.costo_unitario or 0) for p in productos
        )

        # Conteo de stock crítico
        stock_critico = Producto.query.filter(
            Producto.stock_actual < Producto.stock_minimo
        ).count()

        # Cálculo de flujo (OC - REQ)
        ordenes = OrdenCompra.query.all()
        valor_oc = sum(
            float(d.cantidad or 0) * float(d.costo_unitario or 0)
            for o in ordenes
            for d in o.detalles or []
        )

        requisiciones = Requisicion.query.all()
        valor_req = sum(
            (
                float(d.cantidad_solicitada or 0)
                * float(d.producto.costo_unitario or 0)
                if d.producto
                else 0
            )
            for r in requisiciones
            for d in r.detalles or []
        )

        flujo_neto = valor_oc - valor_req

        # Rotación promedio
        rotacion = calcular_rotacion_promedio(productos, requisiciones)

        return (
            jsonify(
                {
                    "valor_total": valor_total,
                    "flujo_neto": flujo_neto,
                    "stock_critico": stock_critico,
                    "rotacion_promedio": rotacion,
                    "timestamp": datetime.utcnow().isoformat(),
                }
            ),
            200,
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@ia_bp.route("/analisis-categoria", methods=["GET"])
@jwt_required()
def analisis_por_categoria():
    """Análisis detallado por categoría"""
    try:
        productos = Producto.query.all()

        # Agrupar por categoría
        categorias = {}
        for p in productos:
            cat_nombre = p.categoria.nombre if p.categoria else "Sin categoría"
            if cat_nombre not in categorias:
                categorias[cat_nombre] = {
                    "productos": 0,
                    "stock_total": 0,
                    "valor_total": 0,
                }

            categorias[cat_nombre]["productos"] += 1
            categorias[cat_nombre]["stock_total"] += float(p.stock_actual or 0)
            categorias[cat_nombre]["valor_total"] += float(p.stock_actual or 0) * float(
                p.costo_unitario or 0
            )

        return (
            jsonify(
                {
                    "categorias": [
                        {
                            "nombre": cat,
                            "productos": data["productos"],
                            "stock": data["stock_total"],
                            "valor": data["valor_total"],
                        }
                        for cat, data in categorias.items()
                    ]
                }
            ),
            200,
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@ia_bp.route("/recomendaciones", methods=["GET"])
@jwt_required()
def get_recomendaciones():
    """Generar recomendaciones inteligentes basadas en datos"""
    try:
        recomendaciones = []

        # Análisis de stock crítico
        stock_bajo = Producto.query.filter(
            Producto.stock_actual < Producto.stock_minimo
        ).all()

        if stock_bajo:
            recomendaciones.append(
                {
                    "tipo": "alerta",
                    "titulo": f"Stock Crítico: {len(stock_bajo)} productos",
                    "descripcion": "Realizar compras urgentes para los productos con stock bajo",
                    "prioridad": "alta",
                }
            )

        # Análisis de rotación
        productos = Producto.query.all()
        rotacion = calcular_rotacion_promedio(productos, Requisicion.query.all())

        if rotacion < 2:
            recomendaciones.append(
                {
                    "tipo": "warning",
                    "titulo": "Rotación Baja",
                    "descripcion": f"Rotación promedio de {rotacion:.2f}x/año. Considera descuentos o promociones.",
                    "prioridad": "media",
                }
            )

        return (
            jsonify(
                {
                    "recomendaciones": recomendaciones,
                    "timestamp": datetime.utcnow().isoformat(),
                }
            ),
            200,
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@ia_bp.route("/tendencia-valor", methods=["GET"])
@jwt_required()
def tendencia_valor():
    """Obtener tendencia histórica del valor del almacén"""
    try:
        # Últimos 30 días
        hoy = datetime.utcnow().date()
        datos_tendencia = []

        for i in range(30):
            fecha = hoy - timedelta(days=i)
            # Nota: En un sistema real, habría tabla de historial
            # Por ahora usamos valor actual como aproximación
            datos_tendencia.append(
                {
                    "fecha": fecha.isoformat(),
                    "valor": sum(
                        float(p.stock_actual or 0) * float(p.costo_unitario or 0)
                        for p in Producto.query.all()
                    ),
                }
            )

        return (
            jsonify(
                {
                    "tendencia": datos_tendencia[
                        ::-1
                    ],  # Invertir para orden cronológico
                    "timestamp": datetime.utcnow().isoformat(),
                }
            ),
            200,
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500


def calcular_rotacion_promedio(productos, requisiciones):
    """Calcular rotación promedio del inventario"""
    if not productos:
        return 0

    rotacion_total = 0
    productos_validos = 0

    for p in productos:
        stock_promedio = (float(p.stock_actual or 0) + float(p.stock_minimo or 0)) / 2

        if stock_promedio > 0:
            # Contar requisiciones del producto
            requisiciones_producto = sum(
                float(d.cantidad_solicitada or 0)
                for r in requisiciones
                for d in r.detalles or []
                if d.producto_id == p.id
            )

            rotacion = requisiciones_producto / stock_promedio
            if rotacion > 0:
                rotacion_total += rotacion
                productos_validos += 1

    return rotacion_total / productos_validos if productos_validos > 0 else 0


@ia_bp.route("/kpis", methods=["GET"])
@jwt_required()
def get_kpis():
    """Calcular los 4 KPIs principales del sistema"""
    try:
        from src.models.inventario import MovimientoInventario

        # 1. KPI ROTACIÓN: COGS / Promedio Inventario
        productos = Producto.query.all()

        # Calcular COGS (Costo de Bienes Vendidos) - suma de movimientos de salida
        movimientos_salida = MovimientoInventario.query.filter_by(tipo="Salida").all()
        cogs = sum(
            float(m.cantidad or 0) * float(m.costo_unitario or 0)
            for m in movimientos_salida
        )

        # Promedio de inventario
        stock_promedio = (
            sum(
                (float(p.stock_actual or 0) + float(p.stock_minimo or 0)) / 2
                for p in productos
            )
            / len(productos)
            if productos
            else 0
        )

        rotacion = cogs / stock_promedio if stock_promedio > 0 else 0

        # 2. KPI NIVEL DE SERVICIO: Requisiciones Completadas / Total Requisiciones (%)
        requisiciones = Requisicion.query.all()
        requisiciones_completadas = Requisicion.query.filter_by(
            estado="Entregado"
        ).count()
        total_requisiciones = len(requisiciones)

        nivel_servicio = (
            (requisiciones_completadas / total_requisiciones * 100)
            if total_requisiciones > 0
            else 0
        )

        # 3. KPI EXACTITUD: Movimientos Correctos / Total Movimientos (%)
        movimientos_total = MovimientoInventario.query.count()
        movimientos_correctos = MovimientoInventario.query.filter_by(
            estado="Completado"
        ).count()

        exactitud = (
            (movimientos_correctos / movimientos_total * 100)
            if movimientos_total > 0
            else 0
        )

        # 4. KPI TIEMPO DE CICLO: Días promedio desde requisición hasta entrega
        requisiciones_entregadas = Requisicion.query.filter_by(estado="Entregado").all()
        dias_ciclo = 0

        if requisiciones_entregadas:
            total_dias = 0
            for req in requisiciones_entregadas:
                # Estimar fecha de entrega (usar fecha de última actualización o estado)
                fecha_solicitud = req.fecha_solicitud
                if fecha_solicitud:
                    dias = (datetime.now() - fecha_solicitud).days
                    total_dias += dias

            dias_ciclo = total_dias / len(requisiciones_entregadas)

        # Obtener objetivos/metas (hardcoded para ahora, luego de Configuracion)
        objetivos = {
            "rotacion_meta": 4.0,
            "nivel_servicio_meta": 95.0,
            "exactitud_meta": 99.0,
            "tiempo_ciclo_meta": 5.0,
        }

        return (
            jsonify(
                {
                    "kpis": {
                        "rotacion": {
                            "valor": round(rotacion, 2),
                            "meta": objetivos["rotacion_meta"],
                            "cumplimiento": (
                                "OK"
                                if rotacion >= objetivos["rotacion_meta"]
                                else "ALERTA"
                            ),
                            "unidad": "veces/año",
                            "descripcion": "Número de veces que rota el inventario anualmente",
                        },
                        "nivel_servicio": {
                            "valor": round(nivel_servicio, 2),
                            "meta": objetivos["nivel_servicio_meta"],
                            "cumplimiento": (
                                "OK"
                                if nivel_servicio >= objetivos["nivel_servicio_meta"]
                                else "ALERTA"
                            ),
                            "unidad": "%",
                            "descripcion": "Porcentaje de requisiciones completadas",
                        },
                        "exactitud": {
                            "valor": round(exactitud, 2),
                            "meta": objetivos["exactitud_meta"],
                            "cumplimiento": (
                                "OK"
                                if exactitud >= objetivos["exactitud_meta"]
                                else "ALERTA"
                            ),
                            "unidad": "%",
                            "descripcion": "Exactitud en movimientos de inventario",
                        },
                        "tiempo_ciclo": {
                            "valor": round(dias_ciclo, 2),
                            "meta": objetivos["tiempo_ciclo_meta"],
                            "cumplimiento": (
                                "OK"
                                if dias_ciclo <= objetivos["tiempo_ciclo_meta"]
                                else "ALERTA"
                            ),
                            "unidad": "días",
                            "descripcion": "Tiempo promedio desde requisición hasta entrega",
                        },
                    },
                    "timestamp": datetime.utcnow().isoformat(),
                }
            ),
            200,
        )

    except Exception as e:
        return jsonify({"error": str(e), "traceback": str(e)}), 500
