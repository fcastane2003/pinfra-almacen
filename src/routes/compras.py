"""
API Routes para Módulo de Compras v2.0 - Mejorado
Flujo: Orden de Compra -> Factura -> Inventario
"""

from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, date
from src.models import db
from src.models.compras import (
    OrdenCompra,
    OrdenCompraDetalle,
    Proveedor,
    Factura,
    FacturaDetalle,
)
from src.models.inventario import Producto, MovimientoInventario
from src.models.usuarios import Usuario
from src.utils.auth_decorators import require_role, require_auth
from src.utils.rate_limiter import rate_limit_api, rate_limit_strict
from sqlalchemy import func, desc
from werkzeug.utils import secure_filename
import os

compras_bp = Blueprint("compras", __name__, url_prefix="/api/compras")

# Configuración de archivos permitidos
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "pdf", "webp"}
UPLOAD_FOLDER_ORDENES = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "uploads",
    "evidencias",
    "ordenes",
)
UPLOAD_FOLDER_FACTURAS = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "uploads",
    "evidencias",
    "facturas",
)


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# ============================================================================
# ÓRDENES DE COMPRA
# ============================================================================


@compras_bp.route("/ordenes", methods=["GET"])
@jwt_required()
def get_ordenes():
    """Obtener lista de órdenes de compra con filtros"""
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 10, type=int)
        estado = request.args.get("estado", None, type=str)

        query = OrdenCompra.query
        if estado:
            query = query.filter_by(estado=estado)

        pagination = query.order_by(OrdenCompra.fecha_creacion.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )

        data_list = []
        for o in pagination.items:
            try:
                data_list.append(
                    {
                        "id": o.id,
                        "numero": o.numero,
                        "proveedor_id": o.proveedor_id,
                        "proveedor": o.proveedor.nombre if o.proveedor else None,
                        "fecha": (
                            o.fecha_creacion.strftime("%d/%m/%Y")
                            if o.fecha_creacion
                            else ""
                        ),
                        "estado": o.estado,
                        "subtotal": float(o.total) if o.total else 0.0,
                        "iva": (float(o.total) * 0.16) if o.total else 0.0,
                        "total": (float(o.total) * 1.16) if o.total else 0.0,
                        "cantidad_detalles": len(o.detalles) if o.detalles else 0,
                    }
                )
            except Exception as e:
                return (
                    jsonify(
                        {
                            "error": f"Error processing order {o.numero}: {str(e)}",
                            "details": str(e),
                        }
                    ),
                    500,
                )

        return (
            jsonify(
                {
                    "data": data_list,
                    "total": pagination.total,
                    "pages": pagination.pages,
                    "current_page": page,
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@compras_bp.route("/ordenes", methods=["POST"])
@jwt_required()
def create_orden():
    """Crear nueva orden de compra"""
    try:
        data = request.get_json()
        usuario_id = get_jwt_identity()

        # Validar campos requeridos
        if not data.get("numero") or not data.get("proveedor_id"):
            return jsonify({"error": "Número y Proveedor son requeridos"}), 400

        # Verificar que el número sea único
        existe = OrdenCompra.query.filter_by(numero=data.get("numero")).first()
        if existe:
            return jsonify({"error": "El número de orden ya existe"}), 400

        # Crear orden
        orden = OrdenCompra(
            numero=data.get("numero"),
            proveedor_id=data.get("proveedor_id"),
            fecha_creacion=datetime.strptime(
                data.get("fecha", date.today().isoformat()), "%Y-%m-%d"
            ),
            estado="Pendiente Facturación",
            total=0,
            creado_por_id=usuario_id,
            observaciones=data.get("observaciones", ""),
        )

        db.session.add(orden)
        db.session.flush()

        # Calcular total
        total = 0
        for detalle_data in data.get("detalles", []):
            cantidad = float(detalle_data.get("cantidad", 0))
            precio = float(detalle_data.get("precio_unitario", 0))
            total += cantidad * precio

        orden.total = total
        db.session.commit()

        return (
            jsonify(
                {
                    "id": orden.id,
                    "numero": orden.numero,
                    "mensaje": "Orden de compra creada exitosamente",
                }
            ),
            201,
        )

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@compras_bp.route("/ordenes/<int:id>", methods=["GET"])
@jwt_required()
def get_orden_detalle(id):
    """Obtener detalle completo de una orden"""
    try:
        orden = OrdenCompra.query.get(id)
        if not orden:
            return jsonify({"error": "Orden no encontrada"}), 404

        subtotal = float(orden.total) if orden.total else 0.0
        iva = subtotal * 0.16
        total = subtotal + iva

        return (
            jsonify(
                {
                    "id": orden.id,
                    "numero": orden.numero,
                    "proveedor_id": orden.proveedor_id,
                    "proveedor": orden.proveedor.nombre if orden.proveedor else None,
                    "fecha": (
                        orden.fecha_creacion.strftime("%d/%m/%Y")
                        if orden.fecha_creacion
                        else ""
                    ),
                    "fecha_creacion": (
                        orden.fecha_creacion.isoformat() if orden.fecha_creacion else ""
                    ),
                    "estado": orden.estado,
                    "subtotal": subtotal,
                    "iva": iva,
                    "total": total,
                    "observaciones": orden.observaciones or "",
                    "creado_por": orden.creado_por.nombre if orden.creado_por else None,
                    "detalles": [
                        {
                            "id": d.id,
                            "producto_id": d.producto_id,
                            "producto": d.producto.nombre if d.producto else None,
                            "cantidad": float(d.cantidad),
                            "costo_unitario": float(d.costo_unitario),
                            "monto": float(d.cantidad) * float(d.costo_unitario),
                        }
                        for d in orden.detalles
                    ],
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@compras_bp.route("/ordenes/<int:id>", methods=["PUT"])
@jwt_required()
def update_orden(id):
    """Actualizar orden de compra"""
    try:
        orden = OrdenCompra.query.get(id)
        if not orden:
            return jsonify({"error": "Orden no encontrada"}), 404

        data = request.get_json()

        # Validar campos
        if not data.get("numero") or not data.get("proveedor_id"):
            return jsonify({"error": "Número y Proveedor son requeridos"}), 400

        # Verificar que el número sea único (excepto para la orden actual)
        existe = OrdenCompra.query.filter(
            OrdenCompra.numero == data.get("numero"), OrdenCompra.id != id
        ).first()
        if existe:
            return jsonify({"error": "El número de orden ya existe"}), 400

        # Actualizar campos
        orden.numero = data.get("numero")
        orden.proveedor_id = data.get("proveedor_id")
        orden.observaciones = data.get("observaciones", "")

        if data.get("fecha"):
            try:
                orden.fecha_creacion = datetime.strptime(data.get("fecha"), "%Y-%m-%d")
            except:
                pass

        db.session.commit()

        return (
            jsonify(
                {
                    "id": orden.id,
                    "numero": orden.numero,
                    "mensaje": "Orden actualizada exitosamente",
                }
            ),
            200,
        )

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


# ============================================================================
# FACTURAS
# ============================================================================


@compras_bp.route("/facturas", methods=["GET"])
@jwt_required()
def get_facturas():
    """Obtener lista de facturas con filtros"""
    try:
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 10, type=int)
        estado = request.args.get("estado", None, type=str)

        query = Factura.query
        if estado:
            query = query.filter_by(estado=estado)

        pagination = query.order_by(Factura.fecha_factura.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )

        return (
            jsonify(
                {
                    "data": [
                        {
                            "id": f.id,
                            "numero_factura": f.numero_factura,
                            "numero_orden": (
                                f.orden_compra.numero if f.orden_compra else "N/A"
                            ),
                            "proveedor": f.proveedor.nombre if f.proveedor else None,
                            "fecha": (
                                f.fecha_factura.strftime("%d/%m/%Y")
                                if f.fecha_factura
                                else ""
                            ),
                            "estado": f.estado,
                            "total": float(f.total) if f.total else 0.0,
                            "subtotal": float(f.total) if f.total else 0.0,
                            "iva": (float(f.total) * 0.16) if f.total else 0.0,
                            "total_con_iva": (
                                (float(f.total) * 1.16) if f.total else 0.0
                            ),
                            "cantidad_productos": len(f.detalles),
                            "procesada_inventario": f.procesada_inventario,
                            "detalles": [
                                {
                                    "id": d.id,
                                    "producto_id": d.producto_id,
                                    "producto": (
                                        d.producto.nombre if d.producto else None
                                    ),
                                    "cantidad": float(d.cantidad),
                                    "precio_unitario": float(d.precio_unitario),
                                    "monto": float(d.monto),
                                }
                                for d in f.detalles
                            ],
                        }
                        for f in pagination.items
                    ],
                    "total": pagination.total,
                    "pages": pagination.pages,
                    "current_page": page,
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@compras_bp.route("/facturas/sugerir-numero", methods=["GET"])
@jwt_required()
def sugerir_numero_factura():
    """Sugerir número de factura único"""
    try:
        from datetime import date

        # Generar formato: FAC-YYYYMMDD-###
        hoy = date.today().isoformat().replace("-", "")  # YYYYMMDD

        # Buscar el último número de factura del día
        contador = 1
        while True:
            numero_sugerido = f"FAC-{hoy}-{contador:03d}"
            existe = Factura.query.filter_by(numero_factura=numero_sugerido).first()
            if not existe:
                return jsonify({"numero_sugerido": numero_sugerido}), 200
            contador += 1
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@compras_bp.route("/facturas", methods=["POST"])
@jwt_required()
def create_factura():
    """Crear nueva factura desde orden de compra"""
    try:
        from datetime import date

        data = request.get_json()
        usuario_id = get_jwt_identity()

        # Validar campos requeridos
        if not data.get("numero_factura") or not data.get("orden_compra_id"):
            return (
                jsonify(
                    {"error": "Número de Factura y Orden de Compra son requeridos"}
                ),
                400,
            )

        # Obtener orden
        orden = OrdenCompra.query.get(data.get("orden_compra_id"))
        if not orden:
            return jsonify({"error": "Orden de compra no encontrada"}), 404

        # Verificar que el número sea único
        numero_factura = data.get("numero_factura").strip()
        existe = Factura.query.filter_by(numero_factura=numero_factura).first()
        if existe:
            # Sugerir un número alternativo
            hoy = date.today().isoformat().replace("-", "")
            contador = 1
            while True:
                numero_sugerido = f"FAC-{hoy}-{contador:03d}"
                if not Factura.query.filter_by(numero_factura=numero_sugerido).first():
                    break
                contador += 1

            return (
                jsonify(
                    {
                        "error": f'El número de factura "{numero_factura}" ya existe',
                        "numero_sugerido": numero_sugerido,
                    }
                ),
                400,
            )

        # Crear factura
        factura = Factura(
            numero_factura=data.get("numero_factura"),
            orden_compra_id=orden.id,
            proveedor_id=orden.proveedor_id,
            fecha_factura=datetime.strptime(
                data.get("fecha_factura", date.today().isoformat()), "%Y-%m-%d"
            ),
            fecha_recepcion=datetime.strptime(
                data.get("fecha_recepcion", date.today().isoformat()), "%Y-%m-%d"
            ),
            estado="Borrador",
            procesada_inventario=False,
            recibido_por_id=usuario_id,
            observaciones=data.get("observaciones", ""),
        )

        db.session.add(factura)
        db.session.flush()

        # Agregar detalles
        total = 0
        for detalle_data in data.get("detalles", []):
            cantidad = float(detalle_data.get("cantidad", 0))
            # Usar costo_unitario que viene del frontend, o precio_unitario como fallback
            precio = float(
                detalle_data.get(
                    "costo_unitario", detalle_data.get("precio_unitario", 0)
                )
            )
            monto = float(detalle_data.get("monto", cantidad * precio))

            detalle = FacturaDetalle(
                factura_id=factura.id,
                producto_id=detalle_data.get("producto_id"),
                cantidad=cantidad,
                precio_unitario=precio,
                monto=monto,
                estado=detalle_data.get("estado", "Recibido"),
                observaciones=detalle_data.get("observaciones", ""),
            )
            db.session.add(detalle)
            total += monto

        factura.total = total
        db.session.commit()

        return (
            jsonify(
                {
                    "id": factura.id,
                    "numero_factura": factura.numero_factura,
                    "mensaje": "Factura creada exitosamente como borrador",
                }
            ),
            201,
        )

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@compras_bp.route("/facturas/<int:id>", methods=["GET"])
@jwt_required()
def get_factura_v2_detalle(id):
    """Obtener detalle completo de una factura (v2)"""
    try:
        factura = Factura.query.get(id)
        if not factura:
            return jsonify({"error": "Factura no encontrada"}), 404

        return (
            jsonify(
                {
                    "id": factura.id,
                    "numero_factura": factura.numero_factura,
                    "numero_orden": (
                        factura.orden_compra.numero if factura.orden_compra else "N/A"
                    ),
                    "orden_compra_id": factura.orden_compra_id,
                    "proveedor_id": factura.proveedor_id,
                    "proveedor": (
                        factura.proveedor.nombre if factura.proveedor else None
                    ),
                    "fecha_factura": (
                        factura.fecha_factura.strftime("%d/%m/%Y")
                        if factura.fecha_factura
                        else ""
                    ),
                    "fecha_recepcion": (
                        factura.fecha_recepcion.strftime("%d/%m/%Y")
                        if factura.fecha_recepcion
                        else ""
                    ),
                    "fecha_factura_iso": (
                        factura.fecha_factura.isoformat()
                        if factura.fecha_factura
                        else ""
                    ),
                    "fecha_recepcion_iso": (
                        factura.fecha_recepcion.isoformat()
                        if factura.fecha_recepcion
                        else ""
                    ),
                    "estado": factura.estado,
                    "procesada_inventario": factura.procesada_inventario,
                    "total": float(factura.total) if factura.total else 0.0,
                    "observaciones": factura.observaciones or "",
                    "recibido_por": (
                        factura.recibido_por.nombre if factura.recibido_por else None
                    ),
                    "detalles": [
                        {
                            "id": d.id,
                            "producto_id": d.producto_id,
                            "producto": d.producto.nombre if d.producto else None,
                            "cantidad": float(d.cantidad),
                            "precio_unitario": float(d.precio_unitario),
                            "monto": float(d.monto),
                            "estado": d.estado,
                            "observaciones": d.observaciones or "",
                        }
                        for d in factura.detalles
                    ],
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@compras_bp.route("/facturas/<int:id>", methods=["PUT"])
@jwt_required()
def update_factura(id):
    """Actualizar factura"""
    try:
        factura = Factura.query.get(id)
        if not factura:
            return jsonify({"error": "Factura no encontrada"}), 404

        # Solo permitir edición en estado Borrador
        if factura.estado != "Borrador":
            return (
                jsonify({"error": "Solo se pueden editar facturas en estado Borrador"}),
                400,
            )

        data = request.get_json()

        # Validar número de factura único
        if (
            data.get("numero_factura")
            and data.get("numero_factura") != factura.numero_factura
        ):
            existe = Factura.query.filter(
                Factura.numero_factura == data.get("numero_factura"), Factura.id != id
            ).first()
            if existe:
                return jsonify({"error": "El número de factura ya existe"}), 400

        # Actualizar campos
        if data.get("numero_factura"):
            factura.numero_factura = data.get("numero_factura")

        if data.get("fecha_factura"):
            try:
                factura.fecha_factura = datetime.strptime(
                    data.get("fecha_factura"), "%Y-%m-%d"
                )
            except:
                pass

        if data.get("fecha_recepcion"):
            try:
                factura.fecha_recepcion = datetime.strptime(
                    data.get("fecha_recepcion"), "%Y-%m-%d"
                )
            except:
                pass

        if data.get("observaciones") is not None:
            factura.observaciones = data.get("observaciones")

        db.session.commit()

        return (
            jsonify(
                {
                    "id": factura.id,
                    "numero_factura": factura.numero_factura,
                    "mensaje": "Factura actualizada exitosamente",
                }
            ),
            200,
        )

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@compras_bp.route("/facturas/<int:id>/completar", methods=["POST"])
@jwt_required()
def completar_factura(id):
    """
    Completar factura y procesar inventario automáticamente.

    IMPORTANTE: Antes de completar, todos los items deben estar marcados como
    Recibido, Parcial o Pendiente usando el endpoint
    POST /api/compras/facturas/{id}/detalles/{detalle_id}/marcar-recepcion

    Acciones realizadas:
    1. Valida que todos los items estén marcados
    2. Actualiza stock disponible de cada producto RECIBIDO O PARCIAL
    3. Calcula y actualiza costo promedio ponderado
    4. Crea registros de MovimientoInventario para auditoría
    5. Marca factura como completada y procesada
    6. Actualiza estado de orden asociada

    Returns:
        200: Factura completada exitosamente
        400: Items sin marcar, factura ya completada, o datos inválidos
        404: Factura o producto no encontrado
        500: Error en procesamiento
    """
    try:
        usuario_id = get_jwt_identity()
        factura = Factura.query.get(id)

        if not factura:
            return jsonify({"error": "Factura no encontrada"}), 404

        if factura.estado == "Completada":
            return jsonify({"error": "La factura ya está completada"}), 400

        # VALIDACIÓN: Verificar que todos los items estén marcados
        items_sin_marcar = []
        for detalle in factura.detalles:
            estado = detalle.estado or "Sin marcar"
            if estado == "Sin marcar":
                items_sin_marcar.append(
                    {
                        "id": detalle.id,
                        "producto": (
                            detalle.producto.nombre
                            if detalle.producto
                            else f"Producto {detalle.producto_id}"
                        ),
                    }
                )

        if items_sin_marcar:
            return (
                jsonify(
                    {
                        "error": f"No se puede completar la factura. {len(items_sin_marcar)} item(s) sin marcar.",
                        "items_sin_marcar": items_sin_marcar,
                        "sugerencia": "Use POST /api/compras/facturas/{id}/detalles/{detalle_id}/marcar-recepcion para marcar cada item",
                    }
                ),
                400,
            )

        # Procesar inventario SOLO para items Recibido o Parcial
        detalles_procesados = []
        for detalle in factura.detalles:
            # IMPORTANTE: Solo actualizar inventario si el item fue RECIBIDO O PARCIAL
            # Si está PENDIENTE, no se agrega al inventario
            if detalle.estado not in ["Recibido", "Parcial"]:
                detalles_procesados.append(
                    {
                        "producto_id": detalle.producto_id,
                        "producto_nombre": (
                            detalle.producto.nombre
                            if detalle.producto
                            else f"Producto {detalle.producto_id}"
                        ),
                        "estado": detalle.estado,
                        "cantidad_solicitada": float(detalle.cantidad),
                        "cantidad_ingresada": 0,
                        "inventario_actualizado": False,
                        "razon": f"Item marcado como {detalle.estado} - No se actualiza inventario",
                    }
                )
                continue

            producto = Producto.query.get(detalle.producto_id)
            if not producto:
                return (
                    jsonify({"error": f"Producto {detalle.producto_id} no encontrado"}),
                    404,
                )

            # Convertir a float para cálculos
            stock_actual = float(producto.stock_actual)
            cantidad = float(detalle.cantidad)
            costo_unitario = float(detalle.precio_unitario)
            costo_promedio = float(producto.costo_promedio)

            # Calcular nuevo costo promedio ponderado (antes de actualizar stock)
            # fórmula: (stock_actual * costo_promedio + cantidad * costo_unitario) / (stock_actual + cantidad)
            if stock_actual + cantidad > 0:
                nuevo_costo_promedio = (
                    (stock_actual * costo_promedio) + (cantidad * costo_unitario)
                ) / (stock_actual + cantidad)
            else:
                nuevo_costo_promedio = costo_unitario

            # Actualizar stock, costo promedio Y costo unitario
            producto.stock_actual = stock_actual + cantidad
            producto.costo_promedio = nuevo_costo_promedio
            # También actualizar costo_unitario para mantener sincronización con reportes
            producto.costo_unitario = nuevo_costo_promedio

            # Registrar movimiento de inventario (auditoría)
            movimiento = MovimientoInventario(
                producto_id=detalle.producto_id,
                tipo="Entrada",
                cantidad=cantidad,
                costo_unitario=costo_unitario,
                referencia_tipo="factura",
                referencia_id=factura.id,
                usuario_id=usuario_id,
                observaciones=f"Entrada por Factura {factura.numero_factura} (Estado: {detalle.estado}) - Costo Unitario: ${costo_unitario:.2f}",
            )
            db.session.add(movimiento)

            # Registrar detalle procesado para respuesta
            detalles_procesados.append(
                {
                    "producto_id": producto.id,
                    "producto_nombre": producto.nombre,
                    "estado": detalle.estado,
                    "cantidad_solicitada": float(detalle.cantidad),
                    "cantidad_ingresada": cantidad,
                    "nuevo_stock": float(producto.stock_actual),
                    "costo_promedio_anterior": costo_promedio,
                    "costo_promedio_nuevo": nuevo_costo_promedio,
                    "inventario_actualizado": True,
                }
            )

        # Actualizar estado de factura
        factura.estado = "Completada"
        factura.procesada_inventario = True

        # Actualizar estado de orden asociada
        if factura.orden_compra:
            factura.orden_compra.estado = "Completada"

        # Guardar cambios
        db.session.commit()

        return (
            jsonify(
                {
                    "id": factura.id,
                    "numero_factura": factura.numero_factura,
                    "mensaje": "Factura completada e inventario actualizado",
                    "detalles_procesados": detalles_procesados,
                    "cantidad_productos": len(
                        [
                            d
                            for d in detalles_procesados
                            if d.get("inventario_actualizado", False)
                        ]
                    ),
                    "cantidad_pendientes": len(
                        [
                            d
                            for d in detalles_procesados
                            if not d.get("inventario_actualizado", False)
                        ]
                    ),
                }
            ),
            200,
        )

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@compras_bp.route(
    "/facturas/<int:factura_id>/detalles/<int:detalle_id>/marcar-recepcion",
    methods=["POST"],
)
@jwt_required()
def marcar_recepcion_item(factura_id, detalle_id):
    """
    Marcar un item específico de la factura como Recibido, Parcial o Pendiente.

    Body:
        {
            "estado": "Recibido|Parcial|Pendiente",
            "observaciones": "opcional: razón del estado"
        }

    Returns:
        200: Item marcado exitosamente
        400: Factura ya completada o datos inválidos
        404: Factura o detalle no encontrado
    """
    try:
        factura = Factura.query.get(factura_id)
        if not factura:
            return jsonify({"error": "Factura no encontrada"}), 404

        if factura.estado != "Borrador":
            return (
                jsonify(
                    {
                        "error": "Solo se pueden editar detalles en facturas en estado Borrador"
                    }
                ),
                400,
            )

        detalle = FacturaDetalle.query.filter(
            FacturaDetalle.id == detalle_id, FacturaDetalle.factura_id == factura_id
        ).first()

        if not detalle:
            return jsonify({"error": "Detalle de factura no encontrado"}), 404

        data = request.get_json()
        nuevo_estado = data.get("estado", "").strip()

        # Validar estado
        estados_validos = ["Recibido", "Parcial", "Pendiente"]
        if nuevo_estado not in estados_validos:
            return (
                jsonify(
                    {
                        "error": f"Estado inválido. Debe ser uno de: {', '.join(estados_validos)}"
                    }
                ),
                400,
            )

        # Actualizar estado y observaciones
        detalle.estado = nuevo_estado
        if data.get("observaciones"):
            detalle.observaciones = data.get("observaciones")

        db.session.commit()

        return (
            jsonify(
                {
                    "id": detalle.id,
                    "producto_id": detalle.producto_id,
                    "estado": detalle.estado,
                    "observaciones": detalle.observaciones,
                    "mensaje": f"Item marcado como {nuevo_estado}",
                }
            ),
            200,
        )

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@compras_bp.route("/facturas/<int:id>/validar-recepcion", methods=["GET"])
@jwt_required()
def validar_recepcion_factura(id):
    """
    Validar si todos los items de la factura han sido marcados.

    Returns:
        200:
            {
                "valida": bool,
                "detalles": [
                    {"id": int, "producto": str, "estado": str},
                    ...
                ],
                "items_sin_marcar": int
            }
    """
    try:
        factura = Factura.query.get(id)
        if not factura:
            return jsonify({"error": "Factura no encontrada"}), 404

        detalles_info = []
        items_sin_marcar = 0

        for detalle in factura.detalles:
            estado_actual = detalle.estado or "Sin marcar"
            detalles_info.append(
                {
                    "id": detalle.id,
                    "producto": (
                        detalle.producto.nombre
                        if detalle.producto
                        else f"Producto {detalle.producto_id}"
                    ),
                    "estado": estado_actual,
                    "cantidad": float(detalle.cantidad),
                    "observaciones": detalle.observaciones or "",
                }
            )

            if estado_actual == "Sin marcar":
                items_sin_marcar += 1

        # La factura es válida si NO hay items sin marcar
        valida = items_sin_marcar == 0

        return (
            jsonify(
                {
                    "valida": valida,
                    "detalles": detalles_info,
                    "items_sin_marcar": items_sin_marcar,
                    "total_items": len(factura.detalles),
                    "mensaje": (
                        "Todos los items marcados. Listo para completar."
                        if valida
                        else f"Faltan {items_sin_marcar} items por marcar"
                    ),
                }
            ),
            200,
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@compras_bp.route("/facturas/<int:id>/anular", methods=["POST"])
@jwt_required()
def anular_factura(id):
    """Anular factura y revertir cambios de inventario"""
    try:
        usuario_id = get_jwt_identity()
        factura = Factura.query.get(id)

        if not factura:
            return jsonify({"error": "Factura no encontrada"}), 404

        if factura.estado == "Anulada":
            return jsonify({"error": "La factura ya está anulada"}), 400

        # Si fue procesada, revertir inventario
        if factura.procesada_inventario:
            for detalle in factura.detalles:
                producto = Producto.query.get(detalle.producto_id)
                if producto:
                    # Revertir stock
                    producto.stock_actual = float(producto.stock_actual) - float(
                        detalle.cantidad
                    )

                    # Registrar reversión
                    movimiento = MovimientoInventario(
                        producto_id=detalle.producto_id,
                        tipo="Salida",
                        cantidad=detalle.cantidad,
                        costo_unitario=detalle.precio_unitario,
                        referencia_tipo="factura",
                        referencia_id=factura.id,
                        usuario_id=usuario_id,
                        observaciones=f"Reversión por anulación de Factura {factura.numero_factura}",
                    )
                    db.session.add(movimiento)

        # Actualizar estado
        factura.estado = "Anulada"
        factura.procesada_inventario = False

        # Revertir estado de orden
        if factura.orden_compra:
            factura.orden_compra.estado = "Pendiente Facturación"

        db.session.commit()

        return (
            jsonify(
                {"id": factura.id, "mensaje": "Factura anulada y cambios revertidos"}
            ),
            200,
        )

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


# ============================================================================
# PROVEEDORES (mejorado)
# ============================================================================


@compras_bp.route("/proveedores", methods=["GET"])
@jwt_required()
def get_proveedores():
    """Obtener lista de proveedores activos"""
    try:
        proveedores = Proveedor.query.filter_by(activo=True).all()

        return (
            jsonify(
                {
                    "data": [
                        {
                            "id": p.id,
                            "codigo": p.codigo,
                            "nombre": p.nombre,
                            "contacto": p.contacto or "",
                            "email": p.email or "",
                            "telefono": p.telefono or "",
                            "terminos_pago": p.terminos_pago or "",
                            "dias_entrega": p.dias_entrega or 0,
                            "activo": p.activo,
                        }
                        for p in proveedores
                    ]
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================================
# DETALLES DE ÓRDENES DE COMPRA
# ============================================================================


@compras_bp.route("/ordenes/<int:orden_id>/detalles", methods=["GET"])
@jwt_required()
def get_orden_detalles(orden_id):
    """Obtener detalles de una orden"""
    try:
        orden = OrdenCompra.query.get(orden_id)
        if not orden:
            return jsonify({"error": "Orden no encontrada"}), 404

        return (
            jsonify(
                [
                    {
                        "id": d.id,
                        "producto_id": d.producto_id,
                        "producto": d.producto.nombre if d.producto else None,
                        "cantidad": float(d.cantidad),
                        "costo_unitario": float(d.costo_unitario),
                        "monto": float(d.cantidad) * float(d.costo_unitario),
                    }
                    for d in orden.detalles
                ]
            ),
            200,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@compras_bp.route("/ordenes/<int:orden_id>/detalles", methods=["POST"])
@jwt_required()
def create_orden_detalle(orden_id):
    """Agregar detalle a una orden"""
    try:
        orden = OrdenCompra.query.get(orden_id)
        if not orden:
            return jsonify({"error": "Orden no encontrada"}), 404

        data = request.get_json()

        # Validar campos
        if (
            not data.get("producto_id")
            or not data.get("cantidad")
            or not data.get("costo_unitario")
        ):
            return (
                jsonify(
                    {"error": "Producto, Cantidad y Costo Unitario son requeridos"}
                ),
                400,
            )

        # Crear detalle
        detalle = OrdenCompraDetalle(
            orden_compra_id=orden_id,
            producto_id=data.get("producto_id"),
            cantidad=data.get("cantidad"),
            costo_unitario=data.get("costo_unitario"),
        )

        # Actualizar total de la orden
        total_detalles = sum(
            float(d.cantidad) * float(d.costo_unitario) for d in orden.detalles
        )
        nuevo_total = total_detalles + float(data.get("cantidad")) * float(
            data.get("costo_unitario")
        )
        orden.total = nuevo_total

        db.session.add(detalle)
        db.session.commit()

        return (
            jsonify(
                {
                    "id": detalle.id,
                    "producto_id": detalle.producto_id,
                    "producto": detalle.producto.nombre if detalle.producto else None,
                    "cantidad": float(detalle.cantidad),
                    "costo_unitario": float(detalle.costo_unitario),
                    "monto": float(detalle.cantidad) * float(detalle.costo_unitario),
                }
            ),
            201,
        )

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@compras_bp.route("/ordenes/<int:orden_id>/detalles/<int:detalle_id>", methods=["PUT"])
@jwt_required()
def update_orden_detalle(orden_id, detalle_id):
    """Actualizar detalle de una orden"""
    try:
        orden = OrdenCompra.query.get(orden_id)
        if not orden:
            return jsonify({"error": "Orden no encontrada"}), 404

        detalle = OrdenCompraDetalle.query.get(detalle_id)
        if not detalle or detalle.orden_compra_id != orden_id:
            return jsonify({"error": "Detalle no encontrado"}), 404

        data = request.get_json()

        # Recalcular total anterior (sin este detalle)
        total_sin_detalle = sum(
            float(d.cantidad) * float(d.costo_unitario)
            for d in orden.detalles
            if d.id != detalle_id
        )

        # Actualizar detalle
        if "producto_id" in data:
            detalle.producto_id = data.get("producto_id")
        if "cantidad" in data:
            detalle.cantidad = data.get("cantidad")
        if "costo_unitario" in data:
            detalle.costo_unitario = data.get("costo_unitario")

        # Recalcular total
        nuevo_total = total_sin_detalle + float(detalle.cantidad) * float(
            detalle.costo_unitario
        )
        orden.total = nuevo_total

        db.session.commit()

        return (
            jsonify(
                {
                    "id": detalle.id,
                    "producto_id": detalle.producto_id,
                    "producto": detalle.producto.nombre if detalle.producto else None,
                    "cantidad": float(detalle.cantidad),
                    "costo_unitario": float(detalle.costo_unitario),
                    "monto": float(detalle.cantidad) * float(detalle.costo_unitario),
                }
            ),
            200,
        )

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@compras_bp.route(
    "/ordenes/<int:orden_id>/detalles/<int:detalle_id>", methods=["DELETE"]
)
@jwt_required()
def delete_orden_detalle(orden_id, detalle_id):
    """Eliminar detalle de una orden"""
    try:
        orden = OrdenCompra.query.get(orden_id)
        if not orden:
            return jsonify({"error": "Orden no encontrada"}), 404

        detalle = OrdenCompraDetalle.query.get(detalle_id)
        if not detalle or detalle.orden_compra_id != orden_id:
            return jsonify({"error": "Detalle no encontrado"}), 404

        # Recalcular total sin este detalle
        total_sin_detalle = sum(
            float(d.cantidad) * float(d.costo_unitario)
            for d in orden.detalles
            if d.id != detalle_id
        )
        orden.total = total_sin_detalle

        db.session.delete(detalle)
        db.session.commit()

        return jsonify({"mensaje": "Detalle eliminado exitosamente"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


# ============================================================================
# REPORTES
# ============================================================================


@compras_bp.route("/reportes/resumen", methods=["GET"])
@jwt_required()
def get_resumen_compras():
    """Obtener resumen de compras"""
    try:
        total_ordenes = OrdenCompra.query.count()
        total_facturas = Factura.query.count()
        total_subtotal = db.session.query(func.sum(Factura.total)).scalar() or 0
        total_gasto = float(total_subtotal) * 1.16  # Incluir IVA 16%
        facturas_pendientes = Factura.query.filter(Factura.estado == "Borrador").count()

        return (
            jsonify(
                {
                    "total_ordenes": total_ordenes,
                    "total_facturas": total_facturas,
                    "total_gasto": total_gasto,
                    "total_subtotal": float(total_subtotal),
                    "total_iva": float(total_subtotal) * 0.16,
                    "facturas_pendientes": facturas_pendientes,
                    "ordenes_por_completar": OrdenCompra.query.filter(
                        OrdenCompra.estado == "Pendiente Facturación"
                    ).count(),
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================================
# EVIDENCIAS - ÓRDENES DE COMPRA
# ============================================================================


@compras_bp.route("/ordenes/<int:orden_id>/evidencias", methods=["POST"])
@jwt_required()
def subir_evidencia_orden(orden_id):
    """Subir evidencia a una orden de compra"""
    try:
        orden = OrdenCompra.query.get(orden_id)
        if not orden:
            return jsonify({"error": "Orden no encontrada"}), 404

        if "archivo" not in request.files:
            return jsonify({"error": "No se encontró archivo"}), 400

        archivo = request.files["archivo"]
        if archivo.filename == "":
            return jsonify({"error": "Nombre de archivo vacío"}), 400

        if not allowed_file(archivo.filename):
            return jsonify({"error": "Tipo de archivo no permitido"}), 400

        # Crear directorio si no existe
        os.makedirs(UPLOAD_FOLDER_ORDENES, exist_ok=True)

        # Guardar archivo con nombre único
        ext = archivo.filename.rsplit(".", 1)[1].lower()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = secure_filename(f"orden_{orden_id}_{timestamp}.{ext}")
        filepath = os.path.join(UPLOAD_FOLDER_ORDENES, filename)
        archivo.save(filepath)

        # Agregar ruta al campo de evidencias (separado por |)
        if orden.evidencia_orden_ruta:
            orden.evidencia_orden_ruta += f"|{filename}"
        else:
            orden.evidencia_orden_ruta = filename

        db.session.commit()

        return (
            jsonify({"message": "Evidencia subida exitosamente", "archivo": filename}),
            200,
        )

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@compras_bp.route("/ordenes/<int:orden_id>/evidencias", methods=["GET"])
@jwt_required()
def obtener_evidencias_orden(orden_id):
    """Obtener lista de evidencias de una orden"""
    try:
        orden = OrdenCompra.query.get(orden_id)
        if not orden:
            return jsonify({"error": "Orden no encontrada"}), 404

        evidencias = []
        if orden.evidencia_orden_ruta:
            archivos = orden.evidencia_orden_ruta.split("|")
            for i, archivo in enumerate(archivos):
                evidencias.append(
                    {
                        "id": i,
                        "nombre": archivo,
                        "url": f"/api/compras/evidencia/ver?tipo=orden&archivo={archivo}",
                    }
                )

        return jsonify({"evidencias": evidencias}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@compras_bp.route(
    "/ordenes/<int:orden_id>/evidencias/<int:evidencia_id>", methods=["DELETE"]
)
@jwt_required()
def eliminar_evidencia_orden(orden_id, evidencia_id):
    """Eliminar evidencia de una orden"""
    try:
        orden = OrdenCompra.query.get(orden_id)
        if not orden:
            return jsonify({"error": "Orden no encontrada"}), 404

        if not orden.evidencia_orden_ruta:
            return jsonify({"error": "No hay evidencias"}), 404

        archivos = orden.evidencia_orden_ruta.split("|")
        if evidencia_id >= len(archivos):
            return jsonify({"error": "Evidencia no encontrada"}), 404

        # Eliminar archivo físico
        archivo_eliminar = archivos[evidencia_id]
        filepath = os.path.join(UPLOAD_FOLDER_ORDENES, archivo_eliminar)
        if os.path.exists(filepath):
            os.remove(filepath)

        # Actualizar registro
        archivos.pop(evidencia_id)
        orden.evidencia_orden_ruta = "|".join(archivos) if archivos else None

        db.session.commit()

        return jsonify({"message": "Evidencia eliminada"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


# ============================================================================
# EVIDENCIAS - FACTURAS
# ============================================================================


@compras_bp.route("/facturas/<int:factura_id>/evidencias", methods=["POST"])
@jwt_required()
def subir_evidencia_factura(factura_id):
    """Subir evidencia a una factura"""
    try:
        factura = Factura.query.get(factura_id)
        if not factura:
            return jsonify({"error": "Factura no encontrada"}), 404

        if "archivo" not in request.files:
            return jsonify({"error": "No se encontró archivo"}), 400

        archivo = request.files["archivo"]
        if archivo.filename == "":
            return jsonify({"error": "Nombre de archivo vacío"}), 400

        if not allowed_file(archivo.filename):
            return jsonify({"error": "Tipo de archivo no permitido"}), 400

        # Crear directorio si no existe
        os.makedirs(UPLOAD_FOLDER_FACTURAS, exist_ok=True)

        # Guardar archivo con nombre único
        ext = archivo.filename.rsplit(".", 1)[1].lower()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = secure_filename(f"factura_{factura_id}_{timestamp}.{ext}")
        filepath = os.path.join(UPLOAD_FOLDER_FACTURAS, filename)
        archivo.save(filepath)

        # Agregar ruta al campo de evidencias (separado por |)
        if factura.evidencia_factura_ruta:
            factura.evidencia_factura_ruta += f"|{filename}"
        else:
            factura.evidencia_factura_ruta = filename

        db.session.commit()

        return (
            jsonify({"message": "Evidencia subida exitosamente", "archivo": filename}),
            200,
        )

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@compras_bp.route("/facturas/<int:factura_id>/evidencias", methods=["GET"])
@jwt_required()
def obtener_evidencias_factura(factura_id):
    """Obtener lista de evidencias de una factura"""
    try:
        factura = Factura.query.get(factura_id)
        if not factura:
            return jsonify({"error": "Factura no encontrada"}), 404

        evidencias = []
        if factura.evidencia_factura_ruta:
            archivos = factura.evidencia_factura_ruta.split("|")
            for i, archivo in enumerate(archivos):
                evidencias.append(
                    {
                        "id": i,
                        "nombre": archivo,
                        "url": f"/api/compras/evidencia/ver?tipo=factura&archivo={archivo}",
                    }
                )

        return jsonify({"evidencias": evidencias}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@compras_bp.route(
    "/facturas/<int:factura_id>/evidencias/<int:evidencia_id>", methods=["DELETE"]
)
@jwt_required()
def eliminar_evidencia_factura(factura_id, evidencia_id):
    """Eliminar evidencia de una factura"""
    try:
        factura = Factura.query.get(factura_id)
        if not factura:
            return jsonify({"error": "Factura no encontrada"}), 404

        if not factura.evidencia_factura_ruta:
            return jsonify({"error": "No hay evidencias"}), 404

        archivos = factura.evidencia_factura_ruta.split("|")
        if evidencia_id >= len(archivos):
            return jsonify({"error": "Evidencia no encontrada"}), 404

        # Eliminar archivo físico
        archivo_eliminar = archivos[evidencia_id]
        filepath = os.path.join(UPLOAD_FOLDER_FACTURAS, archivo_eliminar)
        if os.path.exists(filepath):
            os.remove(filepath)

        # Actualizar registro
        archivos.pop(evidencia_id)
        factura.evidencia_factura_ruta = "|".join(archivos) if archivos else None

        db.session.commit()

        return jsonify({"message": "Evidencia eliminada"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


# ============================================================================
# VER EVIDENCIA (COMÚN)
# ============================================================================


@compras_bp.route("/evidencia/ver", methods=["GET"])
def ver_evidencia():
    """Ver/descargar archivo de evidencia (sin auth para permitir carga en img src)"""
    try:
        tipo = request.args.get("tipo")
        archivo = request.args.get("archivo")

        if not tipo or not archivo:
            return jsonify({"error": "Parámetros incompletos"}), 400

        # Determinar directorio
        if tipo == "orden":
            folder = UPLOAD_FOLDER_ORDENES
        elif tipo == "factura":
            folder = UPLOAD_FOLDER_FACTURAS
        else:
            return jsonify({"error": "Tipo inválido"}), 400

        filepath = os.path.join(folder, secure_filename(archivo))

        if not os.path.exists(filepath):
            return jsonify({"error": "Archivo no encontrado"}), 404

        return send_file(filepath)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================================
# AUTOMATIZACIÓN DE WORKFLOWS
# ============================================================================


@compras_bp.route("/automatizacion/requisiciones-pendientes-oc", methods=["GET"])
@jwt_required()
def get_requisiciones_para_oc():
    """
    OPCIÓN C: Obtener requisiciones aprobadas que pueden convertirse a OC automáticamente
    GET /api/compras/automatizacion/requisiciones-pendientes-oc
    """
    try:
        from src.services.automatizacion_service import AutomatizacionService

        requisiciones = AutomatizacionService.obtener_requisiciones_para_autocrear_oc()

        return (
            jsonify(
                {
                    "success": True,
                    "cantidad": len(requisiciones),
                    "requisiciones": requisiciones,
                }
            ),
            200,
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@compras_bp.route("/automatizacion/crear-oc-desde-requisicion", methods=["POST"])
@jwt_required()
def autocrear_oc_desde_requisicion():
    """
    OPCIÓN C: Crear OC automáticamente desde una Requisición aprobada
    POST /api/compras/automatizacion/crear-oc-desde-requisicion

    Body:
    {
        "requisicion_id": 5,
        "proveedor_id": 1,  # Opcional - si no se especifica, se asigna automáticamente
    }
    """
    try:
        from src.services.automatizacion_service import AutomatizacionService

        data = request.get_json()
        usuario_id = int(get_jwt_identity())

        if not data or "requisicion_id" not in data:
            return jsonify({"error": "requisicion_id es requerido"}), 400

        resultado = AutomatizacionService.crear_oc_desde_requisicion(
            requisicion_id=data["requisicion_id"],
            proveedor_id=data.get("proveedor_id"),
            usuario_id=usuario_id,
        )

        status_code = 201 if resultado["success"] else 400
        return jsonify(resultado), status_code

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================================
# BÚSQUEDA AVANZADA - OPCIÓN C
# ============================================================================


@compras_bp.route("/busqueda/ordenes", methods=["GET"])
@jwt_required()
def busqueda_ordenes_compra():
    """
    OPCIÓN C: Búsqueda avanzada de órdenes de compra
    GET /api/compras/busqueda/ordenes?texto=OC-001&estado=Pendiente&proveedor_id=1&pagina=1

    Query params:
    - texto: Buscar en número OC o descripción
    - fecha_inicio: YYYY-MM-DD
    - fecha_fin: YYYY-MM-DD
    - estado: 'Pendiente', 'Aprobada', 'Entregada'
    - proveedor_id: ID del proveedor
    - usuario_id: ID del usuario que creó
    - monto_minimo: Monto mínimo total
    - monto_maximo: Monto máximo total
    - pagina: Número de página (default 1)
    - por_pagina: Registros por página (default 20)
    """
    try:
        from src.services.buscador_avanzado_service import BuscadorAvanzadoService

        # Obtener parámetros
        texto = request.args.get("texto")
        fecha_inicio = request.args.get("fecha_inicio")
        fecha_fin = request.args.get("fecha_fin")
        estado = request.args.get("estado")
        proveedor_id = request.args.get("proveedor_id", type=int)
        usuario_id = request.args.get("usuario_id", type=int)
        monto_minimo = request.args.get("monto_minimo", type=float)
        monto_maximo = request.args.get("monto_maximo", type=float)
        pagina = request.args.get("pagina", 1, type=int)
        por_pagina = request.args.get("por_pagina", 20, type=int)

        resultado = BuscadorAvanzadoService.buscar_ordenes_compra(
            texto_busqueda=texto,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            estado=estado,
            proveedor_id=proveedor_id,
            usuario_id=usuario_id,
            monto_minimo=monto_minimo,
            monto_maximo=monto_maximo,
            pagina=pagina,
            por_pagina=por_pagina,
        )

        return jsonify(resultado), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@compras_bp.route("/busqueda/proveedores", methods=["GET"])
@jwt_required()
def busqueda_proveedores():
    """
    OPCIÓN C: Búsqueda avanzada de proveedores
    GET /api/compras/busqueda/proveedores?texto=ACME&ciudad=Santiago&pagina=1

    Query params:
    - texto: Buscar en nombre, RUT o contacto
    - ciudad: Ciudad del proveedor
    - pais: País del proveedor
    - evaluacion_minima: Evaluación mínima (0-5)
    - activos_solo: true/false (default true)
    - pagina: Número de página (default 1)
    - por_pagina: Registros por página (default 20)
    """
    try:
        from src.services.buscador_avanzado_service import BuscadorAvanzadoService

        texto = request.args.get("texto")
        ciudad = request.args.get("ciudad")
        pais = request.args.get("pais")
        evaluacion_minima = request.args.get("evaluacion_minima", type=float)
        activos_solo = request.args.get("activos_solo", "true").lower() == "true"
        pagina = request.args.get("pagina", 1, type=int)
        por_pagina = request.args.get("por_pagina", 20, type=int)

        resultado = BuscadorAvanzadoService.buscar_proveedores(
            texto_busqueda=texto,
            ciudad=ciudad,
            pais=pais,
            evaluacion_minima=evaluacion_minima,
            activos_solo=activos_solo,
            pagina=pagina,
            por_pagina=por_pagina,
        )

        return jsonify(resultado), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@compras_bp.route("/busqueda/facturas", methods=["GET"])
@jwt_required()
def busqueda_facturas():
    """
    OPCIÓN C: Búsqueda avanzada de facturas
    GET /api/compras/busqueda/facturas?texto=FAC-001&estado=Pendiente&proveedor_id=1

    Query params:
    - texto: Buscar en número factura
    - fecha_inicio: YYYY-MM-DD
    - fecha_fin: YYYY-MM-DD
    - estado: 'Pendiente', 'Pagada', 'Cancelada'
    - proveedor_id: ID del proveedor
    - monto_minimo: Monto mínimo
    - monto_maximo: Monto máximo
    - pagina: Número de página (default 1)
    - por_pagina: Registros por página (default 20)
    """
    try:
        from src.services.buscador_avanzado_service import BuscadorAvanzadoService

        texto = request.args.get("texto")
        fecha_inicio = request.args.get("fecha_inicio")
        fecha_fin = request.args.get("fecha_fin")
        estado = request.args.get("estado")
        proveedor_id = request.args.get("proveedor_id", type=int)
        monto_minimo = request.args.get("monto_minimo", type=float)
        monto_maximo = request.args.get("monto_maximo", type=float)
        pagina = request.args.get("pagina", 1, type=int)
        por_pagina = request.args.get("por_pagina", 20, type=int)

        resultado = BuscadorAvanzadoService.buscar_facturas(
            texto_busqueda=texto,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            estado=estado,
            proveedor_id=proveedor_id,
            monto_minimo=monto_minimo,
            monto_maximo=monto_maximo,
            pagina=pagina,
            por_pagina=por_pagina,
        )

        return jsonify(resultado), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@compras_bp.route("/busqueda/opciones-filtro", methods=["GET"])
@jwt_required()
def obtener_opciones_filtro():
    """
    OPCIÓN C: Obtener todas las opciones disponibles para los filtros
    GET /api/compras/busqueda/opciones-filtro

    Retorna: estados, urgencias, proveedores, categorías disponibles
    """
    try:
        from src.services.buscador_avanzado_service import BuscadorAvanzadoService

        opciones = BuscadorAvanzadoService.obtener_opciones_filtro()
        return jsonify(opciones), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================================
# EXPORTACIÓN A EXCEL
# ============================================================================


@compras_bp.route("/exportar/ordenes", methods=["GET"])
@jwt_required()
def exportar_ordenes_excel():
    """
    TAREA 3: Exportar órdenes de compra a Excel
    GET /api/compras/exportar/ordenes

    Parámetros opcionales:
    - estado: Filtrar por estado
    - proveedor_id: Filtrar por proveedor
    - fecha_inicio: YYYY-MM-DD
    - fecha_fin: YYYY-MM-DD

    Retorna: Archivo Excel descargable
    """
    try:
        from src.services.excel_export_service import ExcelExportService

        # Obtener filtros
        estado = request.args.get("estado")
        proveedor_id = request.args.get("proveedor_id", type=int)
        fecha_inicio = request.args.get("fecha_inicio")
        fecha_fin = request.args.get("fecha_fin")

        filtros = {}
        if estado:
            filtros["estado"] = estado
        if proveedor_id:
            filtros["proveedor_id"] = proveedor_id
        if fecha_inicio:
            filtros["fecha_inicio"] = fecha_inicio
        if fecha_fin:
            filtros["fecha_fin"] = fecha_fin

        # Generar Excel
        archivo = ExcelExportService.exportar_ordenes_compra(
            filtros if filtros else None
        )

        if not archivo:
            return jsonify({"error": "No se pudo generar el archivo Excel"}), 500

        # Nombre del archivo
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_archivo = f"ordenes_compra_{timestamp}.xlsx"

        return send_file(
            archivo,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            as_attachment=True,
            download_name=nombre_archivo,
        )

    except Exception as e:
        import logging

        logging.error(f"Error exportando órdenes: {str(e)}")
        return jsonify({"error": str(e)}), 500


# ============================================================================
# OPERACIONES EN LOTE - TAREA 4
# ============================================================================


@compras_bp.route("/bulk/cambiar-estado", methods=["POST"])
@jwt_required()
def bulk_cambiar_estado_ordenes():
    """
    TAREA 4: Cambiar estado de múltiples órdenes de compra en lote
    POST /api/compras/bulk/cambiar-estado

    Body JSON:
    {
        "ids": [1, 2, 3],
        "nuevo_estado": "Aprobada",
        "observaciones": "Aprobadas en lote" (opcional)
    }

    Retorna:
    {
        "exito": true,
        "mensaje": "Se actualizaron 3 de 3 órdenes",
        "procesadas": 3,
        "errores": 0,
        "detalles": [
            {"id": 1, "numero": "OC-001", "estado_anterior": "Pendiente", "estado_nuevo": "Aprobada", "exito": true},
            ...
        ]
    }
    """
    try:
        from src.services.bulk_operations_service import BulkOperationsService

        # Obtener datos
        data = request.get_json() or {}
        ids_ordenes = data.get("ids", [])
        nuevo_estado = data.get("nuevo_estado")
        observaciones = data.get("observaciones")
        usuario_id = get_jwt_identity()

        if not ids_ordenes:
            return jsonify({"error": "Falta el parámetro 'ids'"}), 400

        if not nuevo_estado:
            return jsonify({"error": "Falta el parámetro 'nuevo_estado'"}), 400

        if not isinstance(ids_ordenes, list):
            return jsonify({"error": "'ids' debe ser un array"}), 400

        # Ejecutar cambio en lote
        resultado = BulkOperationsService.cambiar_estado_ordenes_compra(
            ids_ordenes=ids_ordenes,
            nuevo_estado=nuevo_estado,
            usuario_id=usuario_id,
            observaciones=observaciones,
        )

        status_code = 200 if resultado["exito"] else 400
        return jsonify(resultado), status_code

    except Exception as e:
        import logging

        logging.error(f"Error en cambio de estado de órdenes: {str(e)}")
        return jsonify({"error": str(e)}), 500
