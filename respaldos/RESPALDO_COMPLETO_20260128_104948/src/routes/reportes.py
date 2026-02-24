"""
API Routes para Módulo de Reportes
"""

import logging
from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required
from src.utils.auth_decorators import jwt_required_flexible
from datetime import datetime, timedelta
from io import BytesIO
from reportlab.lib.pagesizes import letter, landscape

logger = logging.getLogger(__name__)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer,
    PageBreak,
)
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from src.models import db
from src.models.inventario import Producto, MovimientoInventario
from src.models.compras import OrdenCompra, Factura
from src.models.requisiciones import Requisicion
from src.utils.rate_limiter import rate_limit_strict
from sqlalchemy import func, and_, or_

reportes_bp = Blueprint("reportes", __name__, url_prefix="/api/reportes")


def calcular_tasa_cumplimiento(requisiciones_completadas, fecha_inicio):
    """Calcula la tasa de cumplimiento de requisiciones de forma segura"""
    try:
        total_periodo = Requisicion.query.filter(
            Requisicion.fecha_solicitud >= fecha_inicio
        ).count()
        if total_periodo == 0:
            return 0
        return round((len(requisiciones_completadas) / total_periodo) * 100, 2)
    except Exception:
        return 0


@reportes_bp.route("/resumen", methods=["GET"])
@jwt_required_flexible()
def get_resumen():
    """Obtener resumen general del almacén"""
    try:
        total_productos = Producto.query.count()

        # Obtener valor inventario sin cálculos SQL complejos
        # Usar costo_promedio que se actualiza con cada factura
        productos = Producto.query.all()
        valor_inventario = (
            sum(
                float(p.stock_actual) * float(p.costo_promedio or p.costo_unitario or 0)
                for p in productos
                if p.stock_actual
            )
            if productos
            else 0.0
        )

        stock_bajo = Producto.query.filter(
            Producto.stock_actual < Producto.stock_minimo
        ).count()

        movimientos_hoy = MovimientoInventario.query.filter(
            func.date(MovimientoInventario.fecha) == datetime.now().date()
        ).count()

        return (
            jsonify(
                {
                    "total_productos": total_productos,
                    "valor_inventario": float(valor_inventario),
                    "stock_bajo": stock_bajo,
                    "movimientos_hoy": movimientos_hoy,
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/productos-bajo-stock", methods=["GET"])
@jwt_required_flexible()
def get_productos_bajo_stock():
    """Obtener productos con stock bajo"""
    try:
        productos = Producto.query.filter(
            Producto.stock_actual < Producto.stock_minimo
        ).all()

        return (
            jsonify(
                {
                    "data": [
                        {
                            "id": p.id,
                            "nombre": p.nombre,
                            "codigo": p.codigo,
                            "stock_actual": p.stock_actual,
                            "stock_minimo": p.stock_minimo,
                            "diferencia": p.stock_minimo - p.stock_actual,
                            "precio_unitario": float(p.costo_unitario),
                        }
                        for p in productos
                    ]
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/productos-mas-vendidos", methods=["GET"])
@jwt_required_flexible()
def get_productos_mas_vendidos():
    """Obtener productos más movidos"""
    try:
        dias = request.args.get("dias", 30, type=int)
        fecha_limite = datetime.now() - timedelta(days=dias)

        top_productos = (
            db.session.query(
                Producto.id,
                Producto.nombre,
                func.sum(MovimientoInventario.cantidad).label("total_cantidad"),
            )
            .join(MovimientoInventario)
            .filter(MovimientoInventario.fecha >= fecha_limite)
            .group_by(Producto.id, Producto.nombre)
            .order_by(func.sum(MovimientoInventario.cantidad).desc())
            .limit(10)
            .all()
        )

        return (
            jsonify(
                {
                    "data": [
                        {"id": p[0], "nombre": p[1], "cantidad": p[2]}
                        for p in top_productos
                    ]
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/movimientos", methods=["GET"])
@jwt_required_flexible()
def get_movimientos():
    """Obtener reporte de movimientos con trazabilidad completa"""
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)
        tipo = request.args.get("tipo", None, type=str)
        estado_recepcion = request.args.get(
            "estado_recepcion", None, type=str
        )  # Entregada, Recibida

        query = MovimientoInventario.query

        if tipo:
            query = query.filter_by(tipo=tipo)

        # Filtrar por estado de recepción
        if estado_recepcion:
            if estado_recepcion == "Recibida":
                query = query.filter(
                    MovimientoInventario.usuario_recepcion_id.isnot(None)
                )
            elif estado_recepcion == "Entregada":
                query = query.filter(
                    MovimientoInventario.usuario_recepcion_id.is_(None)
                )

        pagination = query.order_by(MovimientoInventario.fecha.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )

        return (
            jsonify(
                {
                    "data": [
                        {
                            "id": m.id,
                            "producto": m.producto.nombre if m.producto else "N/A",
                            "producto_sku": m.producto.sku if m.producto else "N/A",
                            "tipo": m.tipo if m.tipo else "N/A",
                            "cantidad": float(m.cantidad) if m.cantidad else 0,
                            "costo_unitario": (
                                float(m.costo_unitario) if m.costo_unitario else 0
                            ),
                            "valor_total": (
                                float(m.cantidad or 0) * float(m.costo_unitario or 0)
                            ),
                            "fecha": (
                                m.fecha.strftime("%d/%m/%Y %H:%M") if m.fecha else "N/A"
                            ),
                            "usuario": (
                                m.usuario_recepcion.nombre
                                if m.tipo == "SALIDA" and m.usuario_recepcion
                                else (m.usuario.nombre if m.usuario else "Sistema")
                            ),
                            "usuario_entrega": (
                                m.usuario.nombre if m.usuario else "Sistema"
                            ),
                            "usuario_recepcion": (
                                m.usuario_recepcion.nombre
                                if m.usuario_recepcion
                                else "-"
                            ),
                            "estado_recepcion": (
                                "Recibida" if m.usuario_recepcion_id else "Entregada"
                            ),
                            "fecha_recepcion": (
                                m.fecha_recepcion.strftime("%d/%m/%Y %H:%M")
                                if m.fecha_recepcion
                                else "-"
                            ),
                            "dias_en_transito": (
                                (m.fecha_recepcion - m.fecha).days
                                if m.fecha_recepcion and m.fecha
                                else None
                            ),
                            "observaciones": m.observaciones or "",
                            "referencia_tipo": m.referencia_tipo or "",
                            "referencia_id": m.referencia_id,
                        }
                        for m in pagination.items
                    ],
                    "total": pagination.total,
                    "pages": pagination.pages,
                    "filtros_disponibles": {
                        "tipo": ["ENTRADA", "SALIDA", "AJUSTE"],
                        "estado_recepcion": ["Entregada", "Recibida"],
                    },
                }
            ),
            200,
        )
    except Exception as e:
        import traceback

        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/estadisticas-entrega-recepcion", methods=["GET"])
@jwt_required_flexible()
def get_estadisticas_entrega_recepcion():
    """Obtener estadísticas de entregas y recepciones (trazabilidad)"""
    try:
        from datetime import datetime, timedelta

        # Parámetros
        dias = request.args.get("dias", 30, type=int)
        fecha_inicio = datetime.now() - timedelta(days=dias)

        # Movimientos totales en el período
        total_movimientos = MovimientoInventario.query.filter(
            MovimientoInventario.fecha >= fecha_inicio
        ).count()

        # Movimientos SALIDA (entregas)
        entregas = MovimientoInventario.query.filter(
            MovimientoInventario.tipo == "SALIDA",
            MovimientoInventario.fecha >= fecha_inicio,
        ).count()

        # Entregas recibidas (confirmadas)
        recibidas = MovimientoInventario.query.filter(
            MovimientoInventario.tipo == "SALIDA",
            MovimientoInventario.usuario_recepcion_id.isnot(None),
            MovimientoInventario.fecha >= fecha_inicio,
        ).count()

        # Entregas pendientes de confirmación
        pendientes = entregas - recibidas

        # Promedio de días en tránsito
        dias_transito = (
            db.session.query(
                func.avg(
                    (
                        (
                            func.julianday(MovimientoInventario.fecha_recepcion)
                            - func.julianday(MovimientoInventario.fecha)
                        )
                    )
                )
            )
            .filter(
                MovimientoInventario.usuario_recepcion_id.isnot(None),
                MovimientoInventario.fecha >= fecha_inicio,
            )
            .scalar()
        ) or 0

        # Usuarios más activos en entregas
        usuarios_entregas = (
            db.session.query(
                Usuario.nombre, func.count(MovimientoInventario.id).label("entregas")
            )
            .join(
                MovimientoInventario,
                MovimientoInventario.usuario_id == Usuario.id,
            )
            .filter(
                MovimientoInventario.tipo == "SALIDA",
                MovimientoInventario.fecha >= fecha_inicio,
            )
            .group_by(Usuario.id)
            .order_by(func.count(MovimientoInventario.id).desc())
            .limit(5)
            .all()
        )

        # Usuarios más activos en recepciones
        usuarios_recepciones = (
            db.session.query(
                Usuario.nombre, func.count(MovimientoInventario.id).label("recepciones")
            )
            .join(
                MovimientoInventario,
                MovimientoInventario.usuario_recepcion_id == Usuario.id,
            )
            .filter(
                MovimientoInventario.tipo == "SALIDA",
                MovimientoInventario.fecha >= fecha_inicio,
            )
            .group_by(Usuario.id)
            .order_by(func.count(MovimientoInventario.id).desc())
            .limit(5)
            .all()
        )

        return (
            jsonify(
                {
                    "periodo_dias": dias,
                    "estadisticas": {
                        "total_movimientos": total_movimientos,
                        "total_entregas": entregas,
                        "entregas_recibidas": recibidas,
                        "entregas_pendientes": pendientes,
                        "tasa_confirmacion": (
                            round((recibidas / entregas * 100), 2)
                            if entregas > 0
                            else 0
                        ),
                        "promedio_dias_transito": round(float(dias_transito), 2),
                    },
                    "usuarios_entregas": [
                        {"usuario": u[0], "cantidad": u[1]} for u in usuarios_entregas
                    ],
                    "usuarios_recepciones": [
                        {"usuario": u[0], "cantidad": u[1]}
                        for u in usuarios_recepciones
                    ],
                }
            ),
            200,
        )
    except Exception as e:
        import traceback

        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/valor-inventario", methods=["GET"])
@jwt_required_flexible()
def get_valor_inventario():
    """Obtener valor total del inventario por categoría"""
    try:
        por_categoria = (
            db.session.query(
                func.coalesce(
                    db.func.cast(db.func.count(Producto.id), db.Integer), 0
                ).label("cantidad"),
                func.sum(
                    Producto.stock_actual
                    * func.coalesce(Producto.costo_promedio, Producto.costo_unitario, 0)
                ).label("valor"),
            )
            .group_by(Producto.categoria_id)
            .all()
        )

        return (
            jsonify(
                {
                    "data": [
                        {"cantidad": cat[0], "valor": float(cat[1]) if cat[1] else 0}
                        for cat in por_categoria
                    ]
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/tendencias", methods=["GET"])
@jwt_required_flexible()
def get_tendencias():
    """Obtener tendencias de movimientos por mes"""
    try:
        meses = request.args.get("meses", 6, type=int)

        tendencias = (
            db.session.query(
                func.strftime("%Y-%m", MovimientoInventario.fecha).label("mes"),
                func.count(MovimientoInventario.id).label("movimientos"),
                func.sum(MovimientoInventario.cantidad).label("cantidad"),
            )
            .filter(
                MovimientoInventario.fecha
                >= datetime.now() - timedelta(days=30 * meses)
            )
            .group_by(func.strftime("%Y-%m", MovimientoInventario.fecha))
            .order_by("mes")
            .all()
        )

        return (
            jsonify(
                {
                    "data": [
                        {"mes": t[0], "movimientos": t[1], "cantidad": t[2]}
                        for t in tendencias
                    ]
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/compras-gastos", methods=["GET"])
@jwt_required_flexible()
def get_compras_gastos():
    """Obtener reporte de gastos en compras con IVA"""
    try:
        meses = request.args.get("meses", 12, type=int)

        # Obtener gastos de facturas completadas (más preciso que órdenes)
        gastos = (
            db.session.query(
                func.strftime("%Y-%m", Factura.fecha_factura).label("mes"),
                func.count(Factura.id).label("facturas"),
                func.sum(Factura.total).label("subtotal"),
            )
            .filter(
                Factura.estado == "Completada",
                Factura.fecha_factura >= datetime.now() - timedelta(days=30 * meses),
            )
            .group_by(func.strftime("%Y-%m", Factura.fecha_factura))
            .order_by("mes")
            .all()
        )

        return (
            jsonify(
                {
                    "data": [
                        {
                            "mes": g[0],
                            "facturas": g[1],
                            "subtotal": float(g[2]) if g[2] else 0,
                            "iva_16": float(g[2] * 0.16) if g[2] else 0,
                            "total_con_iva": float(g[2] * 1.16) if g[2] else 0,
                        }
                        for g in gastos
                    ]
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/requisiciones-estado", methods=["GET"])
@jwt_required_flexible()
def get_requisiciones_estado():
    """Obtener requisiciones por estado"""
    try:
        por_estado = (
            db.session.query(
                Requisicion.estado, func.count(Requisicion.id).label("cantidad")
            )
            .group_by(Requisicion.estado)
            .all()
        )

        return (
            jsonify(
                {
                    "data": [
                        {"estado": estado, "cantidad": cantidad}
                        for estado, cantidad in por_estado
                    ]
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/resumen-financiero", methods=["GET"])
@jwt_required_flexible()
def get_resumen_financiero():
    """Obtener resumen financiero completo con IVA"""
    try:
        # Gastos en compras (facturas completadas)
        total_facturas = Factura.query.filter_by(estado="Completada").count()
        subtotal_compras = (
            db.session.query(func.sum(Factura.total))
            .filter_by(estado="Completada")
            .scalar()
            or 0
        )
        total_iva = float(subtotal_compras) * 0.16
        total_gasto = float(subtotal_compras) * 1.16

        # í“rdenes pendientes
        ordenes_pendientes = OrdenCompra.query.filter_by(
            estado="Pendiente Facturación"
        ).count()

        # Facturas pendientes
        facturas_pendientes = Factura.query.filter_by(estado="Borrador").count()

        # Valor del inventario - usar costo_promedio (valor real de facturas)
        productos = Producto.query.all()
        valor_inventario = (
            sum(
                float(p.stock_actual or 0)
                * float(p.costo_promedio or p.costo_unitario or 0)
                for p in productos
            )
            if productos
            else 0
        )

        return (
            jsonify(
                {
                    "gastos": {
                        "total_facturas": total_facturas,
                        "subtotal": float(subtotal_compras),
                        "iva_16": total_iva,
                        "total_con_iva": total_gasto,
                    },
                    "pendientes": {
                        "ordenes": ordenes_pendientes,
                        "facturas": facturas_pendientes,
                    },
                    "inventario": {
                        "valor_total": float(valor_inventario),
                        "productos_activos": Producto.query.count(),
                        "stock_critico": Producto.query.filter(
                            Producto.stock_actual < Producto.stock_minimo
                        ).count(),
                    },
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/inventario/exportar-pdf", methods=["GET"])
@jwt_required()
@rate_limit_strict  # Rate limit: 5 exportaciones por hora
def exportar_inventario_pdf():
    """Exportar reporte de inventario a PDF"""
    try:
        # Crear PDF en memoria
        pdf_buffer = BytesIO()
        doc = SimpleDocTemplate(pdf_buffer, pagesize=landscape(letter))
        story = []
        styles = getSampleStyleSheet()

        # Título
        title_style = ParagraphStyle(
            "CustomTitle",
            parent=styles["Heading1"],
            fontSize=16,
            textColor=colors.HexColor("#003366"),
            spaceAfter=12,
            alignment=1,
        )
        story.append(Paragraph("Reporte de Inventario", title_style))
        story.append(
            Paragraph(
                f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}",
                styles["Normal"],
            )
        )
        story.append(Spacer(1, 0.2 * inch))

        # Obtener datos de productos
        productos = Producto.query.all()

        datos = [
            [
                "SKU",
                "Nombre",
                "Categoría",
                "Stock Actual",
                "Stock Mínimo",
                "Precio Unitario",
                "Valor Total",
            ]
        ]
        for p in productos:
            # Usar costo_promedio (valor real de facturas) o costo_unitario como fallback
            costo_real = float(p.costo_promedio or p.costo_unitario or 0)
            valor_total = float(p.stock_actual or 0) * costo_real
            datos.append(
                [
                    str(p.sku or ""),
                    str(p.nombre or ""),
                    str(p.categoria.nombre if p.categoria else ""),
                    str(float(p.stock_actual or 0)),
                    str(float(p.stock_minimo or 0)),
                    f"${costo_real:.2f}",
                    f"${valor_total:.2f}",
                ]
            )

        # Crear tabla
        tabla = Table(
            datos,
            colWidths=[
                1 * inch,
                1.8 * inch,
                1.2 * inch,
                0.9 * inch,
                0.9 * inch,
                1 * inch,
                1 * inch,
            ],
        )
        tabla.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#003366")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 9),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 10),
                    ("GRID", (0, 0), (-1, -1), 1, colors.black),
                    ("FONTSIZE", (0, 1), (-1, -1), 8),
                    (
                        "ROWBACKGROUNDS",
                        (0, 1),
                        (-1, -1),
                        [colors.white, colors.HexColor("#F0F0F0")],
                    ),
                ]
            )
        )
        story.append(tabla)

        # Generar PDF
        doc.build(story)
        pdf_buffer.seek(0)

        return send_file(
            pdf_buffer,
            mimetype="application/pdf",
            as_attachment=True,
            download_name=f'Inventario_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf',
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================================
# ANíLISIS AVANZADO: PEPS/FIFO, FLUJOS Y CICLO DE VIDA
# ============================================================================


@reportes_bp.route("/analisis-peps-fifo", methods=["GET"])
@jwt_required_flexible()
def get_analisis_peps_fifo():
    """
    Análisis PEPS/FIFO de los productos en almacén - CON DATOS REALES DE LOTES
    PEPS (Primero en Entrar, Primero en Salir) = FIFO
    """
    try:
        from src.models.inventario import Lote

        # Obtener productos que tengan lotes con cantidad disponible > 0
        productos_ids_con_lotes = (
            db.session.query(Lote.producto_id)
            .filter(Lote.cantidad_disponible > 0)
            .distinct()
            .all()
        )
        producto_ids = [p[0] for p in productos_ids_con_lotes]

        # Si no hay lotes, buscar productos con stock en tabla de productos
        if not producto_ids:
            productos = Producto.query.filter(Producto.stock_actual > 0).all()
        else:
            productos = Producto.query.filter(Producto.id.in_(producto_ids)).all()

        analisis = []

        for p in productos:
            # Obtener lotes del producto ordenados por fecha de entrada (FIFO)
            lotes = (
                Lote.query.filter_by(producto_id=p.id)
                .order_by(Lote.fecha_entrada.asc())
                .all()
            )

            # Construir lista de lotes con datos reales
            lotes_data = []
            fecha_entrada_mas_antigua = None

            for lote in lotes:
                if lote.cantidad_disponible > 0:
                    # Usar costo del lote o del producto, fallback a 0
                    costo_lote = (
                        float(lote.costo_unitario)
                        if lote.costo_unitario
                        else float(p.costo_promedio or p.costo_unitario or 0)
                    )

                    lotes_data.append(
                        {
                            "lote_id": lote.id,
                            "codigo_lote": lote.codigo_lote,
                            "cantidad": float(lote.cantidad_disponible),
                            "costo_unitario": costo_lote,
                            "fecha_entrada": (
                                str(lote.fecha_entrada) if lote.fecha_entrada else None
                            ),
                            "fecha_vencimiento": (
                                str(lote.fecha_vencimiento)
                                if lote.fecha_vencimiento
                                else None
                            ),
                            "valor_lote": float(lote.cantidad_disponible) * costo_lote,
                        }
                    )
                    if fecha_entrada_mas_antigua is None:
                        fecha_entrada_mas_antigua = lote.fecha_entrada

            # Si no hay lotes, usar stock actual
            if not lotes_data and float(p.stock_actual) > 0:
                lotes_data.append(
                    {
                        "lote_id": None,
                        "codigo_lote": "SIN-LOTE-ASIGNADO",
                        "cantidad": float(p.stock_actual),
                        "costo_unitario": float(
                            p.costo_promedio or p.costo_unitario or 0
                        ),
                        "fecha_entrada": None,
                        "fecha_vencimiento": None,
                        "valor_lote": float(p.stock_actual)
                        * float(p.costo_promedio or p.costo_unitario or 0),
                    }
                )

            stock_actual = float(p.stock_actual) or 0
            costo_unitario = float(p.costo_promedio or p.costo_unitario or 0)

            analisis.append(
                {
                    "producto_id": p.id,
                    "sku": p.sku,
                    "nombre": p.nombre,
                    "stock_actual": stock_actual,
                    "costo_unitario": costo_unitario,
                    "valor_total_inventario": stock_actual * costo_unitario,
                    "fecha_entrada_mas_antigua": (
                        str(fecha_entrada_mas_antigua)
                        if fecha_entrada_mas_antigua
                        else None
                    ),
                    "lotes": lotes_data,
                }
            )

        return (
            jsonify(
                {
                    "success": True,
                    "data": analisis,
                    "resumen": {
                        "productos_analizados": len(analisis),
                    },
                }
            ),
            200,
        )
    except Exception as e:
        import traceback

        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


def get_flujo_cadena_suministro():
    """
    Análisis del flujo de la cadena de suministro:
    Compras â†’ Recepción â†’ Almacenamiento â†’ Salida â†’ Distribución
    """
    try:
        periodo_dias = request.args.get("dias", 30, type=int)
        fecha_inicio = datetime.now() - timedelta(days=periodo_dias)

        # 1. COMPRAS: í“rdenes creadas
        ordenes_compra = OrdenCompra.query.filter(
            OrdenCompra.fecha_creacion >= fecha_inicio
        ).all()

        # 2. RECEPCIí“N: Facturas recibidas
        facturas = Factura.query.filter(Factura.fecha_factura >= fecha_inicio).all()

        # 3. ENTRADAS AL ALMACí‰N
        entradas = MovimientoInventario.query.filter(
            and_(
                MovimientoInventario.tipo == "ENTRADA",
                MovimientoInventario.fecha >= fecha_inicio,
            )
        ).all()

        # 4. SALIDAS DEL ALMACí‰N
        salidas = MovimientoInventario.query.filter(
            and_(
                MovimientoInventario.tipo == "SALIDA",
                MovimientoInventario.fecha >= fecha_inicio,
            )
        ).all()

        # 5. REQUISICIONES COMPLETADAS (Estado: Recibida)
        requisiciones_completadas = Requisicion.query.filter(
            and_(
                Requisicion.estado == "Recibida",
                Requisicion.fecha_solicitud >= fecha_inicio,
            )
        ).all()

        total_entradas = sum(m.cantidad for m in entradas)
        total_salidas = sum(m.cantidad for m in salidas)

        flujo = {
            "periodo_dias": periodo_dias,
            "etapas": {
                "compras": {
                    "cantidad": len(ordenes_compra),
                    "valor_total": sum(float(o.total or 0) for o in ordenes_compra),
                    "estados": {
                        "pendiente": len(
                            [o for o in ordenes_compra if o.estado == "Pendiente"]
                        ),
                        "en_transito": len(
                            [o for o in ordenes_compra if o.estado == "En Tránsito"]
                        ),
                        "recibida": len(
                            [o for o in ordenes_compra if o.estado == "Recibida"]
                        ),
                        "pendiente_facturacion": len(
                            [
                                o
                                for o in ordenes_compra
                                if o.estado == "Pendiente Facturación"
                            ]
                        ),
                    },
                },
                "recepcion": {
                    "cantidad": len(facturas),
                    "valor_total": sum(float(f.total or 0) for f in facturas),
                    "estados": {
                        "borrador": len(
                            [f for f in facturas if f.estado == "Borrador"]
                        ),
                        "completada": len(
                            [f for f in facturas if f.estado == "Completada"]
                        ),
                        "cancelada": len(
                            [f for f in facturas if f.estado == "Cancelada"]
                        ),
                    },
                },
                "almacenamiento_entrada": {
                    "cantidad_movimientos": len(entradas),
                    "cantidad_total": float(total_entradas),
                },
                "almacenamiento_salida": {
                    "cantidad_movimientos": len(salidas),
                    "cantidad_total": float(total_salidas),
                },
                "distribucion": {
                    "requisiciones_completadas": len(requisiciones_completadas),
                    "tasa_cumplimiento": calcular_tasa_cumplimiento(
                        requisiciones_completadas, fecha_inicio
                    ),
                },
            },
            "eficiencia": {
                "flujo_entrada_salida_ratio": (
                    round(total_entradas / total_salidas, 2) if total_salidas > 0 else 0
                ),
                "ordenes_completadas_porcentaje": (
                    round(
                        (
                            len([o for o in ordenes_compra if o.estado == "Recibida"])
                            / len(ordenes_compra)
                            * 100
                        ),
                        2,
                    )
                    if len(ordenes_compra) > 0
                    else 0
                ),
                "tiempo_promedio_compra_dias": round(
                    periodo_dias * 0.5, 1
                ),  # Aproximación
            },
        }

        return jsonify(flujo), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/ciclo-vida-producto", methods=["GET"])
@jwt_required_flexible()
def get_ciclo_vida_producto():
    """
    Análisis del ciclo de vida del producto en el almacén
    Fases: Introducción â†’ Crecimiento â†’ Madurez â†’ Declive
    """
    try:
        productos = Producto.query.all()
        ciclo_vida = []

        for p in productos:
            movimientos = (
                MovimientoInventario.query.filter_by(producto_id=p.id)
                .order_by(MovimientoInventario.fecha.asc())
                .all()
            )

            stock_actual = p.stock_actual or 0
            stock_minimo = p.stock_minimo or 0

            if not movimientos:
                ciclo_vida.append(
                    {
                        "producto_id": p.id,
                        "nombre": p.nombre,
                        "codigo": p.sku,
                        "fase": "Sin movimientos",
                        "descripcion": "Producto sin historial de movimientos",
                        "dias_en_almacen": 0,
                        "stock_actual": float(stock_actual),
                        "stock_minimo": float(stock_minimo),
                        "salidas_primera_mitad": 0.0,
                        "salidas_segunda_mitad": 0.0,
                        "velocidad_consumo_promedio": 0.0,
                        "recomendacion": "Verificar si el producto debe estar en almacen",
                    }
                )
                continue

            # Determinar fase basado en datos
            entrada_movimientos = [m for m in movimientos if m.tipo == "ENTRADA"]
            if not entrada_movimientos:
                ciclo_vida.append(
                    {
                        "producto_id": p.id,
                        "nombre": p.nombre,
                        "codigo": p.sku,
                        "fase": "Sin entradas",
                        "descripcion": "Producto solo con salidas",
                        "dias_en_almacen": 0,
                        "stock_actual": float(stock_actual),
                        "stock_minimo": float(stock_minimo),
                        "salidas_primera_mitad": float(
                            sum(
                                m.cantidad
                                for m in [m for m in movimientos if m.tipo == "SALIDA"]
                            )
                        ),
                        "salidas_segunda_mitad": 0.0,
                        "velocidad_consumo_promedio": 0.0,
                        "recomendacion": "Revisar registros de entrada",
                    }
                )
                continue
            primera_entrada = min([m.fecha for m in entrada_movimientos])
            dias_en_almacen = (datetime.now() - primera_entrada).days

            entradas = entrada_movimientos
            salidas = [m for m in movimientos if m.tipo == "SALIDA"]

            # Filtrar movimientos de entrada y salida
            entradas_prod = [m for m in movimientos if m.tipo == "ENTRADA"]
            salidas_prod = [m for m in movimientos if m.tipo == "SALIDA"]

            # Calcular tendencias
            mitad_dias = dias_en_almacen // 2 if dias_en_almacen > 0 else 1
            salidas_primera_mitad = sum(
                m.cantidad
                for m in salidas_prod
                if (m.fecha - primera_entrada).days < mitad_dias
            )
            salidas_segunda_mitad = sum(
                m.cantidad
                for m in salidas_prod
                if (m.fecha - primera_entrada).days >= mitad_dias
            )

            # Determinar fase
            stock_actual = p.stock_actual or 0
            stock_minimo = p.stock_minimo or 0

            if dias_en_almacen < 30:
                fase = "Introducción"
                descripcion = "Producto nuevo en almacén, estableciendo demanda"
            elif (
                salidas_primera_mitad > salidas_segunda_mitad
                and stock_actual < stock_minimo * 1.5
            ):
                fase = "Crecimiento"
                descripcion = "Demanda creciente, consumo acelerado"
            elif salidas_primera_mitad == salidas_segunda_mitad or (
                salidas_primera_mitad > 0
                and salidas_segunda_mitad > 0
                and abs(salidas_primera_mitad - salidas_segunda_mitad)
                < salidas_primera_mitad * 0.2
            ):
                fase = "Madurez"
                descripcion = "Demanda estable, consumo consistente"
            else:
                fase = "Declive"
                descripcion = "Demanda decreciente, bajo movimiento"

            ciclo_vida.append(
                {
                    "producto_id": p.id,
                    "nombre": p.nombre,
                    "codigo": p.sku,
                    "fase": fase,
                    "descripcion": descripcion,
                    "dias_en_almacen": dias_en_almacen,
                    "stock_actual": float(stock_actual),
                    "stock_minimo": float(stock_minimo),
                    "salidas_primera_mitad": float(salidas_primera_mitad),
                    "salidas_segunda_mitad": float(salidas_segunda_mitad),
                    "velocidad_consumo_promedio": round(
                        float(
                            sum(m.cantidad for m in salidas) / max(dias_en_almacen, 1)
                        ),
                        2,
                    ),
                    "recomendacion": _generar_recomendacion(
                        fase, stock_actual, stock_minimo
                    ),
                }
            )

        return (
            jsonify(
                {
                    "data": ciclo_vida,
                    "resumen": {
                        "introduccion": len(
                            [c for c in ciclo_vida if c["fase"] == "Introducción"]
                        ),
                        "crecimiento": len(
                            [c for c in ciclo_vida if c["fase"] == "Crecimiento"]
                        ),
                        "madurez": len(
                            [c for c in ciclo_vida if c["fase"] == "Madurez"]
                        ),
                        "declive": len(
                            [c for c in ciclo_vida if c["fase"] == "Declive"]
                        ),
                        "sin_movimientos": len(
                            [c for c in ciclo_vida if c["fase"] == "Sin movimientos"]
                        ),
                        "sin_entradas": len(
                            [c for c in ciclo_vida if c["fase"] == "Sin entradas"]
                        ),
                    },
                    "total_productos": len(ciclo_vida),
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


def _generar_recomendacion(fase, stock_actual, stock_minimo):
    """Generar recomendación basada en fase del ciclo de vida"""
    if fase == "Introducción":
        return "Monitorear demanda inicial, mantener stock controlado"
    elif fase == "Crecimiento":
        if stock_actual < stock_minimo:
            return "URGENTE: Reabastecer, demanda creciente"
        return "Mantener stock elevado, preparar para mayor demanda"
    elif fase == "Madurez":
        return "Stock en niveles óptimos, mantener rutina de control"
    else:  # Declive
        if stock_actual > stock_minimo * 2:
            return "Considerar reducción de pedidos, exceso de stock"
        return "Producto en declive, reducir gradualmente compras"


@reportes_bp.route("/kpis-avanzados", methods=["GET"])
@jwt_required_flexible()
def get_kpis_avanzados():
    """
    KPIs avanzados del almacén para análisis gerencial
    """
    try:
        periodo_dias = request.args.get("dias", 30, type=int)
        fecha_inicio = datetime.now() - timedelta(days=periodo_dias)

        productos = Producto.query.all()
        movimientos = MovimientoInventario.query.filter(
            MovimientoInventario.fecha >= fecha_inicio
        ).all()

        # Calcular KPIs - usar costo_promedio (valor real de facturas)
        total_inventario = sum(
            float(p.stock_actual or 0)
            * float(p.costo_promedio or p.costo_unitario or 0)
            for p in productos
        )
        productos_activos = len(
            [p for p in productos if p.stock_actual and p.stock_actual > 0]
        )
        productos_inactivos = len(productos) - productos_activos

        entradas = sum(
            float(m.cantidad or 0) for m in movimientos if m.tipo == "ENTRADA"
        )
        salidas = sum(float(m.cantidad or 0) for m in movimientos if m.tipo == "SALIDA")

        # Precisión del inventario (movimientos vs stock teórico)
        discrepancias = len([m for m in movimientos if m.cantidad == 0])
        precision = (
            ((len(movimientos) - discrepancias) / len(movimientos) * 100)
            if movimientos
            else 100
        )

        # Eficiencia de compras
        ordenes = OrdenCompra.query.filter(
            OrdenCompra.fecha_creacion >= fecha_inicio
        ).all()
        ordenes_completadas = len([o for o in ordenes if o.estado == "Recibida"])
        tasa_cumplimiento_compra = (
            (ordenes_completadas / len(ordenes) * 100) if ordenes else 0
        )

        # Stock crítico
        stock_critico = len(
            [p for p in productos if (p.stock_actual or 0) < (p.stock_minimo or 0)]
        )

        kpis = {
            "inventario": {
                "valor_total": float(total_inventario),
                "productos_activos": productos_activos,
                "productos_inactivos": productos_inactivos,
                "stock_critico": stock_critico,
            },
            "movimiento": {
                "entradas_periodo": float(entradas),
                "salidas_periodo": float(salidas),
                "saldo_neto": float(entradas - salidas),
                "total_movimientos": len(movimientos),
            },
            "eficiencia": {
                "precision_inventario_porcentaje": round(precision, 2),
                "tasa_cumplimiento_compra_porcentaje": round(
                    tasa_cumplimiento_compra, 2
                ),
                "rotacion_promedio": (
                    round(salidas / (total_inventario / 365), 2)
                    if total_inventario > 0
                    else 0
                ),
                "cobertura_de_demanda_porcentaje": (
                    round((salidas / (salidas + entradas) * 100), 2)
                    if (salidas + entradas) > 0
                    else 0
                ),
            },
            "alertas": [
                (
                    "Stock crítico en " + str(stock_critico) + " productos"
                    if stock_critico > 0
                    else None
                ),
                "Precisión de inventario baja" if precision < 95 else None,
                "Productos inactivos detectados" if productos_inactivos > 0 else None,
            ],
        }

        kpis["alertas"] = [a for a in kpis["alertas"] if a is not None]

        return jsonify(kpis), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/inventario/exportar-excel", methods=["GET"])
@jwt_required()
@rate_limit_strict  # Rate limit: 5 exportaciones por hora
def exportar_inventario_excel():
    """Exportar reporte de inventario a Excel"""
    try:
        wb = Workbook()
        ws = wb.active
        ws.title = "Inventario"

        # Estilos
        header_fill = PatternFill(
            start_color="003366", end_color="003366", fill_type="solid"
        )
        header_font = Font(color="FFFFFF", bold=True, size=11)
        border = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin"),
        )

        # Título
        ws["A1"] = f"REPORTE DE INVENTARIO"
        ws["A1"].font = Font(bold=True, size=14)
        ws.merge_cells("A1:G1")
        ws["A1"].alignment = Alignment(horizontal="center")

        ws["A2"] = f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}"
        ws.merge_cells("A2:G2")

        # Encabezados
        headers = [
            "SKU",
            "Nombre",
            "Categoría",
            "Stock Actual",
            "Stock Mínimo",
            "Precio Unitario",
            "Valor Total",
        ]
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=4, column=col_num)
            cell.value = header
            cell.fill = header_fill
            cell.font = header_font
            cell.border = border
            cell.alignment = Alignment(horizontal="center")

        # Datos - usar costo_promedio (valor real de facturas)
        productos = Producto.query.all()
        for row_num, p in enumerate(productos, 5):
            costo_real = float(p.costo_promedio or p.costo_unitario or 0)
            valor_total = float(p.stock_actual or 0) * costo_real

            ws.cell(row=row_num, column=1).value = p.sku or ""
            ws.cell(row=row_num, column=2).value = p.nombre or ""
            ws.cell(row=row_num, column=3).value = (
                p.categoria.nombre if p.categoria else ""
            )
            ws.cell(row=row_num, column=4).value = float(p.stock_actual or 0)
            ws.cell(row=row_num, column=5).value = float(p.stock_minimo or 0)
            ws.cell(row=row_num, column=6).value = costo_real
            ws.cell(row=row_num, column=7).value = valor_total

            # Formato de níºmeros
            ws.cell(row=row_num, column=6).number_format = "$#,##0.00"
            ws.cell(row=row_num, column=7).number_format = "$#,##0.00"

            for col in range(1, 8):
                ws.cell(row=row_num, column=col).border = border

        # Ajustar ancho de columnas
        ws.column_dimensions["A"].width = 10
        ws.column_dimensions["B"].width = 20
        ws.column_dimensions["C"].width = 12
        ws.column_dimensions["D"].width = 12
        ws.column_dimensions["E"].width = 12
        ws.column_dimensions["F"].width = 15
        ws.column_dimensions["G"].width = 15

        # Guardar en buffer
        excel_buffer = BytesIO()
        wb.save(excel_buffer)
        excel_buffer.seek(0)

        return send_file(
            excel_buffer,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            as_attachment=True,
            download_name=f'Inventario_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx',
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ========== NUEVOS REPORTES CON DISEí‘O CORPORATIVO ==========


@reportes_bp.route("/descargar-pdf/resumen-inventario", methods=["GET"])
@jwt_required_flexible()
@rate_limit_strict  # Rate limit: 5 exportaciones por hora
def descargar_pdf_resumen_inventario():
    """Descarga reporte de inventario en PDF con diseño corporativo"""
    try:
        from src.utils.report_generators import ReportPDFGenerator

        # Obtener productos
        productos = Producto.query.all()
        productos_data = []

        for p in productos:
            productos_data.append(
                {
                    "sku": p.sku or "-",
                    "nombre": p.nombre or "-",
                    "categoria": p.categoria.nombre if p.categoria else "-",
                    "stock_actual": float(p.stock_actual or 0),
                    "stock_minimo": float(p.stock_minimo or 0),
                    "costo_unitario": float(p.costo_promedio or p.costo_unitario or 0),
                }
            )

        # Generar PDF
        generator = ReportPDFGenerator(title="REPORTE DE INVENTARIO")
        pdf_buffer = generator.generate_inventory_report(productos_data)

        return send_file(
            pdf_buffer,
            mimetype="application/pdf",
            as_attachment=True,
            download_name=f'Inventario_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf',
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/descargar-excel/resumen-inventario", methods=["GET"])
@jwt_required_flexible()
@rate_limit_strict  # Rate limit: 5 exportaciones por hora
def descargar_excel_resumen_inventario():
    """Descarga reporte de inventario en Excel con diseño corporativo"""
    try:
        from src.utils.report_generators import ReportExcelGenerator

        # Obtener productos
        productos = Producto.query.all()
        productos_data = []

        for p in productos:
            productos_data.append(
                {
                    "sku": p.sku or "-",
                    "nombre": p.nombre or "-",
                    "categoria": p.categoria.nombre if p.categoria else "-",
                    "stock_actual": float(p.stock_actual or 0),
                    "stock_minimo": float(p.stock_minimo or 0),
                    "costo_unitario": float(p.costo_promedio or p.costo_unitario or 0),
                }
            )

        # Generar Excel
        generator = ReportExcelGenerator()
        wb = generator.generate_inventory_report(productos_data)

        # Guardar en buffer
        excel_buffer = BytesIO()
        wb.save(excel_buffer)
        excel_buffer.seek(0)

        return send_file(
            excel_buffer,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            as_attachment=True,
            download_name=f'Inventario_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx',
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/descargar-pdf/movimientos", methods=["GET"])
@jwt_required_flexible()
@rate_limit_strict  # Rate limit: 5 exportaciones por hora
def descargar_pdf_movimientos():
    """Descarga reporte de movimientos en PDF con diseño corporativo"""
    try:
        from src.utils.report_generators import ReportPDFGenerator

        # Obtener movimientos
        movimientos = MovimientoInventario.query.all()
        movimientos_data = []

        for m in movimientos:
            movimientos_data.append(
                {
                    "fecha_movimiento": (
                        m.fecha.strftime("%d/%m/%Y") if m.fecha else "-"
                    ),
                    "producto_nombre": m.producto.nombre if m.producto else "-",
                    "tipo": m.tipo or "-",
                    "cantidad": float(m.cantidad or 0),
                    "usuario_nombre": m.usuario.nombre if m.usuario else "-",
                    "observaciones": m.observaciones or "-",
                }
            )

        # Generar PDF
        generator = ReportPDFGenerator(title="REPORTE DE MOVIMIENTOS")
        pdf_buffer = generator.generate_movement_report(movimientos_data)

        return send_file(
            pdf_buffer,
            mimetype="application/pdf",
            as_attachment=True,
            download_name=f'Movimientos_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf',
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/descargar-excel/movimientos", methods=["GET"])
@jwt_required_flexible()
@rate_limit_strict  # Rate limit: 5 exportaciones por hora
def descargar_excel_movimientos():
    """Descarga reporte de movimientos en Excel con diseño corporativo"""
    try:
        from src.utils.report_generators import ReportExcelGenerator

        # Obtener movimientos
        movimientos = MovimientoInventario.query.all()
        movimientos_data = []

        for m in movimientos:
            movimientos_data.append(
                {
                    "fecha_movimiento": (
                        m.fecha.strftime("%d/%m/%Y") if m.fecha else "-"
                    ),
                    "producto_nombre": m.producto.nombre if m.producto else "-",
                    "tipo": m.tipo or "-",
                    "cantidad": float(m.cantidad or 0),
                    "usuario_nombre": m.usuario.nombre if m.usuario else "-",
                    "observaciones": m.observaciones or "-",
                }
            )

        # Generar Excel
        generator = ReportExcelGenerator()
        wb = generator.generate_movement_report(movimientos_data)

        # Guardar en buffer
        excel_buffer = BytesIO()
        wb.save(excel_buffer)
        excel_buffer.seek(0)

        return send_file(
            excel_buffer,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            as_attachment=True,
            download_name=f'Movimientos_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx',
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ANíLISIS AVANZADOS - DESCARGAS PDF/EXCEL
# ============================================================================


@reportes_bp.route("/descargar-pdf/analisis-peps-fifo", methods=["GET"])
@jwt_required_flexible()
def descargar_pdf_peps_fifo():
    """Descarga análisis PEPS/FIFO en PDF"""
    try:
        from src.utils.report_generators import ReportPDFGenerator

        # Obtener datos del análisis
        productos = Producto.query.all()
        analisis = []

        for p in productos:
            movimientos = (
                MovimientoInventario.query.filter_by(producto_id=p.id)
                .order_by(MovimientoInventario.fecha.asc())
                .all()
            )

            entradas = sum(m.cantidad for m in movimientos if m.tipo == "ENTRADA")
            salidas = sum(m.cantidad for m in movimientos if m.tipo == "SALIDA")
            stock_actual = p.stock_actual or 0

            rotacion = salidas / stock_actual if stock_actual > 0 else 0
            dias_promedio = 365 / rotacion if rotacion > 0 else 0

            edad_promedio = 0
            if movimientos:
                ages = [
                    (datetime.now() - m.fecha).days
                    for m in movimientos
                    if m.tipo == "ENTRADA"
                ]
                edad_promedio = sum(ages) / len(ages) if ages else 0

            analisis.append(
                {
                    "nombre": p.nombre,
                    "codigo": p.sku,
                    "stock_actual": float(stock_actual),
                    "stock_minimo": float(p.stock_minimo or 0),
                    "rotacion": round(rotacion, 2),
                    "dias_inventario": round(dias_promedio, 2),
                    "edad_promedio": round(edad_promedio, 1),
                    "eficiencia": (
                        "í“ptima"
                        if 30 < dias_promedio < 90
                        else ("Alta" if dias_promedio <= 30 else "Baja")
                    ),
                }
            )

        generator = ReportPDFGenerator(title="ANíLISIS PEPS/FIFO")
        pdf_buffer = generator.generate_analysis_peps_fifo(analisis)

        return send_file(
            pdf_buffer,
            mimetype="application/pdf",
            as_attachment=True,
            download_name=f'Analisis_PEPS_FIFO_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf',
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/descargar-excel/analisis-peps-fifo", methods=["GET"])
@jwt_required_flexible()
def descargar_excel_peps_fifo():
    """Descarga análisis PEPS/FIFO en Excel"""
    try:
        from src.utils.report_generators import ReportExcelGenerator

        productos = Producto.query.all()
        analisis = []

        for p in productos:
            movimientos = (
                MovimientoInventario.query.filter_by(producto_id=p.id)
                .order_by(MovimientoInventario.fecha.asc())
                .all()
            )

            entradas = sum(m.cantidad for m in movimientos if m.tipo == "ENTRADA")
            salidas = sum(m.cantidad for m in movimientos if m.tipo == "SALIDA")
            stock_actual = p.stock_actual or 0

            rotacion = salidas / stock_actual if stock_actual > 0 else 0
            dias_promedio = 365 / rotacion if rotacion > 0 else 0

            edad_promedio = 0
            if movimientos:
                ages = [
                    (datetime.now() - m.fecha).days
                    for m in movimientos
                    if m.tipo == "ENTRADA"
                ]
                edad_promedio = sum(ages) / len(ages) if ages else 0

            analisis.append(
                {
                    "nombre": p.nombre,
                    "codigo": p.sku,
                    "stock_actual": float(stock_actual),
                    "stock_minimo": float(p.stock_minimo or 0),
                    "rotacion": round(rotacion, 2),
                    "dias_inventario": round(dias_promedio, 2),
                    "edad_promedio": round(edad_promedio, 1),
                    "eficiencia": (
                        "í“ptima"
                        if 30 < dias_promedio < 90
                        else ("Alta" if dias_promedio <= 30 else "Baja")
                    ),
                }
            )

        generator = ReportExcelGenerator()
        wb = generator.generate_analysis_peps_fifo(analisis)

        excel_buffer = BytesIO()
        wb.save(excel_buffer)
        excel_buffer.seek(0)

        return send_file(
            excel_buffer,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            as_attachment=True,
            download_name=f'Analisis_PEPS_FIFO_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx',
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/descargar-pdf/ciclo-vida", methods=["GET"])
@jwt_required_flexible()
def descargar_pdf_ciclo_vida():
    """Descarga análisis ciclo de vida en PDF"""
    try:
        from src.utils.report_generators import ReportPDFGenerator

        productos = Producto.query.all()
        ciclo_vida = []

        for p in productos:
            movimientos = (
                MovimientoInventario.query.filter_by(producto_id=p.id)
                .order_by(MovimientoInventario.fecha.asc())
                .all()
            )

            stock_actual = p.stock_actual or 0
            stock_minimo = p.stock_minimo or 0

            if not movimientos:
                ciclo_vida.append(
                    {
                        "nombre": p.nombre,
                        "codigo": p.sku,
                        "fase": "Sin movimientos",
                        "dias_almacen": 0,
                        "stock_actual": float(stock_actual),
                        "stock_minimo": float(stock_minimo),
                        "salidas_primera_mitad": 0.0,
                        "salidas_segunda_mitad": 0.0,
                    }
                )
                continue

            entrada_movimientos = [m for m in movimientos if m.tipo == "ENTRADA"]
            if not entrada_movimientos:
                ciclo_vida.append(
                    {
                        "nombre": p.nombre,
                        "codigo": p.sku,
                        "fase": "Sin entradas",
                        "dias_almacen": 0,
                        "stock_actual": float(stock_actual),
                        "stock_minimo": float(stock_minimo),
                        "salidas_primera_mitad": float(
                            sum(m.cantidad for m in movimientos if m.tipo == "SALIDA")
                        ),
                        "salidas_segunda_mitad": 0.0,
                    }
                )
                continue

            primera_entrada = min([m.fecha for m in entrada_movimientos])
            dias_en_almacen = (datetime.now() - primera_entrada).days

            salidas_prod = [m for m in movimientos if m.tipo == "SALIDA"]
            mitad_dias = dias_en_almacen // 2 if dias_en_almacen > 0 else 1
            salidas_primera_mitad = sum(
                m.cantidad
                for m in salidas_prod
                if (m.fecha - primera_entrada).days < mitad_dias
            )
            salidas_segunda_mitad = sum(
                m.cantidad
                for m in salidas_prod
                if (m.fecha - primera_entrada).days >= mitad_dias
            )

            stock_actual = p.stock_actual or 0
            stock_minimo = p.stock_minimo or 0

            if dias_en_almacen < 30:
                fase = "Introducción"
            elif (
                salidas_primera_mitad > salidas_segunda_mitad
                and stock_actual < stock_minimo * 1.5
            ):
                fase = "Crecimiento"
            elif salidas_primera_mitad == salidas_segunda_mitad or (
                salidas_primera_mitad > 0
                and salidas_segunda_mitad > 0
                and abs(salidas_primera_mitad - salidas_segunda_mitad)
                < salidas_primera_mitad * 0.2
            ):
                fase = "Madurez"
            else:
                fase = "Declive"

            ciclo_vida.append(
                {
                    "nombre": p.nombre,
                    "codigo": p.sku,
                    "fase": fase,
                    "dias_almacen": dias_en_almacen,
                    "stock_actual": float(stock_actual),
                    "stock_minimo": float(stock_minimo),
                    "salidas_primera_mitad": float(salidas_primera_mitad),
                    "salidas_segunda_mitad": float(salidas_segunda_mitad),
                }
            )

        generator = ReportPDFGenerator(title="ANíLISIS CICLO DE VIDA DE PRODUCTOS")
        pdf_buffer = generator.generate_analysis_ciclo_vida(ciclo_vida)

        return send_file(
            pdf_buffer,
            mimetype="application/pdf",
            as_attachment=True,
            download_name=f'Ciclo_Vida_Productos_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf',
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/descargar-excel/ciclo-vida", methods=["GET"])
@jwt_required_flexible()
def descargar_excel_ciclo_vida():
    """Descarga análisis ciclo de vida en Excel"""
    try:
        from src.utils.report_generators import ReportExcelGenerator

        productos = Producto.query.all()
        ciclo_vida = []

        for p in productos:
            movimientos = (
                MovimientoInventario.query.filter_by(producto_id=p.id)
                .order_by(MovimientoInventario.fecha.asc())
                .all()
            )

            stock_actual = p.stock_actual or 0
            stock_minimo = p.stock_minimo or 0

            if not movimientos:
                ciclo_vida.append(
                    {
                        "nombre": p.nombre,
                        "codigo": p.sku,
                        "fase": "Sin movimientos",
                        "dias_almacen": 0,
                        "stock_actual": float(stock_actual),
                        "stock_minimo": float(stock_minimo),
                        "salidas_primera_mitad": 0.0,
                        "salidas_segunda_mitad": 0.0,
                    }
                )
                continue

            entrada_movimientos = [m for m in movimientos if m.tipo == "ENTRADA"]
            if not entrada_movimientos:
                ciclo_vida.append(
                    {
                        "nombre": p.nombre,
                        "codigo": p.sku,
                        "fase": "Sin entradas",
                        "dias_almacen": 0,
                        "stock_actual": float(stock_actual),
                        "stock_minimo": float(stock_minimo),
                        "salidas_primera_mitad": float(
                            sum(m.cantidad for m in movimientos if m.tipo == "SALIDA")
                        ),
                        "salidas_segunda_mitad": 0.0,
                    }
                )
                continue

            primera_entrada = min([m.fecha for m in entrada_movimientos])
            dias_en_almacen = (datetime.now() - primera_entrada).days

            salidas_prod = [m for m in movimientos if m.tipo == "SALIDA"]
            mitad_dias = dias_en_almacen // 2 if dias_en_almacen > 0 else 1
            salidas_primera_mitad = sum(
                m.cantidad
                for m in salidas_prod
                if (m.fecha - primera_entrada).days < mitad_dias
            )
            salidas_segunda_mitad = sum(
                m.cantidad
                for m in salidas_prod
                if (m.fecha - primera_entrada).days >= mitad_dias
            )

            stock_actual = p.stock_actual or 0
            stock_minimo = p.stock_minimo or 0

            if dias_en_almacen < 30:
                fase = "Introducción"
            elif (
                salidas_primera_mitad > salidas_segunda_mitad
                and stock_actual < stock_minimo * 1.5
            ):
                fase = "Crecimiento"
            elif salidas_primera_mitad == salidas_segunda_mitad or (
                salidas_primera_mitad > 0
                and salidas_segunda_mitad > 0
                and abs(salidas_primera_mitad - salidas_segunda_mitad)
                < salidas_primera_mitad * 0.2
            ):
                fase = "Madurez"
            else:
                fase = "Declive"

            ciclo_vida.append(
                {
                    "nombre": p.nombre,
                    "codigo": p.sku,
                    "fase": fase,
                    "dias_almacen": dias_en_almacen,
                    "stock_actual": float(stock_actual),
                    "stock_minimo": float(stock_minimo),
                    "salidas_primera_mitad": float(salidas_primera_mitad),
                    "salidas_segunda_mitad": float(salidas_segunda_mitad),
                }
            )

        generator = ReportExcelGenerator()
        wb = generator.generate_analysis_ciclo_vida(ciclo_vida)

        excel_buffer = BytesIO()
        wb.save(excel_buffer)
        excel_buffer.seek(0)

        return send_file(
            excel_buffer,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            as_attachment=True,
            download_name=f'Ciclo_Vida_Productos_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx',
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# REPORTE COMPLETO - ANíLISIS AVANZADOS
# ============================================================================


@reportes_bp.route("/descargar-pdf/reporte-avanzado-completo", methods=["GET"])
@jwt_required_flexible()
def descargar_pdf_reporte_completo():
    """Descarga reporte completo de análisis avanzados en PDF"""
    try:
        from src.utils.report_generators import ReportPDFGenerator

        # Obtener todos los datos necesarios
        productos = Producto.query.all()

        # 1. ANíLISIS PEPS/FIFO
        analisis_peps = []
        for p in productos:
            movimientos = (
                MovimientoInventario.query.filter_by(producto_id=p.id)
                .order_by(MovimientoInventario.fecha.asc())
                .all()
            )

            entradas = sum(m.cantidad for m in movimientos if m.tipo == "ENTRADA")
            salidas = sum(m.cantidad for m in movimientos if m.tipo == "SALIDA")
            stock_actual = p.stock_actual or 0
            rotacion = salidas / stock_actual if stock_actual > 0 else 0
            dias_promedio = 365 / rotacion if rotacion > 0 else 0

            edad_promedio = 0
            if movimientos:
                ages = [
                    (datetime.now() - m.fecha).days
                    for m in movimientos
                    if m.tipo == "ENTRADA"
                ]
                edad_promedio = sum(ages) / len(ages) if ages else 0

            analisis_peps.append(
                {
                    "nombre": p.nombre,
                    "codigo": p.sku,
                    "stock_actual": float(stock_actual),
                    "rotacion": round(rotacion, 2),
                    "dias_inventario": round(dias_promedio, 2),
                    "eficiencia": (
                        "í“ptima"
                        if 30 < dias_promedio < 90
                        else ("Alta" if dias_promedio <= 30 else "Baja")
                    ),
                }
            )

        # 2. CICLO DE VIDA
        ciclo_vida = []
        for p in productos:
            movimientos = (
                MovimientoInventario.query.filter_by(producto_id=p.id)
                .order_by(MovimientoInventario.fecha.asc())
                .all()
            )

            if not movimientos:
                continue

            entrada_movimientos = [m for m in movimientos if m.tipo == "ENTRADA"]
            if not entrada_movimientos:
                continue

            primera_entrada = min([m.fecha for m in entrada_movimientos])
            dias_en_almacen = (datetime.now() - primera_entrada).days

            salidas_prod = [m for m in movimientos if m.tipo == "SALIDA"]
            mitad_dias = dias_en_almacen // 2 if dias_en_almacen > 0 else 1
            salidas_primera_mitad = sum(
                m.cantidad
                for m in salidas_prod
                if (m.fecha - primera_entrada).days < mitad_dias
            )
            salidas_segunda_mitad = sum(
                m.cantidad
                for m in salidas_prod
                if (m.fecha - primera_entrada).days >= mitad_dias
            )

            if dias_en_almacen < 30:
                fase = "Introducción"
            elif salidas_primera_mitad > salidas_segunda_mitad:
                fase = "Crecimiento"
            elif (
                abs(salidas_primera_mitad - salidas_segunda_mitad)
                < salidas_primera_mitad * 0.2
            ):
                fase = "Madurez"
            else:
                fase = "Declive"

            ciclo_vida.append(
                {
                    "nombre": p.nombre,
                    "codigo": p.sku,
                    "fase": fase,
                    "dias_almacen": dias_en_almacen,
                }
            )

        generator = ReportPDFGenerator(title="REPORTE COMPLETO DE ANíLISIS AVANZADOS")
        pdf_buffer = generator.generate_complete_advanced_analysis(
            analisis_peps, ciclo_vida
        )

        return send_file(
            pdf_buffer,
            mimetype="application/pdf",
            as_attachment=True,
            download_name=f'Reporte_Analisis_Avanzado_Completo_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf',
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/descargar-excel/reporte-avanzado-completo", methods=["GET"])
@jwt_required_flexible()
def descargar_excel_reporte_completo():
    """Descarga reporte completo de análisis avanzados en Excel"""
    try:
        from src.utils.report_generators import ReportExcelGenerator

        # Obtener todos los datos necesarios
        productos = Producto.query.all()

        # 1. ANíLISIS PEPS/FIFO
        analisis_peps = []
        for p in productos:
            movimientos = (
                MovimientoInventario.query.filter_by(producto_id=p.id)
                .order_by(MovimientoInventario.fecha.asc())
                .all()
            )

            entradas = sum(m.cantidad for m in movimientos if m.tipo == "ENTRADA")
            salidas = sum(m.cantidad for m in movimientos if m.tipo == "SALIDA")
            stock_actual = p.stock_actual or 0
            rotacion = salidas / stock_actual if stock_actual > 0 else 0
            dias_promedio = 365 / rotacion if rotacion > 0 else 0

            edad_promedio = 0
            if movimientos:
                ages = [
                    (datetime.now() - m.fecha).days
                    for m in movimientos
                    if m.tipo == "ENTRADA"
                ]
                edad_promedio = sum(ages) / len(ages) if ages else 0

            analisis_peps.append(
                {
                    "nombre": p.nombre,
                    "codigo": p.sku,
                    "stock_actual": float(stock_actual),
                    "rotacion": round(rotacion, 2),
                    "dias_inventario": round(dias_promedio, 2),
                    "eficiencia": (
                        "í“ptima"
                        if 30 < dias_promedio < 90
                        else ("Alta" if dias_promedio <= 30 else "Baja")
                    ),
                }
            )

        # 2. CICLO DE VIDA
        ciclo_vida = []
        for p in productos:
            movimientos = (
                MovimientoInventario.query.filter_by(producto_id=p.id)
                .order_by(MovimientoInventario.fecha.asc())
                .all()
            )

            if not movimientos:
                continue

            entrada_movimientos = [m for m in movimientos if m.tipo == "ENTRADA"]
            if not entrada_movimientos:
                continue

            primera_entrada = min([m.fecha for m in entrada_movimientos])
            dias_en_almacen = (datetime.now() - primera_entrada).days

            salidas_prod = [m for m in movimientos if m.tipo == "SALIDA"]
            mitad_dias = dias_en_almacen // 2 if dias_en_almacen > 0 else 1
            salidas_primera_mitad = sum(
                m.cantidad
                for m in salidas_prod
                if (m.fecha - primera_entrada).days < mitad_dias
            )
            salidas_segunda_mitad = sum(
                m.cantidad
                for m in salidas_prod
                if (m.fecha - primera_entrada).days >= mitad_dias
            )

            if dias_en_almacen < 30:
                fase = "Introducción"
            elif salidas_primera_mitad > salidas_segunda_mitad:
                fase = "Crecimiento"
            elif (
                abs(salidas_primera_mitad - salidas_segunda_mitad)
                < salidas_primera_mitad * 0.2
            ):
                fase = "Madurez"
            else:
                fase = "Declive"

            ciclo_vida.append(
                {
                    "nombre": p.nombre,
                    "codigo": p.sku,
                    "fase": fase,
                    "dias_almacen": dias_en_almacen,
                }
            )

        generator = ReportExcelGenerator()
        wb = generator.generate_complete_advanced_analysis(analisis_peps, ciclo_vida)

        excel_buffer = BytesIO()
        wb.save(excel_buffer)
        excel_buffer.seek(0)

        return send_file(
            excel_buffer,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            as_attachment=True,
            download_name=f'Reporte_Analisis_Avanzado_Completo_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx',
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================
# REPORTES DE BALANCE FINANCIERO (Facturas vs Requisiciones)
# ============================================================


@reportes_bp.route("/balance-financiero", methods=["GET"])
@jwt_required_flexible()
def get_balance_financiero():
    """
    Reporte CONCENTRADO: Balance Financiero
    Total Facturas (entradas) - Total Requisiciones Entregadas (salidas)
    """
    try:
        from src.models.compras import Factura
        from src.models.requisiciones import Requisicion, RequisicionDetalle
        from src.models.inventario import Producto

        # Filtros opcionales - convertir de string a datetime
        fecha_inicio_str = request.args.get("fecha_inicio")
        fecha_fin_str = request.args.get("fecha_fin")
        fecha_inicio = None
        fecha_fin = None

        # Convertir fechas de string (YYYY-MM-DD) a date
        if fecha_inicio_str:
            try:
                fecha_inicio = datetime.strptime(fecha_inicio_str, "%Y-%m-%d").date()
            except (ValueError, TypeError):
                pass

        if fecha_fin_str:
            try:
                fecha_fin = datetime.strptime(fecha_fin_str, "%Y-%m-%d").date()
            except (ValueError, TypeError):
                pass

        # === ENTRADAS: Facturas completadas ===
        query_facturas = Factura.query.filter(Factura.estado == "Completada")
        if fecha_inicio:
            query_facturas = query_facturas.filter(
                func.date(Factura.fecha_factura) >= fecha_inicio
            )
        if fecha_fin:
            query_facturas = query_facturas.filter(
                func.date(Factura.fecha_factura) <= fecha_fin
            )

        facturas = query_facturas.all()
        # Aplicar IVA (16%) a las facturas para mantener consistencia con otros módulos
        total_facturas = sum(float(f.total or 0) for f in facturas) * 1.16
        cantidad_facturas = len(facturas)

        # === SALIDAS: Requisiciones entregadas ===
        query_requisiciones = Requisicion.query.filter(
            Requisicion.estado.in_(
                [
                    "Entregada",
                    "entregada",
                    "Completada",
                    "completada",
                    "Recibida",
                    "recibida",
                ]
            )
        )
        if fecha_inicio:
            query_requisiciones = query_requisiciones.filter(
                func.date(Requisicion.fecha_entrega) >= fecha_inicio
            )
        if fecha_fin:
            query_requisiciones = query_requisiciones.filter(
                func.date(Requisicion.fecha_entrega) <= fecha_fin
            )

        requisiciones = query_requisiciones.all()

        # Calcular valor de cada requisición (cantidad_entregada * costo_unitario del producto)
        total_requisiciones = 0
        cantidad_requisiciones = len(requisiciones)

        for req in requisiciones:
            for detalle in req.detalles:
                cantidad = float(
                    detalle.cantidad_entregada or detalle.cantidad_solicitada or 0
                )
                producto = Producto.query.get(detalle.producto_id)
                if producto:
                    costo = float(
                        producto.costo_promedio or producto.costo_unitario or 0
                    )
                    total_requisiciones += cantidad * costo

        # Aplicar IVA (16%) a las requisiciones para mantener consistencia
        total_requisiciones = total_requisiciones * 1.16

        # === BALANCE ===
        balance = total_facturas - total_requisiciones

        logger.info(
            f"Balance financiero - Facturas: {cantidad_facturas}, Total: ${total_facturas}, Requisiciones: {cantidad_requisiciones}, Total: ${total_requisiciones}"
        )

        return (
            jsonify(
                {
                    "success": True,
                    "reporte": "concentrado",
                    "periodo": {
                        "fecha_inicio": fecha_inicio or "Todo",
                        "fecha_fin": fecha_fin or "Todo",
                    },
                    "entradas": {
                        "concepto": "Facturas Completadas",
                        "cantidad": cantidad_facturas,
                        "monto_total": round(total_facturas, 2),
                    },
                    "salidas": {
                        "concepto": "Requisiciones Entregadas",
                        "cantidad": cantidad_requisiciones,
                        "monto_total": round(total_requisiciones, 2),
                    },
                    "balance": {
                        "monto": round(balance, 2),
                        "tipo": "positivo" if balance >= 0 else "negativo",
                        "descripcion": (
                            "Entradas > Salidas"
                            if balance >= 0
                            else "Salidas > Entradas"
                        ),
                    },
                }
            ),
            200,
        )

    except Exception as e:
        import traceback

        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/requisiciones-desglosadas", methods=["GET"])
@jwt_required_flexible()
def get_requisiciones_desglosadas():
    """
    Reporte DESGLOSADO: Detalle de cada requisición entregada
    Como un ticket con el valor individual de cada requisición
    """
    try:
        from src.models.requisiciones import Requisicion, RequisicionDetalle
        from src.models.inventario import Producto
        from src.models.usuarios import Usuario

        # Filtros opcionales - convertir de string a datetime
        fecha_inicio_str = request.args.get("fecha_inicio")
        fecha_fin_str = request.args.get("fecha_fin")
        fecha_inicio = None
        fecha_fin = None

        # Convertir fechas de string (YYYY-MM-DD) a date
        if fecha_inicio_str:
            try:
                fecha_inicio = datetime.strptime(fecha_inicio_str, "%Y-%m-%d").date()
            except (ValueError, TypeError):
                pass

        if fecha_fin_str:
            try:
                fecha_fin = datetime.strptime(fecha_fin_str, "%Y-%m-%d").date()
            except (ValueError, TypeError):
                pass

        query = Requisicion.query.filter(
            Requisicion.estado.in_(
                [
                    "Entregada",
                    "entregada",
                    "Completada",
                    "completada",
                    "Recibida",
                    "recibida",
                ]
            )
        )

        if fecha_inicio:
            query = query.filter(func.date(Requisicion.fecha_entrega) >= fecha_inicio)
        if fecha_fin:
            query = query.filter(func.date(Requisicion.fecha_entrega) <= fecha_fin)

        requisiciones = query.order_by(
            Requisicion.fecha_entrega.desc(), Requisicion.numero.desc()
        ).all()

        tickets = []
        total_general = 0

        for req in requisiciones:
            # Calcular valor de esta requisición
            items = []
            subtotal_req = 0

            for detalle in req.detalles:
                producto = Producto.query.get(detalle.producto_id)
                if producto:
                    cantidad = float(
                        detalle.cantidad_entregada or detalle.cantidad_solicitada or 0
                    )
                    costo_unitario = float(
                        producto.costo_promedio or producto.costo_unitario or 0
                    )
                    importe = cantidad * costo_unitario
                    subtotal_req += importe

                    items.append(
                        {
                            "producto_id": producto.id,
                            "producto_nombre": producto.nombre,
                            "cantidad": cantidad,
                            "unidad": (
                                producto.unidad_medida.codigo
                                if producto.unidad_medida
                                else "Un"
                            ),
                            "costo_unitario": round(costo_unitario, 2),
                            "importe": round(importe, 2),
                        }
                    )

            # Aplicar IVA (16%) a requisiciones para mantener consistencia
            subtotal_req = subtotal_req * 1.16
            total_general += subtotal_req

            # Obtener nombre del solicitante
            solicitante = Usuario.query.get(req.solicitante_id)

            tickets.append(
                {
                    "id": req.id,
                    "numero": req.numero,
                    "fecha_solicitud": (
                        req.fecha_solicitud.strftime("%d/%m/%Y %H:%M")
                        if req.fecha_solicitud
                        else None
                    ),
                    "fecha_entrega": (
                        req.fecha_entrega.strftime("%d/%m/%Y %H:%M")
                        if req.fecha_entrega
                        else None
                    ),
                    "solicitante": solicitante.nombre if solicitante else "N/A",
                    "destino": req.destino or req.ubicacion_destino or "N/A",
                    "estado": req.estado,
                    "items": items,
                    "cantidad_items": len(items),
                    "subtotal": round(subtotal_req, 2),
                }
            )

        return (
            jsonify(
                {
                    "success": True,
                    "reporte": "desglosado",
                    "periodo": {
                        "fecha_inicio": fecha_inicio or "Todo",
                        "fecha_fin": fecha_fin or "Todo",
                    },
                    "total_requisiciones": len(tickets),
                    "total_general": round(total_general, 2),
                    "tickets": tickets,
                }
            ),
            200,
        )

    except Exception as e:
        import traceback

        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/ticket-requisicion/<int:requisicion_id>", methods=["GET"])
@jwt_required_flexible()
def get_ticket_requisicion(requisicion_id):
    """
    Obtener ticket individual de una requisición específica
    """
    try:
        from src.models.requisiciones import Requisicion
        from src.models.inventario import Producto
        from src.models.usuarios import Usuario

        req = Requisicion.query.get(requisicion_id)
        if not req:
            return jsonify({"error": "Requisición no encontrada"}), 404

        items = []
        subtotal = 0

        for detalle in req.detalles:
            producto = Producto.query.get(detalle.producto_id)
            if producto:
                cantidad = float(
                    detalle.cantidad_entregada or detalle.cantidad_solicitada or 0
                )
                costo_unitario = float(producto.costo_unitario or 0)
                importe = cantidad * costo_unitario
                subtotal += importe

                items.append(
                    {
                        "producto_id": producto.id,
                        "sku": producto.sku,
                        "producto_nombre": producto.nombre,
                        "cantidad": cantidad,
                        "unidad": (
                            producto.unidad_medida.codigo
                            if producto.unidad_medida
                            else "Un"
                        ),
                        "costo_unitario": round(costo_unitario, 2),
                        "importe": round(importe, 2),
                    }
                )

        solicitante = Usuario.query.get(req.solicitante_id)

        return (
            jsonify(
                {
                    "success": True,
                    "ticket": {
                        "id": req.id,
                        "numero": req.numero,
                        "fecha_solicitud": (
                            req.fecha_solicitud.strftime("%d/%m/%Y %H:%M")
                            if req.fecha_solicitud
                            else None
                        ),
                        "fecha_entrega": (
                            req.fecha_entrega.strftime("%d/%m/%Y %H:%M")
                            if req.fecha_entrega
                            else None
                        ),
                        "solicitante": solicitante.nombre if solicitante else "N/A",
                        "destino": req.destino or req.ubicacion_destino or "N/A",
                        "estado": req.estado,
                        "observaciones": req.observaciones,
                        "items": items,
                        "cantidad_items": len(items),
                        "subtotal": round(subtotal, 2),
                    },
                }
            ),
            200,
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/exportar-balance-excel", methods=["GET"])
@jwt_required_flexible()
def exportar_balance_excel():
    """Exportar reporte de balance financiero a Excel"""
    try:
        from src.models.compras import Factura
        from src.models.requisiciones import Requisicion
        from src.models.inventario import Producto
        from src.models.usuarios import Usuario

        fecha_inicio = request.args.get("fecha_inicio")
        fecha_fin = request.args.get("fecha_fin")

        wb = Workbook()

        # === HOJA 1: Resumen Concentrado ===
        ws1 = wb.active
        ws1.title = "Balance Concentrado"

        # Estilos
        header_fill = PatternFill(
            start_color="1E3A5F", end_color="1E3A5F", fill_type="solid"
        )
        header_font = Font(color="FFFFFF", bold=True, size=12)
        money_font = Font(bold=True, size=14)

        # Título
        ws1.merge_cells("A1:D1")
        ws1["A1"] = "REPORTE DE BALANCE FINANCIERO - ALMACí‰N PINFRA"
        ws1["A1"].font = Font(bold=True, size=16)
        ws1["A1"].alignment = Alignment(horizontal="center")

        ws1["A2"] = f'Generado: {datetime.now().strftime("%d/%m/%Y %H:%M")}'
        ws1["A3"] = f'Período: {fecha_inicio or "Todo"} a {fecha_fin or "Todo"}'

        # Calcular totales
        query_facturas = Factura.query.filter(Factura.estado == "Completada")
        if fecha_inicio:
            query_facturas = query_facturas.filter(
                Factura.fecha_factura >= fecha_inicio
            )
        if fecha_fin:
            query_facturas = query_facturas.filter(Factura.fecha_factura <= fecha_fin)
        facturas = query_facturas.all()
        # Aplicar IVA (16%) a las facturas
        total_facturas = sum(float(f.total or 0) for f in facturas) * 1.16

        query_req = Requisicion.query.filter(
            Requisicion.estado.in_(
                [
                    "Entregada",
                    "entregada",
                    "Completada",
                    "completada",
                    "Recibida",
                    "recibida",
                ]
            )
        )
        if fecha_inicio:
            query_req = query_req.filter(Requisicion.fecha_entrega >= fecha_inicio)
        if fecha_fin:
            query_req = query_req.filter(Requisicion.fecha_entrega <= fecha_fin)
        requisiciones = query_req.all()

        total_requisiciones = 0
        for req in requisiciones:
            for det in req.detalles:
                prod = Producto.query.get(det.producto_id)
                if prod:
                    cant = float(det.cantidad_entregada or det.cantidad_solicitada or 0)
                    total_requisiciones += cant * float(prod.costo_unitario or 0)
        # Aplicar IVA (16%) a requisiciones
        total_requisiciones = total_requisiciones * 1.16

        balance = total_facturas - total_requisiciones

        # Tabla resumen
        ws1["A5"] = "CONCEPTO"
        ws1["B5"] = "CANTIDAD"
        ws1["C5"] = "MONTO TOTAL"
        for cell in ["A5", "B5", "C5"]:
            ws1[cell].fill = header_fill
            ws1[cell].font = header_font

        ws1["A6"] = "Facturas (Entradas)"
        ws1["B6"] = len(facturas)
        ws1["C6"] = f"${total_facturas:,.2f}"

        ws1["A7"] = "Requisiciones Entregadas (Salidas)"
        ws1["B7"] = len(requisiciones)
        ws1["C7"] = f"${total_requisiciones:,.2f}"

        ws1["A9"] = "BALANCE"
        ws1["B9"] = "Entradas - Salidas"
        ws1["C9"] = f"${balance:,.2f}"
        ws1["C9"].font = Font(
            bold=True, size=14, color="00AA00" if balance >= 0 else "FF0000"
        )

        # Ajustar anchos
        ws1.column_dimensions["A"].width = 35
        ws1.column_dimensions["B"].width = 15
        ws1.column_dimensions["C"].width = 20

        # === HOJA 2: Detalle Requisiciones ===
        ws2 = wb.create_sheet("Requisiciones Desglosadas")

        headers = [
            "No. Requisición",
            "Fecha Entrega",
            "Solicitante",
            "Destino",
            "Items",
            "Valor Total",
        ]
        for col, header in enumerate(headers, 1):
            cell = ws2.cell(row=1, column=col)
            cell.value = header
            cell.fill = header_fill
            cell.font = header_font

        row = 2
        for req in requisiciones:
            subtotal = 0
            items_count = 0
            for det in req.detalles:
                prod = Producto.query.get(det.producto_id)
                if prod:
                    cant = float(det.cantidad_entregada or det.cantidad_solicitada or 0)
                    subtotal += cant * float(prod.costo_unitario or 0)
                    items_count += 1

            solicitante = Usuario.query.get(req.solicitante_id)

            ws2.cell(row=row, column=1).value = req.numero
            ws2.cell(row=row, column=2).value = (
                req.fecha_entrega.strftime("%d/%m/%Y") if req.fecha_entrega else "-"
            )
            ws2.cell(row=row, column=3).value = (
                solicitante.nombre if solicitante else "N/A"
            )
            ws2.cell(row=row, column=4).value = (
                req.destino or req.ubicacion_destino or "-"
            )
            ws2.cell(row=row, column=5).value = items_count
            ws2.cell(row=row, column=6).value = f"${subtotal:,.2f}"
            row += 1

        # Total
        ws2.cell(row=row + 1, column=5).value = "TOTAL:"
        ws2.cell(row=row + 1, column=5).font = Font(bold=True)
        ws2.cell(row=row + 1, column=6).value = f"${total_requisiciones:,.2f}"
        ws2.cell(row=row + 1, column=6).font = Font(bold=True)

        # Ajustar anchos
        ws2.column_dimensions["A"].width = 20
        ws2.column_dimensions["B"].width = 15
        ws2.column_dimensions["C"].width = 25
        ws2.column_dimensions["D"].width = 25
        ws2.column_dimensions["E"].width = 10
        ws2.column_dimensions["F"].width = 15

        # Guardar
        excel_buffer = BytesIO()
        wb.save(excel_buffer)
        excel_buffer.seek(0)

        return send_file(
            excel_buffer,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            as_attachment=True,
            download_name=f'Balance_Financiero_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx',
        )

    except Exception as e:
        import traceback

        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/exportar-balance-pdf", methods=["GET"])
@jwt_required_flexible()
def exportar_balance_pdf():
    """
    Exportar Balance Financiero a PDF con diseño corporativo
    """
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen.canvas import Canvas
        from reportlab.lib.units import inch
        from reportlab.lib import colors
        from reportlab.lib.utils import ImageReader
        from src.models.compras import Factura
        from src.models.requisiciones import Requisicion
        from src.models.inventario import Producto
        from src.models.usuarios import Usuario
        import os

        fecha_inicio = request.args.get("fecha_inicio")
        fecha_fin = request.args.get("fecha_fin")

        # Colores corporativos
        DARK_BLUE = colors.HexColor("#1a3a52")
        ACCENT_BLUE = colors.HexColor("#2980b9")
        LIGHT_BLUE = colors.HexColor("#ecf0f1")
        GOLD = colors.HexColor("#d4a574")
        TEXT_DARK = colors.HexColor("#2c3e50")
        WHITE = colors.white
        SUCCESS = colors.HexColor("#27ae60")
        DANGER = colors.HexColor("#e74c3c")

        # Calcular datos
        query_facturas = Factura.query.filter(Factura.estado == "Completada")
        if fecha_inicio:
            query_facturas = query_facturas.filter(
                Factura.fecha_factura >= fecha_inicio
            )
        if fecha_fin:
            query_facturas = query_facturas.filter(Factura.fecha_factura <= fecha_fin)
        facturas = query_facturas.all()
        # Aplicar IVA (16%) a las facturas
        total_facturas = sum(float(f.total or 0) for f in facturas) * 1.16

        query_req = Requisicion.query.filter(
            Requisicion.estado.in_(
                [
                    "Entregada",
                    "entregada",
                    "Completada",
                    "completada",
                    "Recibida",
                    "recibida",
                ]
            )
        )
        if fecha_inicio:
            query_req = query_req.filter(Requisicion.fecha_entrega >= fecha_inicio)
        if fecha_fin:
            query_req = query_req.filter(Requisicion.fecha_entrega <= fecha_fin)
        requisiciones = query_req.all()

        total_requisiciones = 0
        requisiciones_data = []
        for req in requisiciones:
            subtotal_req = 0
            items_count = 0
            for det in req.detalles:
                prod = Producto.query.get(det.producto_id)
                if prod:
                    cant = float(det.cantidad_entregada or det.cantidad_solicitada or 0)
                    costo = float(prod.costo_promedio or prod.costo_unitario or 0)
                    subtotal_req += cant * costo
                    items_count += 1
            # Aplicar IVA (16%) a cada requisición
            subtotal_req = subtotal_req * 1.16
            total_requisiciones += subtotal_req
            solicitante = Usuario.query.get(req.solicitante_id)
            requisiciones_data.append(
                {
                    "numero": req.numero,
                    "fecha": (
                        req.fecha_entrega.strftime("%d/%m/%Y")
                        if req.fecha_entrega
                        else "-"
                    ),
                    "solicitante": solicitante.nombre if solicitante else "N/A",
                    "destino": req.destino or req.ubicacion_destino or "-",
                    "items": items_count,
                    "subtotal": subtotal_req,
                }
            )

        balance = total_facturas - total_requisiciones

        # Crear PDF
        pdf_buffer = BytesIO()
        pagesize = letter
        width, height = pagesize
        margin = 0.5 * inch

        c = Canvas(pdf_buffer, pagesize=pagesize)

        # === ENCABEZADO ===
        c.setFillColor(DARK_BLUE)
        c.rect(0, height - 1.2 * inch, width, 1.2 * inch, fill=1, stroke=0)

        # Línea dorada decorativa
        c.setStrokeColor(GOLD)
        c.setLineWidth(3)
        c.line(margin, height - 1.25 * inch, width - margin, height - 1.25 * inch)

        # Logo
        logo_path = "static/images/logo.png"
        try:
            if os.path.exists(logo_path):
                img = ImageReader(logo_path)
                c.drawImage(
                    img,
                    margin + 0.2 * inch,
                    height - 1.05 * inch,
                    width=0.7 * inch,
                    height=0.7 * inch,
                )
        except:
            pass

        # Título
        c.setFont("Helvetica-Bold", 20)
        c.setFillColor(WHITE)
        c.drawString(margin + 1.1 * inch, height - 0.65 * inch, "BALANCE FINANCIERO")

        # Fecha
        c.setFont("Helvetica", 9)
        c.setFillColor(LIGHT_BLUE)
        fecha_reporte = datetime.now().strftime("%d/%m/%Y %H:%M")
        c.drawRightString(
            width - margin, height - 0.5 * inch, f"Generado: {fecha_reporte}"
        )

        periodo_text = f"Período: {fecha_inicio or 'Todo'} a {fecha_fin or 'Todo'}"
        c.drawRightString(width - margin, height - 0.7 * inch, periodo_text)

        # === SECCIí“N RESUMEN ===
        y_pos = height - 1.6 * inch

        # Título de sección
        c.setFillColor(ACCENT_BLUE)
        c.rect(
            margin,
            y_pos - 0.25 * inch,
            width - 2 * margin,
            0.3 * inch,
            fill=1,
            stroke=0,
        )
        c.setFont("Helvetica-Bold", 11)
        c.setFillColor(WHITE)
        c.drawCentredString(width / 2, y_pos - 0.18 * inch, "RESUMEN CONCENTRADO")

        # Línea dorada
        c.setStrokeColor(GOLD)
        c.setLineWidth(1.5)
        c.line(margin, y_pos - 0.3 * inch, width - margin, y_pos - 0.3 * inch)

        y_pos -= 0.7 * inch

        # Tarjetas de resumen
        card_width = (width - 2 * margin - 0.4 * inch) / 3
        card_height = 1.0 * inch

        # Tarjeta ENTRADAS (verde)
        x_card = margin
        c.setFillColor(colors.HexColor("#e8f5e9"))
        c.roundRect(
            x_card, y_pos - card_height, card_width, card_height, 5, fill=1, stroke=0
        )
        c.setFillColor(SUCCESS)
        c.setFont("Helvetica-Bold", 10)
        c.drawCentredString(
            x_card + card_width / 2, y_pos - 0.3 * inch, "ENTRADAS (Facturas)"
        )
        c.setFont("Helvetica-Bold", 16)
        c.drawCentredString(
            x_card + card_width / 2, y_pos - 0.6 * inch, f"${total_facturas:,.2f}"
        )
        c.setFont("Helvetica", 8)
        c.setFillColor(TEXT_DARK)
        c.drawCentredString(
            x_card + card_width / 2, y_pos - 0.85 * inch, f"{len(facturas)} facturas"
        )

        # Tarjeta SALIDAS (roja)
        x_card = margin + card_width + 0.2 * inch
        c.setFillColor(colors.HexColor("#ffebee"))
        c.roundRect(
            x_card, y_pos - card_height, card_width, card_height, 5, fill=1, stroke=0
        )
        c.setFillColor(DANGER)
        c.setFont("Helvetica-Bold", 10)
        c.drawCentredString(
            x_card + card_width / 2, y_pos - 0.3 * inch, "SALIDAS (Requisiciones)"
        )
        c.setFont("Helvetica-Bold", 16)
        c.drawCentredString(
            x_card + card_width / 2, y_pos - 0.6 * inch, f"${total_requisiciones:,.2f}"
        )
        c.setFont("Helvetica", 8)
        c.setFillColor(TEXT_DARK)
        c.drawCentredString(
            x_card + card_width / 2,
            y_pos - 0.85 * inch,
            f"{len(requisiciones)} requisiciones",
        )

        # Tarjeta BALANCE (azul)
        x_card = margin + 2 * card_width + 0.4 * inch
        c.setFillColor(colors.HexColor("#e3f2fd"))
        c.roundRect(
            x_card, y_pos - card_height, card_width, card_height, 5, fill=1, stroke=0
        )
        c.setFillColor(ACCENT_BLUE)
        c.setFont("Helvetica-Bold", 10)
        c.drawCentredString(x_card + card_width / 2, y_pos - 0.3 * inch, "BALANCE")
        c.setFont("Helvetica-Bold", 16)
        balance_color = SUCCESS if balance >= 0 else DANGER
        c.setFillColor(balance_color)
        c.drawCentredString(
            x_card + card_width / 2, y_pos - 0.6 * inch, f"${balance:,.2f}"
        )
        c.setFont("Helvetica", 8)
        c.setFillColor(TEXT_DARK)
        desc = "Entradas > Salidas" if balance >= 0 else "Salidas > Entradas"
        c.drawCentredString(x_card + card_width / 2, y_pos - 0.85 * inch, desc)

        # === SECCIí“N DESGLOSE ===
        y_pos -= 1.4 * inch

        c.setFillColor(ACCENT_BLUE)
        c.rect(
            margin,
            y_pos - 0.25 * inch,
            width - 2 * margin,
            0.3 * inch,
            fill=1,
            stroke=0,
        )
        c.setFont("Helvetica-Bold", 11)
        c.setFillColor(WHITE)
        c.drawCentredString(
            width / 2, y_pos - 0.18 * inch, "DESGLOSE DE REQUISICIONES ENTREGADAS"
        )

        c.setStrokeColor(GOLD)
        c.setLineWidth(1.5)
        c.line(margin, y_pos - 0.3 * inch, width - margin, y_pos - 0.3 * inch)

        y_pos -= 0.55 * inch

        # Encabezados de tabla
        col_widths = [
            1.3 * inch,
            0.9 * inch,
            1.8 * inch,
            1.5 * inch,
            0.6 * inch,
            1.0 * inch,
        ]
        headers = [
            "No. Requisición",
            "Fecha",
            "Solicitante",
            "Destino",
            "Items",
            "Valor",
        ]

        c.setFillColor(DARK_BLUE)
        c.rect(
            margin,
            y_pos - 0.2 * inch,
            width - 2 * margin,
            0.25 * inch,
            fill=1,
            stroke=0,
        )

        c.setFont("Helvetica-Bold", 8)
        c.setFillColor(WHITE)
        x_pos = margin + 0.05 * inch
        for i, header in enumerate(headers):
            c.drawString(x_pos, y_pos - 0.15 * inch, header)
            x_pos += col_widths[i]

        y_pos -= 0.35 * inch

        # Datos de requisiciones
        c.setFont("Helvetica", 7.5)
        row_count = 0
        max_rows = 18  # Máximo de filas en primera página

        for req in requisiciones_data:
            if row_count >= max_rows:
                # Nueva página
                c.showPage()
                y_pos = height - margin

                # Encabezado en nueva página
                c.setFillColor(DARK_BLUE)
                c.rect(
                    margin,
                    y_pos - 0.2 * inch,
                    width - 2 * margin,
                    0.25 * inch,
                    fill=1,
                    stroke=0,
                )
                c.setFont("Helvetica-Bold", 8)
                c.setFillColor(WHITE)
                x_pos = margin + 0.05 * inch
                for i, header in enumerate(headers):
                    c.drawString(x_pos, y_pos - 0.15 * inch, header)
                    x_pos += col_widths[i]
                y_pos -= 0.35 * inch
                c.setFont("Helvetica", 7.5)
                row_count = 0

            # Alternar color de fondo
            if row_count % 2 == 0:
                c.setFillColor(colors.HexColor("#f8f9fa"))
                c.rect(
                    margin,
                    y_pos - 0.15 * inch,
                    width - 2 * margin,
                    0.2 * inch,
                    fill=1,
                    stroke=0,
                )

            c.setFillColor(TEXT_DARK)
            x_pos = margin + 0.05 * inch

            # Datos
            c.drawString(x_pos, y_pos - 0.1 * inch, str(req["numero"])[:15])
            x_pos += col_widths[0]

            c.drawString(x_pos, y_pos - 0.1 * inch, req["fecha"])
            x_pos += col_widths[1]

            c.drawString(x_pos, y_pos - 0.1 * inch, str(req["solicitante"])[:25])
            x_pos += col_widths[2]

            c.drawString(x_pos, y_pos - 0.1 * inch, str(req["destino"])[:20])
            x_pos += col_widths[3]

            c.drawString(x_pos, y_pos - 0.1 * inch, str(req["items"]))
            x_pos += col_widths[4]

            c.setFillColor(ACCENT_BLUE)
            c.drawString(x_pos, y_pos - 0.1 * inch, f"${req['subtotal']:,.2f}")

            y_pos -= 0.22 * inch
            row_count += 1

        # Total final
        c.setStrokeColor(GOLD)
        c.setLineWidth(2)
        c.line(margin, y_pos - 0.05 * inch, width - margin, y_pos - 0.05 * inch)

        c.setFont("Helvetica-Bold", 10)
        c.setFillColor(DARK_BLUE)
        c.drawString(margin + 5 * inch, y_pos - 0.3 * inch, "TOTAL:")
        c.setFillColor(ACCENT_BLUE)
        c.drawString(
            margin + 5.8 * inch, y_pos - 0.3 * inch, f"${total_requisiciones:,.2f}"
        )

        # Pie de página
        c.setFont("Helvetica", 7)
        c.setFillColor(colors.gray)
        c.drawCentredString(
            width / 2,
            0.4 * inch,
            f"Almacén PINFRA - Reporte de Balance Financiero - {fecha_reporte}",
        )

        # Finalizar
        c.save()
        pdf_buffer.seek(0)

        return send_file(
            pdf_buffer,
            mimetype="application/pdf",
            as_attachment=True,
            download_name=f'Balance_Financiero_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf',
        )

    except Exception as e:
        import traceback

        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


# ============================================================================
# ENDPOINTS - TRAZABILIDAD DE INVENTARIO
# ============================================================================


@reportes_bp.route("/trazabilidad-inventario/<int:producto_id>", methods=["GET"])
@jwt_required_flexible()
def get_trazabilidad_inventario(producto_id):
    """
    Obtiene la trazabilidad completa del inventario de un producto:
    - Inventario Inicial
    - Órdenes de Compra (entradas)
    - Requisiciones Entregadas (salidas)
    - Stock calculado según fórmula
    - Validación de sincronización
    """
    try:
        from src.services.trazabilidad_inventario_service import (
            TrazabilidadInventarioService,
        )

        producto = Producto.query.get(producto_id)
        if not producto:
            return jsonify({"error": "Producto no encontrado"}), 404

        # Calcular inventario según fórmula
        calculo = TrazabilidadInventarioService.calcular_inventario(producto_id)

        return jsonify({"status": "ok", "trazabilidad": calculo}), 200

    except Exception as e:
        logger.error(f"Error en trazabilidad-inventario: {e}")
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/verificar-inventario-todos", methods=["GET"])
@jwt_required_flexible()
def verificar_inventario_todos():
    """
    Verifica la sincronización de TODOS los productos.
    Reporta cuáles tienen inconsistencias y diferencias.

    Query params:
    - orden: 'diferencia' | 'producto' (default: diferencia)
    """
    try:
        from src.services.trazabilidad_inventario_service import (
            TrazabilidadInventarioService,
        )

        resultados = TrazabilidadInventarioService.verificar_todos_productos()

        return jsonify({"status": "ok", "verificacion": resultados}), 200

    except Exception as e:
        logger.error(f"Error en verificar-inventario-todos: {e}")
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/sincronizar-inventario", methods=["POST"])
@jwt_required_flexible()
def sincronizar_inventario():
    """
    Recalcula y sincroniza el stock de productos.

    Body JSON:
    - producto_id: (opcional) ID específico, si no se envía sincroniza todos

    Returns:
    - Resultado de sincronización con diferencias corregidas
    """
    try:
        from src.services.trazabilidad_inventario_service import (
            TrazabilidadInventarioService,
        )

        data = request.get_json() or {}
        producto_id = data.get("producto_id")

        if producto_id:
            # Sincronizar un solo producto
            resultado = TrazabilidadInventarioService.sincronizar_stock(producto_id)
            return jsonify({"status": "ok", "resultado": resultado}), 200
        else:
            # Sincronizar todos los productos
            productos = Producto.query.filter_by(activo=True).all()
            resultados = {
                "total": len(productos),
                "sincronizados": 0,
                "ya_sincronizados": 0,
                "detalles": [],
            }

            for producto in productos:
                sync = TrazabilidadInventarioService.sincronizar_stock(producto.id)

                if sync["status"] == "sincronizado":
                    resultados["sincronizados"] += 1
                    resultados["detalles"].append(
                        {
                            "producto": sync["producto"],
                            "diferencia_corregida": sync["diferencia_corregida"],
                        }
                    )
                elif sync["status"] == "ya_sincronizado":
                    resultados["ya_sincronizados"] += 1

            return jsonify({"status": "ok", "resultado": resultados}), 200

    except Exception as e:
        logger.error(f"Error en sincronizar-inventario: {e}")
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/trazabilidad-producto/<int:producto_id>", methods=["GET"])
@jwt_required_flexible()
def get_trazabilidad_producto(producto_id):
    """
    Reporte detallado de trazabilidad del producto.
    Muestra historial completo de movimientos con stock acumulado.
    """
    try:
        from src.services.trazabilidad_inventario_service import (
            TrazabilidadInventarioService,
        )

        reporte = TrazabilidadInventarioService.reportar_trazabilidad(producto_id)

        if "error" in reporte:
            return jsonify(reporte), 404

        return jsonify({"status": "ok", "reporte": reporte}), 200

    except Exception as e:
        logger.error(f"Error en trazabilidad-producto: {e}")
        return jsonify({"error": str(e)}), 500


@reportes_bp.route("/trazabilidad/lote/<int:lote_id>", methods=["GET"])
@rate_limit_strict
def trazabilidad_lote(lote_id):
    """
    Obtiene la trazabilidad completa de un lote específico.
    Muestra: entrada → almacenamiento → salida → entrega

    Retorna información de PEPS incluyendo:
    - Datos de entrada (fecha_entrada, origen, factura/OC)
    - Ubicación en almacén
    - Datos de salida (fecha_salida, ubicación_salida)
    - Requisición que consumió el lote
    - Timestamps de asignación y entrega
    """
    try:
        from src.models.inventario import Lote
        from src.models.requisiciones import RequisicionDetalle
        import json

        lote = Lote.query.get(lote_id)
        if not lote:
            return jsonify({"error": "Lote no encontrado"}), 404

        # Datos de entrada
        entrada_info = {
            "codigo_lote": lote.codigo_lote,
            "fecha_entrada": str(lote.fecha_entrada),
            "cantidad_inicial": float(lote.cantidad_inicial),
            "costo_unitario": float(lote.costo_unitario),
            "origen": lote.origen,
            "referencia_id": lote.referencia_id,
        }

        # Información de vencimiento
        vencimiento_info = {
            "fecha_vencimiento": (
                str(lote.fecha_vencimiento) if lote.fecha_vencimiento else None
            ),
            "stock_restante": float(lote.cantidad_disponible),
        }

        # Ubicación actual en almacén
        ubicacion_info = {
            "ubicacion_id": lote.ubicacion_id,
            "ubicacion_nombre": (
                lote.ubicacion.nombre if lote.ubicacion else "Sin ubicación"
            ),
        }

        # Datos de salida
        salida_info = {
            "fecha_salida": str(lote.fecha_salida) if lote.fecha_salida else None,
            "ubicacion_salida": lote.ubicacion_salida,
        }

        # Buscar requisiciones que usaron este lote
        requisiciones_consumo = []
        detalles = RequisicionDetalle.query.filter(
            RequisicionDetalle.lotes_utilizados.ilike(f'%"lote_id": {lote_id}%')
        ).all()

        for detalle in detalles:
            try:
                lotes_data = json.loads(detalle.lotes_utilizados)
                for lote_info in lotes_data:
                    if lote_info.get("lote_id") == lote_id:
                        requisicion_info = {
                            "requisicion_id": detalle.requisicion_id,
                            "requisicion_numero": (
                                detalle.requisicion.numero
                                if detalle.requisicion
                                else "N/A"
                            ),
                            "cantidad_entregada": float(lote_info.get("cantidad", 0)),
                            "costo_unitario_utilizado": float(
                                lote_info.get("costo_unitario", 0)
                            ),
                            "asignado_en": lote_info.get("asignado_en"),
                            "entregado_en": lote_info.get("entregado_en"),
                            "fecha_entrega_requisicion": (
                                str(detalle.requisicion.fecha_entrega)
                                if detalle.requisicion
                                and detalle.requisicion.fecha_entrega
                                else None
                            ),
                            "estado_requisicion": (
                                detalle.requisicion.estado
                                if detalle.requisicion
                                else "N/A"
                            ),
                        }
                        requisiciones_consumo.append(requisicion_info)
            except json.JSONDecodeError:
                continue

        # Buscar movimientos del Kardex para este lote
        movimientos = (
            MovimientoInventario.query.filter_by(lote_id=lote_id)
            .order_by(MovimientoInventario.fecha_creacion.asc())
            .all()
        )

        movimientos_info = []
        for mov in movimientos:
            movimiento_dict = {
                "tipo": mov.tipo,
                "fecha": str(mov.fecha_creacion),
                "cantidad": float(mov.cantidad),
                "referencia_tipo": mov.referencia_tipo,
                "referencia_id": mov.referencia_id,
                "usuario": mov.usuario.nombre if mov.usuario else "Sistema",
                "observaciones": mov.observaciones,
            }
            movimientos_info.append(movimiento_dict)

        # Información de auditoría
        auditoria_info = {
            "creado_por": lote.creado_por.nombre if lote.creado_por else "Sistema",
            "fecha_creacion": str(lote.fecha_creacion),
        }

        # Resumen PEPS
        resumen_peps = {
            "estado": (
                "Completamente consumido"
                if lote.cantidad_disponible <= 0
                else "Parcialmente disponible"
            ),
            "cantidad_consumida": float(
                lote.cantidad_inicial - lote.cantidad_disponible
            ),
            "cantidad_restante": float(lote.cantidad_disponible),
            "porcentaje_consumo": round(
                (
                    (
                        (lote.cantidad_inicial - lote.cantidad_disponible)
                        / lote.cantidad_inicial
                        * 100
                    )
                    if lote.cantidad_inicial > 0
                    else 0
                ),
                2,
            ),
            "numero_requisiciones": len(requisiciones_consumo),
        }

        trazabilidad_completa = {
            "entrada": entrada_info,
            "vencimiento": vencimiento_info,
            "almacenamiento": ubicacion_info,
            "salida": salida_info,
            "requisiciones_consumo": requisiciones_consumo,
            "movimientos_kardex": movimientos_info,
            "auditoria": auditoria_info,
            "resumen_peps": resumen_peps,
        }

        return (
            jsonify(
                {
                    "status": "ok",
                    "lote_id": lote_id,
                    "trazabilidad": trazabilidad_completa,
                }
            ),
            200,
        )

    except Exception as e:
        logger.error(f"Error en trazabilidad-lote {lote_id}: {e}")
        return jsonify({"error": str(e)}), 500


# ========== RESPALDO ULTRA COMPLETO DEL SISTEMA ==========


@reportes_bp.route("/descargar-excel/respaldo-completo", methods=["GET"])
@jwt_required_flexible()
def descargar_respaldo_completo():
    """
    Genera un respaldo ultra completo del sistema en Excel.
    Incluye: requisiciones con flujo completo, detalles, entregas,
    resúmenes por semana/destino/solicitante/producto, catálogos y estadísticas.
    """
    try:
        import pandas as pd
        from io import BytesIO

        # Obtener conexión a la base de datos
        from sqlalchemy import text

        logger.info("Iniciando generación de respaldo ultra completo")

        # ============================================================
        # 1. REQUISICIONES CON FLUJO COMPLETO
        # ============================================================
        query_requisiciones_flujo = text(
            """
        SELECT 
            r.id as Requisicion_ID,
            r.numero as Numero_Requisicion,
            r.estado as Estado,
            r.fecha_solicitud as Fecha_Solicitud,
            r.fecha_aprobacion as Fecha_Aprobacion,
            r.fecha_entrega as Fecha_Entrega,
            r.semana as Semana,
            r.destino as Destino,
            r.solicitante_id as Solicitante_ID,
            us.nombre as Solicitante_Nombre,
            r.supervisor_id as Supervisor_ID,
            usup.nombre as Supervisor_Nombre,
            r.coordinador_id as Coordinador_ID,
            ucor.nombre as Coordinador_Nombre,
            r.almacen_id as Almacen_ID,
            ualm.nombre as Almacen_Nombre,
            r.turno_id as Turno_ID,
            t.nombre as Turno_Nombre,
            r.area_id as Area_ID,
            a.nombre as Area_Nombre,
            r.tipo_entrega as Tipo_Entrega,
            COUNT(rd.id) as Total_Productos,
            SUM(rd.cantidad_solicitada) as Total_Cantidad_Solicitada,
            SUM(rd.cantidad_entregada) as Total_Cantidad_Entregada,
            ROUND(SUM(rd.cantidad_solicitada * COALESCE(p.costo_promedio, p.costo_unitario, 0)), 2) as Valor_Solicitado,
            ROUND(SUM(rd.cantidad_entregada * COALESCE(p.costo_promedio, p.costo_unitario, 0)), 2) as Valor_Entregado,
            r.observaciones as Observaciones,
            r.creado_en as Creado_En,
            r.actualizado_en as Actualizado_En
        FROM requisiciones r
        LEFT JOIN usuarios us ON r.solicitante_id = us.id
        LEFT JOIN usuarios usup ON r.supervisor_id = usup.id
        LEFT JOIN usuarios ucor ON r.coordinador_id = ucor.id
        LEFT JOIN usuarios ualm ON r.almacen_id = ualm.id
        LEFT JOIN turnos t ON r.turno_id = t.id
        LEFT JOIN areas a ON r.area_id = a.id
        LEFT JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
        LEFT JOIN productos p ON rd.producto_id = p.id
        GROUP BY r.id
        ORDER BY r.id
        """
        )
        df_req_flujo = pd.read_sql_query(query_requisiciones_flujo, db.engine)

        # ============================================================
        # 2. REQUISICIONES DETALLE COMPLETO
        # ============================================================
        query_detalles = text(
            """
        SELECT 
            rd.id as Detalle_ID,
            rd.requisicion_id as Requisicion_ID,
            r.numero as Numero_Requisicion,
            r.estado as Estado_Requisicion,
            r.fecha_solicitud as Fecha_Solicitud,
            r.fecha_entrega as Fecha_Entrega,
            r.semana as Semana,
            r.destino as Destino,
            rd.producto_id as Producto_ID,
            p.sku as Producto_SKU,
            p.nombre as Producto_Nombre,
            rd.cantidad_solicitada as Cantidad_Solicitada,
            rd.cantidad_entregada as Cantidad_Entregada,
            COALESCE(p.costo_promedio, p.costo_unitario, 0) as Costo_Unitario,
            ROUND(rd.cantidad_solicitada * COALESCE(p.costo_promedio, p.costo_unitario, 0), 2) as Valor_Solicitado,
            ROUND(rd.cantidad_entregada * COALESCE(p.costo_promedio, p.costo_unitario, 0), 2) as Valor_Entregado,
            p.stock_actual as Stock_Actual,
            p.stock_minimo as Stock_Minimo,
            p.stock_maximo as Stock_Maximo,
            rd.lotes_utilizados as Lotes_Utilizados,
            rd.observaciones as Observaciones_Detalle,
            rd.creado_en as Creado_En,
            rd.actualizado_en as Actualizado_En
        FROM requisiciones_detalle rd
        JOIN requisiciones r ON rd.requisicion_id = r.id
        JOIN productos p ON rd.producto_id = p.id
        ORDER BY rd.id
        """
        )
        df_detalles = pd.read_sql_query(query_detalles, db.engine)

        # ============================================================
        # 3. ENTREGAS COMPLETAS
        # ============================================================
        query_entregas = text(
            """
        SELECT 
            e.id as Entrega_ID,
            e.requisicion_id as Requisicion_ID,
            r.numero as Numero_Requisicion,
            r.semana as Semana,
            r.destino as Destino,
            e.fecha_entrega as Fecha_Entrega,
            e.entregado_por_id as Entregado_Por_ID,
            ue.nombre as Entregado_Por_Nombre,
            e.recibido_por_id as Recibido_Por_ID,
            ur.nombre as Recibido_Por_Nombre,
            e.tipo_entrega as Tipo_Entrega,
            e.observaciones as Observaciones,
            e.creado_en as Creado_En
        FROM entregas e
        JOIN requisiciones r ON e.requisicion_id = r.id
        LEFT JOIN usuarios ue ON e.entregado_por_id = ue.id
        LEFT JOIN usuarios ur ON e.recibido_por_id = ur.id
        ORDER BY e.id
        """
        )
        df_entregas = pd.read_sql_query(query_entregas, db.engine)

        # ============================================================
        # 4. RESUMEN POR SEMANA
        # ============================================================
        query_resumen_semana = text(
            """
        SELECT 
            r.semana as Semana,
            COUNT(DISTINCT r.id) as Num_Requisiciones,
            COUNT(rd.id) as Total_Lineas,
            COUNT(DISTINCT rd.producto_id) as Productos_Unicos,
            SUM(rd.cantidad_solicitada) as Total_Solicitado,
            SUM(rd.cantidad_entregada) as Total_Entregado,
            ROUND(SUM(rd.cantidad_solicitada * COALESCE(p.costo_promedio, p.costo_unitario, 0)), 2) as Valor_Solicitado,
            ROUND(SUM(rd.cantidad_entregada * COALESCE(p.costo_promedio, p.costo_unitario, 0)), 2) as Valor_Entregado,
            GROUP_CONCAT(DISTINCT r.destino) as Destinos,
            MIN(r.fecha_solicitud) as Primera_Fecha,
            MAX(r.fecha_solicitud) as Ultima_Fecha
        FROM requisiciones r
        LEFT JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
        LEFT JOIN productos p ON rd.producto_id = p.id
        GROUP BY r.semana
        ORDER BY CASE WHEN r.semana >= 41 THEN r.semana - 100 ELSE r.semana END
        """
        )
        df_resumen_semana = pd.read_sql_query(query_resumen_semana, db.engine)

        # ============================================================
        # 5. RESUMEN POR DESTINO
        # ============================================================
        query_resumen_destino = text(
            """
        SELECT 
            COALESCE(r.destino, '(Sin Destino)') as Destino,
            COUNT(DISTINCT r.id) as Num_Requisiciones,
            COUNT(rd.id) as Total_Lineas,
            COUNT(DISTINCT rd.producto_id) as Productos_Unicos,
            SUM(rd.cantidad_solicitada) as Total_Solicitado,
            SUM(rd.cantidad_entregada) as Total_Entregado,
            ROUND(SUM(rd.cantidad_solicitada * COALESCE(p.costo_promedio, p.costo_unitario, 0)), 2) as Valor_Solicitado,
            ROUND(SUM(rd.cantidad_entregada * COALESCE(p.costo_promedio, p.costo_unitario, 0)), 2) as Valor_Entregado,
            MIN(r.fecha_solicitud) as Primera_Fecha,
            MAX(r.fecha_solicitud) as Ultima_Fecha
        FROM requisiciones r
        LEFT JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
        LEFT JOIN productos p ON rd.producto_id = p.id
        GROUP BY r.destino
        ORDER BY Num_Requisiciones DESC
        """
        )
        df_resumen_destino = pd.read_sql_query(query_resumen_destino, db.engine)

        # ============================================================
        # 6. RESUMEN POR SOLICITANTE
        # ============================================================
        query_resumen_solicitante = text(
            """
        SELECT 
            r.solicitante_id as Solicitante_ID,
            u.nombre as Solicitante_Nombre,
            COUNT(DISTINCT r.id) as Num_Requisiciones,
            COUNT(rd.id) as Total_Lineas,
            SUM(rd.cantidad_solicitada) as Total_Solicitado,
            SUM(rd.cantidad_entregada) as Total_Entregado,
            ROUND(SUM(rd.cantidad_solicitada * COALESCE(p.costo_promedio, p.costo_unitario, 0)), 2) as Valor_Solicitado,
            ROUND(SUM(rd.cantidad_entregada * COALESCE(p.costo_promedio, p.costo_unitario, 0)), 2) as Valor_Entregado,
            GROUP_CONCAT(DISTINCT r.destino) as Destinos_Frecuentes
        FROM requisiciones r
        LEFT JOIN usuarios u ON r.solicitante_id = u.id
        LEFT JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
        LEFT JOIN productos p ON rd.producto_id = p.id
        GROUP BY r.solicitante_id
        ORDER BY Num_Requisiciones DESC
        """
        )
        df_resumen_solicitante = pd.read_sql_query(query_resumen_solicitante, db.engine)

        # ============================================================
        # 7. RESUMEN POR PRODUCTO
        # ============================================================
        query_resumen_producto = text(
            """
        SELECT 
            p.id as Producto_ID,
            p.sku as SKU,
            p.nombre as Nombre_Producto,
            COUNT(DISTINCT rd.requisicion_id) as Num_Requisiciones,
            COUNT(rd.id) as Veces_Solicitado,
            SUM(rd.cantidad_solicitada) as Total_Solicitado,
            SUM(rd.cantidad_entregada) as Total_Entregado,
            ROUND(AVG(rd.cantidad_solicitada), 2) as Promedio_Por_Solicitud,
            p.stock_actual as Stock_Actual,
            p.stock_minimo as Stock_Minimo,
            p.stock_maximo as Stock_Maximo,
            COALESCE(p.costo_promedio, p.costo_unitario, 0) as Costo_Unitario,
            ROUND(SUM(rd.cantidad_solicitada) * COALESCE(p.costo_promedio, p.costo_unitario, 0), 2) as Valor_Total_Solicitado,
            ROUND(SUM(rd.cantidad_entregada) * COALESCE(p.costo_promedio, p.costo_unitario, 0), 2) as Valor_Total_Entregado,
            CASE 
                WHEN p.stock_actual = 0 THEN 'SIN STOCK'
                WHEN p.stock_actual <= p.stock_minimo THEN 'BAJO STOCK'
                WHEN p.stock_actual >= p.stock_maximo THEN 'EXCESO STOCK'
                ELSE 'NORMAL'
            END as Estado_Stock
        FROM productos p
        LEFT JOIN requisiciones_detalle rd ON p.id = rd.producto_id
        GROUP BY p.id
        ORDER BY Total_Solicitado DESC
        """
        )
        df_resumen_producto = pd.read_sql_query(query_resumen_producto, db.engine)

        # ============================================================
        # 8. CATÁLOGO PRODUCTOS
        # ============================================================
        query_productos = text(
            """
        SELECT 
            p.id as Producto_ID,
            p.sku as SKU,
            p.nombre as Nombre,
            p.descripcion as Descripcion,
            p.stock_actual as Stock_Actual,
            p.stock_minimo as Stock_Minimo,
            p.stock_maximo as Stock_Maximo,
            p.costo_promedio as Costo_Promedio,
            p.costo_unitario as Costo_Unitario,
            CASE 
                WHEN p.stock_actual = 0 THEN 'SIN STOCK'
                WHEN p.stock_actual <= p.stock_minimo THEN 'BAJO STOCK'
                WHEN p.stock_actual >= p.stock_maximo THEN 'EXCESO STOCK'
                ELSE 'NORMAL'
            END as Estado_Stock,
            p.activo as Activo,
            m.nombre as Marca,
            cp.nombre as Categoria,
            um.nombre as Unidad_Medida,
            p.creado_en as Creado_En,
            p.actualizado_en as Actualizado_En
        FROM productos p
        LEFT JOIN marcas m ON p.marca_id = m.id
        LEFT JOIN categorias_productos cp ON p.categoria_id = cp.id
        LEFT JOIN unidades_medida um ON p.unidad_medida_id = um.id
        ORDER BY p.id
        """
        )
        df_productos = pd.read_sql_query(query_productos, db.engine)

        # ============================================================
        # 9. ÓRDENES DE COMPRA
        # ============================================================
        query_ordenes = text(
            """
        SELECT 
            oc.id as OC_ID,
            oc.numero as Numero_OC,
            oc.estado as Estado,
            oc.fecha_creacion as Fecha_Creacion,
            oc.total as Total,
            oc.observaciones as Observaciones,
            pr.nombre as Proveedor
        FROM ordenes_compra oc
        LEFT JOIN proveedores pr ON oc.proveedor_id = pr.id
        ORDER BY oc.id
        """
        )
        df_ordenes = pd.read_sql_query(query_ordenes, db.engine)

        # ============================================================
        # 10. USUARIOS
        # ============================================================
        query_usuarios = text(
            """
        SELECT 
            u.id as Usuario_ID,
            u.codigo as Codigo,
            u.nombre as Nombre,
            u.email as Email,
            u.username as Username,
            u.rol_id as Rol_ID,
            r.nombre as Rol_Nombre,
            u.activo as Activo
        FROM usuarios u
        LEFT JOIN roles r ON u.rol_id = r.id
        ORDER BY u.id
        """
        )
        df_usuarios = pd.read_sql_query(query_usuarios, db.engine)

        # ============================================================
        # 11. PROVEEDORES
        # ============================================================
        df_proveedores = pd.read_sql_query(
            text("SELECT * FROM proveedores ORDER BY id"), db.engine
        )

        # ============================================================
        # 12. CATÁLOGOS
        # ============================================================
        df_roles = pd.read_sql_query(text("SELECT * FROM roles ORDER BY id"), db.engine)
        df_turnos = pd.read_sql_query(
            text("SELECT * FROM turnos ORDER BY id"), db.engine
        )
        df_areas = pd.read_sql_query(text("SELECT * FROM areas ORDER BY id"), db.engine)

        # ============================================================
        # 13. ESTADÍSTICAS GENERALES
        # ============================================================
        total_req = len(df_req_flujo)
        total_det = len(df_detalles)

        stats_data = {
            "Métrica": [
                "--- REQUISICIONES ---",
                "Total Requisiciones",
                "Requisiciones ENTREGADAS",
                "--- DETALLES ---",
                "Total Líneas de Detalle",
                "Productos Únicos Solicitados",
                "Total Cantidad Solicitada",
                "Total Cantidad Entregada",
                "Promedio Productos por Requisición",
                "--- VALORES ---",
                "Valor Total Solicitado",
                "Valor Total Entregado",
                "--- CLASIFICACIÓN ---",
                "Destinos Únicos",
                "Semanas con Actividad",
                "Solicitantes Activos",
                "--- CATÁLOGOS ---",
                "Productos en Catálogo",
                "Órdenes de Compra",
                "Usuarios en Sistema",
                "Proveedores Registrados",
                "Entregas Registradas",
                "--- GENERADO ---",
                "Fecha de Generación",
            ],
            "Valor": [
                "",
                total_req,
                (
                    len(df_req_flujo[df_req_flujo["Estado"] == "ENTREGADA"])
                    if total_req > 0
                    else 0
                ),
                "",
                total_det,
                df_detalles["Producto_ID"].nunique() if total_det > 0 else 0,
                df_detalles["Cantidad_Solicitada"].sum() if total_det > 0 else 0,
                df_detalles["Cantidad_Entregada"].sum() if total_det > 0 else 0,
                round(total_det / total_req, 2) if total_req > 0 else 0,
                "",
                (
                    f"${df_detalles['Valor_Solicitado'].sum():,.2f}"
                    if total_det > 0
                    else "$0.00"
                ),
                (
                    f"${df_detalles['Valor_Entregado'].sum():,.2f}"
                    if total_det > 0
                    else "$0.00"
                ),
                "",
                df_req_flujo["Destino"].nunique() if total_req > 0 else 0,
                df_req_flujo["Semana"].nunique() if total_req > 0 else 0,
                df_req_flujo["Solicitante_ID"].nunique() if total_req > 0 else 0,
                "",
                len(df_productos),
                len(df_ordenes),
                len(df_usuarios),
                len(df_proveedores),
                len(df_entregas),
                "",
                datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            ],
        }
        df_estadisticas = pd.DataFrame(stats_data)

        # ============================================================
        # GENERAR ARCHIVO EXCEL
        # ============================================================
        excel_buffer = BytesIO()

        with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
            df_estadisticas.to_excel(writer, sheet_name="01_ESTADISTICAS", index=False)
            df_req_flujo.to_excel(
                writer, sheet_name="02_Requisiciones_Flujo", index=False
            )
            df_detalles.to_excel(writer, sheet_name="03_Detalle_Completo", index=False)
            df_entregas.to_excel(writer, sheet_name="04_Entregas", index=False)
            df_resumen_semana.to_excel(
                writer, sheet_name="05_Resumen_x_Semana", index=False
            )
            df_resumen_destino.to_excel(
                writer, sheet_name="06_Resumen_x_Destino", index=False
            )
            df_resumen_solicitante.to_excel(
                writer, sheet_name="07_Resumen_x_Solicitante", index=False
            )
            df_resumen_producto.to_excel(
                writer, sheet_name="08_Resumen_x_Producto", index=False
            )
            df_productos.to_excel(
                writer, sheet_name="09_Catalogo_Productos", index=False
            )
            df_ordenes.to_excel(writer, sheet_name="10_Ordenes_Compra", index=False)
            df_usuarios.to_excel(writer, sheet_name="11_Usuarios", index=False)
            df_proveedores.to_excel(writer, sheet_name="12_Proveedores", index=False)
            df_roles.to_excel(writer, sheet_name="13_CAT_Roles", index=False)
            df_turnos.to_excel(writer, sheet_name="14_CAT_Turnos", index=False)
            df_areas.to_excel(writer, sheet_name="15_CAT_Areas", index=False)

        excel_buffer.seek(0)

        filename = (
            f'RESPALDO_COMPLETO_SISTEMA_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
        )

        logger.info(f"Respaldo ultra completo generado: {filename}")

        return send_file(
            excel_buffer,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            as_attachment=True,
            download_name=filename,
        )

    except Exception as e:
        logger.error(f"Error generando respaldo completo: {e}")
        return jsonify({"error": str(e)}), 500
