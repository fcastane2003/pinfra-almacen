"""

API Routes para Módulo de Requisiciones

"""

from flask import Blueprint, request, jsonify, send_file, current_app

from flask_jwt_extended import jwt_required, get_jwt_identity

from datetime import datetime

from io import BytesIO

from reportlab.lib.pagesizes import letter, A4

from reportlab.lib import colors

from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

from reportlab.lib.units import inch

from reportlab.pdfbase import pdfmetrics

from reportlab.pdfbase.ttfonts import TTFont

from reportlab.platypus import (
    SimpleDocTemplate,
    Table,
    TableStyle,
    Paragraph,
    Spacer,
    PageBreak,
    Image,
)

from reportlab.pdfgen.canvas import Canvas

from reportlab.lib.utils import ImageReader

from openpyxl import Workbook

from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

from src.models import db, Requisicion

from src.models.requisiciones import Requisicion, RequisicionDetalle, RequisicionEstado

from src.models.inventario import Producto, Lote, MovimientoInventario

from src.models.usuarios import Usuario

import json

from src.utils.auth_decorators import (
    require_role,
    require_permission,
    require_auth,
    jwt_required_flexible,
)

from sqlalchemy import func

import os


requisiciones_bp = Blueprint("requisiciones", __name__, url_prefix="/api/requisiciones")


# === CONFIGURACIÓN DE ROLES Y PERMISOS ===

# Roles con ACCESO TOTAL (ver/editar/eliminar cualquier requisición)

ROLES_ACCESO_TOTAL = ["Administrador", "Coordinador"]


# Roles que pueden VER y EDITAR todas las requisiciones (pero NO eliminar)

ROLES_VER_EDITAR_TODAS = ["Supervisor de Intendencia", "Almacén"]


# Roles que solo pueden CREAR y ver sus propias requisiciones

ROLES_SOLO_CREAR = ["Auxiliar de Intendencia", "Mantenimiento"]


# Roles que pueden APROBAR/AUTORIZAR requisiciones

ROLES_APROBAR = ["Administrador", "Coordinador"]


# Roles que pueden VALIDAR requisiciones

ROLES_VALIDAR = ["Administrador", "Coordinador", "Supervisor de Intendencia"]


# Roles que pueden ENTREGAR productos

ROLES_ENTREGAR = ["Administrador", "Coordinador", "Almacén"]


# Combinación: roles que pueden ver todas las requisiciones

ROLES_VER_TODAS = ROLES_ACCESO_TOTAL + ROLES_VER_EDITAR_TODAS


# === FLUJO DE ESTADOS ===

# 1. Pendiente    -> Usuario crea la solicitud

# 2. Validada     -> Supervisor valida la información

# 3. Aprobada     -> Coordinador aprueba (o Rechazada)

# 4. Entregada    -> Almacén entrega los productos (descuenta stock)

# 5. Completada   -> Solicitante confirma recepción


@requisiciones_bp.route("/requisiciones", methods=["GET"])
@jwt_required()
def get_requisiciones():
    """Obtener lista de requisiciones - Cada usuario solo ve las propias, excepto roles administrativos"""

    try:

        usuario_id = int(get_jwt_identity())

        usuario = Usuario.query.get(usuario_id)

        if not usuario:

            return jsonify({"error": "Usuario no encontrado"}), 404

        page = request.args.get("page", 1, type=int)

        per_page = request.args.get(
            "per_page", 100, type=int
        )  # Mostrar hasta 100 por página

        incluir_detalles = request.args.get("detalles", "false").lower() == "true"

        query = Requisicion.query

        # Verificar si el usuario tiene rol para ver todas las requisiciones

        rol_usuario = usuario.rol_obj.nombre if usuario.rol_obj else None

        if rol_usuario not in ROLES_VER_TODAS:

            # Usuario normal: solo ve sus propias requisiciones

            query = query.filter(Requisicion.solicitante_id == usuario_id)

        pagination = query.order_by(Requisicion.id.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )

        items = []

        for r in pagination.items:

            try:

                usuario_nombre = r.solicitante.nombre if r.solicitante else "N/A"

            except:

                usuario_nombre = "N/A"

            # Calcular total de requisición

            total_req = 0

            detalles_req = []

            for d in r.detalles:

                cantidad = float(d.cantidad_solicitada or 0)

                # Cargar producto si no está en memoria
                producto = d.producto
                if not producto and d.producto_id:
                    producto = Producto.query.get(d.producto_id)

                # Usar costo unitario del producto como proxy de precio

                precio = float(producto.costo_unitario or 0) if producto else 0

                total_req += cantidad * precio

                if incluir_detalles:

                    detalles_req.append(
                        {
                            "id": d.id,
                            "producto_id": d.producto_id,
                            "cantidad_solicitada": cantidad,
                            "precio_unitario": precio,
                        }
                    )

            item = {
                "id": r.id,
                "folio": r.numero,
                "numero_requisicion": r.numero,
                "estado": r.estado,
                "fecha": (
                    r.fecha_solicitud.strftime("%d/%m/%Y") if r.fecha_solicitud else ""
                ),
                "fecha_solicitud": (
                    r.fecha_solicitud.strftime("%d/%m/%Y") if r.fecha_solicitud else ""
                ),
                "usuario": usuario_nombre,
                "solicitante": usuario_nombre,
                "usuario_id": r.solicitante_id,
                "total": total_req,
                "total_items": len(r.detalles),
            }

            if incluir_detalles:

                item["detalles"] = detalles_req
                item["items"] = detalles_req

            items.append(item)

        return (
            jsonify(
                {
                    "data": items,
                    "total": pagination.total,
                    "pages": pagination.pages,
                    "current_page": page,
                }
            ),
            200,
        )

    except Exception as e:

        import traceback

        traceback.print_exc()

        return jsonify({"error": str(e)}), 500


@requisiciones_bp.route("/requisiciones/<int:id>", methods=["GET"])
@jwt_required()
def get_requisicion(id):
    """Obtener detalle de una requisición - Solo el dueño o roles administrativos"""

    try:

        usuario_id = int(get_jwt_identity())

        usuario = Usuario.query.get(usuario_id)

        if not usuario:

            return jsonify({"error": "Usuario no encontrado"}), 404

        req = Requisicion.query.get(id)

        if not req:

            return jsonify({"error": "Requisición no encontrada"}), 404

        # Verificar permisos: solo el dueño o roles administrativos pueden ver

        rol_usuario = usuario.rol_obj.nombre if usuario.rol_obj else None

        if rol_usuario not in ROLES_VER_TODAS and req.solicitante_id != usuario_id:

            return jsonify({"error": "No tiene permiso para ver esta requisición"}), 403

        detalles = []

        for d in req.detalles:

            producto = d.producto
            if not producto and d.producto_id:
                producto = Producto.query.get(d.producto_id)

            detalles.append(
                {
                    "id": d.id,
                    "producto_id": d.producto_id,
                    "producto": producto.nombre if producto else None,
                    "producto_sku": producto.sku if producto else "",
                    "producto_descripcion": producto.descripcion if producto else "",
                    "stock_disponible": float(producto.stock_actual) if producto else 0,
                    "unidad_medida": (
                        producto.unidad_medida.codigo
                        if producto and producto.unidad_medida
                        else "Un"
                    ),
                    "descripcion": producto.descripcion if producto else None,
                    "cantidad_solicitada": float(d.cantidad_solicitada),
                    "cantidad_entregada": (
                        float(d.cantidad_entregada) if d.cantidad_entregada else 0
                    ),
                }
            )

        return (
            jsonify(
                {
                    "id": req.id,
                    "numero": req.numero,
                    "folio": req.numero,
                    "estado": req.estado,
                    "destino": req.destino or "",
                    "turno_id": req.turno_id,
                    "observaciones": req.observaciones or "",
                    "fecha": (
                        req.fecha_solicitud.strftime("%Y-%m-%d")
                        if req.fecha_solicitud
                        else ""
                    ),
                    "usuario_id": req.solicitante_id,
                    "usuario": req.solicitante.nombre if req.solicitante else None,
                    "detalles": detalles,
                }
            ),
            200,
        )

    except Exception as e:

        return jsonify({"error": str(e)}), 500


@requisiciones_bp.route("/requisiciones", methods=["POST"])
@require_role(
    "Administrador",
    "Coordinador",
    "Almacén",
    "Supervisor de Intendencia",
    "Auxiliar de Intendencia",
    "Mantenimiento",
    "Compras",
)
def create_requisicion():
    """Crear nueva requisición"""

    try:

        usuario_id = int(get_jwt_identity())

        data = request.get_json()

        # Validar que hay detalles

        if not data.get("detalles") or len(data.get("detalles", [])) == 0:

            return (
                jsonify(
                    {"error": "Debe incluir al menos un artículo en la requisición"}
                ),
                400,
            )

        # Generar número de requisición en formato REQ-ddmmaa-NNN
        # El (nnn) es CONSECUTIVO durante TODO el año 2026

        ahora = datetime.now()

        fecha_str = ahora.strftime("%d%m%y")  # ddmmaa

        año_actual = ahora.year

        prefijo = f"REQ-{fecha_str}-"

        # Contar requisiciones de TODO este año para secuencial consecutivo

        requisiciones_año = Requisicion.query.filter(
            Requisicion.numero.like("REQ-%"),
            db.func.strftime("%Y", Requisicion.fecha_solicitud) == str(año_actual),
        ).count()

        numero_secuencial = str(requisiciones_año + 1).zfill(3)

        numero = f"{prefijo}{numero_secuencial}"

        # Calcular semana del año (ISO 8601)

        semana = ahora.isocalendar()[1]

        req = Requisicion(
            numero=numero,
            estado="Pendiente",
            solicitante_id=usuario_id,
            fecha_solicitud=datetime.now(),
            semana=semana,
            destino=data.get("destino", ""),
            area_id=data.get("area_id"),
            turno_id=data.get("turno_id"),
            observaciones=data.get("observaciones", ""),
        )

        db.session.add(req)

        db.session.flush()

        # Agregar detalles

        for detalle in data.get("detalles", []):

            rd = RequisicionDetalle(
                requisicion_id=req.id,
                producto_id=detalle.get("producto_id"),
                cantidad_solicitada=detalle.get("cantidad_solicitada", 1),
            )

            db.session.add(rd)

        db.session.commit()

        return jsonify({"id": req.id, "folio": req.numero}), 201

    except Exception as e:

        db.session.rollback()

        return jsonify({"error": str(e)}), 500


@requisiciones_bp.route("/requisiciones/<int:id>", methods=["PUT"])
@require_role(
    "Administrador",
    "Coordinador",
    "Almacén",
    "Supervisor de Intendencia",
    "Auxiliar de Intendencia",
    "Mantenimiento",
    "Compras",
)
def update_requisicion(id):
    """Actualizar requisición - Solo el dueño o roles administrativos"""

    try:

        usuario_id = int(get_jwt_identity())

        usuario = Usuario.query.get(usuario_id)

        req = Requisicion.query.get(id)

        if not req:

            return jsonify({"error": "Requisición no encontrada"}), 404

        # Verificar permisos según el flujo de roles

        rol_usuario = usuario.rol_obj.nombre if usuario.rol_obj else None

        # Roles con acceso total o ver/editar todas pueden editar cualquiera

        puede_editar_todas = rol_usuario in (
            ROLES_ACCESO_TOTAL + ROLES_VER_EDITAR_TODAS
        )

        # Usuarios operativos solo pueden editar sus propias requisiciones

        if not puede_editar_todas and req.solicitante_id != usuario_id:

            return (
                jsonify({"error": "No tiene permiso para modificar esta requisición"}),
                403,
            )

        data = request.get_json()

        # Actualizar campos básicos

        if "estado" in data:

            req.estado = data["estado"]

        if "destino" in data:

            req.destino = data["destino"]

        if "area_id" in data:

            req.area_id = data["area_id"]

        if "turno_id" in data:

            req.turno_id = data["turno_id"]

        if "observaciones" in data:

            req.observaciones = data["observaciones"]

        # Si viene con detalles, actualizar detalles

        if "detalles" in data:

            # Eliminar detalles anteriores

            RequisicionDetalle.query.filter_by(requisicion_id=id).delete()

            # Agregar nuevos detalles

            for detalle in data.get("detalles", []):

                rd = RequisicionDetalle(
                    requisicion_id=id,
                    producto_id=detalle.get("producto_id"),
                    cantidad_solicitada=detalle.get("cantidad_solicitada", 1),
                )

                db.session.add(rd)

        db.session.commit()

        return jsonify({"mensaje": "Actualizado"}), 200

    except Exception as e:

        db.session.rollback()

        return jsonify({"error": str(e)}), 500


@requisiciones_bp.route("/requisiciones/<int:id>", methods=["DELETE"])
@require_role("Administrador", "Coordinador")
def delete_requisicion(id):
    """Eliminar requisición - Solo Administrador y Coordinador"""

    try:

        from src.models.inventario import MovimientoInventario

        req = Requisicion.query.get(id)

        if not req:

            return jsonify({"error": "Requisición no encontrada"}), 404

        # Solo Administrador y Coordinador pueden eliminar (ya validado por @require_role)

        # Si fue aprobada, restaurar stock antes de eliminar

        if req.estado == "Aprobado":

            for detalle in req.detalles:

                if detalle.producto:

                    producto = detalle.producto

                    cantidad = float(detalle.cantidad_solicitada or 0)

                    # Restaurar stock

                    producto.stock_actual = float(producto.stock_actual or 0) + cantidad

                    # Registrar movimiento de entrada (reversión)

                    movimiento = MovimientoInventario(
                        tipo="ENTRADA",
                        producto_id=detalle.producto_id,
                        cantidad=cantidad,
                        referencia_tipo="requisicion",
                        referencia_id=req.id,
                        usuario_id=req.solicitante_id,
                        observaciones=(f"Reversión REQ {req.numero} (eliminada)"),
                    )

                    db.session.add(movimiento)

        # Eliminar detalles asociados

        RequisicionDetalle.query.filter_by(requisicion_id=id).delete()

        db.session.delete(req)

        db.session.commit()

        return jsonify({"mensaje": "Eliminado"}), 200

    except Exception as e:

        db.session.rollback()

        return jsonify({"error": str(e)}), 500


@requisiciones_bp.route("/requisiciones/<int:id>/validar", methods=["POST"])
@require_role("Administrador", "Coordinador", "Supervisor de Intendencia")
def validar_requisicion(id):
    """Validar requisición - Supervisor verifica la información"""

    try:

        usuario_id = int(get_jwt_identity())

        req = Requisicion.query.get(id)

        if not req:

            return jsonify({"error": "Requisición no encontrada"}), 404

        # Solo se puede validar si está en estado Pendiente

        if req.estado != "Pendiente":

            return (
                jsonify({"error": f"No se puede validar. Estado actual: {req.estado}"}),
                400,
            )

        req.estado = "Validada"

        req.supervisor_id = usuario_id

        # Registrar en historial

        historial = RequisicionEstado(
            requisicion_id=req.id,
            estado_anterior="Pendiente",
            estado_nuevo="Validada",
            usuario_id=usuario_id,
            comentarios="Requisición validada por supervisor",
        )

        db.session.add(historial)

        db.session.commit()

        return jsonify({"mensaje": "Requisición validada correctamente"}), 200

    except Exception as e:

        db.session.rollback()

        return jsonify({"error": str(e)}), 500


@requisiciones_bp.route("/requisiciones/<int:id>/aprobar", methods=["POST"])
@require_role("Administrador", "Coordinador")
def aprobar_requisicion(id):
    """Aprobar requisición - Coordinador autoriza (NO descuenta stock aún)"""

    try:

        usuario_id = int(get_jwt_identity())

        req = Requisicion.query.get(id)

        if not req:

            return jsonify({"error": "Requisición no encontrada"}), 404

        # Solo se puede aprobar si está validada (o pendiente para admin)

        if req.estado not in ["Validada", "Pendiente"]:

            return (
                jsonify({"error": f"No se puede aprobar. Estado actual: {req.estado}"}),
                400,
            )

        estado_anterior = req.estado

        req.estado = "Aprobada"

        req.coordinador_id = usuario_id

        req.fecha_aprobacion = datetime.now()

        # Registrar en historial

        historial = RequisicionEstado(
            requisicion_id=req.id,
            estado_anterior=estado_anterior,
            estado_nuevo="Aprobada",
            usuario_id=usuario_id,
            comentarios="Requisición aprobada por coordinador",
        )

        db.session.add(historial)

        db.session.commit()

        return jsonify({"mensaje": "Requisición aprobada correctamente"}), 200

    except Exception as e:

        db.session.rollback()

        return jsonify({"error": str(e)}), 500


@requisiciones_bp.route("/requisiciones/<int:id>/entregar", methods=["POST"])
@require_role("Administrador", "Coordinador", "Almacén")
def entregar_requisicion(id):
    """Entregar productos - Almacén entrega y descuenta stock"""

    try:

        from src.models.inventario import MovimientoInventario

        usuario_id = int(get_jwt_identity())

        data = request.get_json() or {}

        req = Requisicion.query.get(id)

        if not req:

            return jsonify({"error": "Requisición no encontrada"}), 404

        # Solo se puede entregar si está aprobada

        if req.estado != "Aprobada":

            return (
                jsonify(
                    {
                        "error": f"No se puede entregar. Estado actual: {req.estado}. Debe estar Aprobada."
                    }
                ),
                400,
            )

        # Descontar stock de cada artículo

        for detalle in req.detalles:

            # ⭐ CARGAR PRODUCTO EXPLÍCITAMENTE SI NO ESTÁ CARGADO
            producto = detalle.producto
            if not producto:
                producto = Producto.query.get(detalle.producto_id)

            if producto:

                cantidad = float(detalle.cantidad_solicitada or 0)

                # Validar stock suficiente

                stock_actual = float(producto.stock_actual or 0)

                if stock_actual < cantidad:

                    db.session.rollback()

                    return (
                        jsonify(
                            {
                                "error": f"Stock insuficiente para {producto.nombre}. Disponible: {stock_actual}"
                            }
                        ),
                        400,
                    )

                # Descontar stock

                producto.stock_actual = stock_actual - cantidad

                detalle.cantidad_entregada = cantidad

                # Registrar movimiento de salida general

                movimiento = MovimientoInventario(
                    tipo="SALIDA",
                    producto_id=detalle.producto_id,
                    cantidad=cantidad,
                    referencia_tipo="requisicion",
                    referencia_id=req.id,
                    usuario_id=usuario_id,
                    observaciones=f"Entrega por Requisición {req.numero}",
                )

                db.session.add(movimiento)

                # Registrar movimientos POR LOTE y actualizar fecha_salida

                if detalle.lotes_utilizados:
                    try:
                        lotes_data = json.loads(detalle.lotes_utilizados)
                        for lote_info in lotes_data:
                            lote_id = lote_info.get("lote_id")
                            lote_cantidad = float(lote_info.get("cantidad", 0))

                            if lote_id:
                                lote = Lote.query.get(lote_id)
                                if lote:
                                    # Registrar movimiento específico por lote
                                    movimiento_lote = MovimientoInventario(
                                        tipo="SALIDA",
                                        producto_id=detalle.producto_id,
                                        lote_id=lote_id,
                                        cantidad=lote_cantidad,
                                        costo_unitario=lote.costo_unitario,
                                        referencia_tipo="requisicion",
                                        referencia_id=req.id,
                                        usuario_id=usuario_id,
                                        usuario_recepcion_id=usuario_id,
                                        observaciones=f"Salida PEPS - Lote {lote.codigo_lote}",
                                    )
                                    db.session.add(movimiento_lote)

                                    # CRÍTICO: Decrementar cantidad_disponible del lote
                                    lote.cantidad_disponible = max(
                                        0,
                                        float(lote.cantidad_disponible) - lote_cantidad,
                                    )

                                    # Actualizar fecha_salida en el lote
                                    if lote.cantidad_disponible <= 0:
                                        # Lote se consumió completamente
                                        lote.fecha_salida = datetime.now()
                                        lote.ubicacion_salida = (
                                            f"Requisición {req.numero}"
                                        )

                                        # Agregar timestamp de entrega a lotes_utilizados
                                        lote_info["entregado_en"] = (
                                            datetime.now().isoformat()
                                        )

                        # Actualizar lotes_utilizados con timestamp de entrega
                        detalle.lotes_utilizados = json.dumps(lotes_data)
                    except json.JSONDecodeError:
                        # Si hay error parsing JSON, continuar sin problema
                        pass

        req.estado = "Entregada"

        req.almacen_id = usuario_id

        req.fecha_entrega = datetime.now()

        # Registrar en historial

        historial = RequisicionEstado(
            requisicion_id=req.id,
            estado_anterior="Aprobada",
            estado_nuevo="Entregada",
            usuario_id=usuario_id,
            comentarios=data.get("observaciones", "Productos entregados por almacén"),
        )

        db.session.add(historial)

        db.session.commit()

        # ⭐ INTEGRACIÓN FIFO: Procesar consumo de lotes según FIFO
        try:
            from src.services.servicio_fifo import ServicioFIFO

            resultado_fifo = ServicioFIFO.procesar_consumo_fifo(req.id)
            if not resultado_fifo.get("exito", False):
                current_app.logger.warning(
                    f"Advertencia FIFO para requisición {req.numero}: "
                    f"{resultado_fifo.get('mensaje', 'Error desconocido')}"
                )
        except Exception as e:
            current_app.logger.error(
                f"Error procesando FIFO para requisición {req.numero}: {e}"
            )

        return jsonify({"mensaje": "Productos entregados y stock actualizado"}), 200

    except Exception as e:

        db.session.rollback()

        return jsonify({"error": str(e)}), 500


@requisiciones_bp.route("/requisiciones/<int:id>/recibir", methods=["POST"])
@jwt_required()
def recibir_requisicion(id):
    """Confirmar recepción - Solicitante confirma que recibió los productos"""

    try:

        usuario_id = int(get_jwt_identity())

        usuario = Usuario.query.get(usuario_id)

        data = request.get_json() or {}

        req = Requisicion.query.get(id)

        if not req:

            return jsonify({"error": "Requisición no encontrada"}), 404

        # Solo se puede recibir si está entregada

        if req.estado != "Entregada":

            return (
                jsonify(
                    {
                        "error": f"No se puede confirmar recepción. Estado actual: {req.estado}"
                    }
                ),
                400,
            )

        # Solo el solicitante o roles admin pueden confirmar recepción

        rol_usuario = usuario.rol_obj.nombre if usuario.rol_obj else None

        if req.solicitante_id != usuario_id and rol_usuario not in ROLES_ACCESO_TOTAL:

            return (
                jsonify({"error": "Solo el solicitante puede confirmar la recepción"}),
                403,
            )

        req.estado = "Recibida"

        # Registrar en historial

        historial = RequisicionEstado(
            requisicion_id=req.id,
            estado_anterior="Entregada",
            estado_nuevo="Recibida",
            usuario_id=usuario_id,
            comentarios=data.get(
                "observaciones", "Recepción confirmada por solicitante"
            ),
        )

        db.session.add(historial)

        # Actualizar los movimientos de SALIDA para registrar quién recibió
        from src.models.inventario import MovimientoInventario

        movimientos = MovimientoInventario.query.filter_by(
            referencia_tipo="requisicion", referencia_id=req.id, tipo="SALIDA"
        ).all()

        for movimiento in movimientos:
            movimiento.usuario_recepcion_id = usuario_id
            movimiento.fecha_recepcion = datetime.now()

        db.session.commit()

        return (
            jsonify({"mensaje": "Recepción confirmada. Requisición recibida."}),
            200,
        )

    except Exception as e:

        db.session.rollback()

        return jsonify({"error": str(e)}), 500


@requisiciones_bp.route("/requisiciones/<int:id>/rechazar", methods=["POST"])
@require_role("Administrador", "Coordinador")
def rechazar_requisicion(id):
    """Rechazar requisición - Solo Administrador y Coordinador pueden rechazar"""

    try:

        from src.models.inventario import MovimientoInventario

        usuario_id = int(get_jwt_identity())

        data = request.get_json() or {}

        req = Requisicion.query.get(id)

        if not req:

            return jsonify({"error": "Requisición no encontrada"}), 404

        estado_anterior = req.estado

        # Si fue entregada, restaurar stock

        if req.estado == "Entregada":

            for detalle in req.detalles:

                if detalle.producto:

                    producto = detalle.producto

                    cantidad = float(detalle.cantidad_entregada or 0)

                    # Restaurar stock

                    producto.stock_actual = float(producto.stock_actual or 0) + cantidad

                    # Registrar movimiento de entrada (reversa)

                    movimiento = MovimientoInventario(
                        tipo="ENTRADA",
                        producto_id=detalle.producto_id,
                        cantidad=cantidad,
                        referencia_tipo="requisicion",
                        referencia_id=req.id,
                        usuario_id=usuario_id,
                        observaciones=f"Reversión REQ {req.numero} (rechazada)",
                    )

                    db.session.add(movimiento)

        req.estado = "Rechazada"

        req.razon_rechazo = data.get("razon", "")

        # Registrar en historial

        historial = RequisicionEstado(
            requisicion_id=req.id,
            estado_anterior=estado_anterior,
            estado_nuevo="Rechazada",
            usuario_id=usuario_id,
            comentarios=data.get("razon", "Requisición rechazada"),
        )

        db.session.add(historial)

        db.session.commit()

        return jsonify({"mensaje": "Requisición rechazada"}), 200

    except Exception as e:

        db.session.rollback()

        return jsonify({"error": str(e)}), 500


@requisiciones_bp.route("/estadisticas", methods=["GET"])
@jwt_required()
def get_estadisticas():
    """Obtener estadísticas de requisiciones"""

    try:

        total = Requisicion.query.count()

        pendientes = Requisicion.query.filter(
            Requisicion.estado.in_(["Pendiente", "Borrador"])
        ).count()

        aprobadas = Requisicion.query.filter(
            Requisicion.estado.in_(["Aprobada", "Validada"])
        ).count()

        rechazadas = Requisicion.query.filter_by(estado="Rechazada").count()

        return (
            jsonify(
                {
                    "total": total,
                    "pendientes": pendientes,
                    "aprobadas": aprobadas,
                    "rechazadas": rechazadas,
                }
            ),
            200,
        )

    except Exception as e:

        return jsonify({"error": str(e)}), 500


@requisiciones_bp.route("/requisiciones/<int:id>/exportar-pdf", methods=["GET"])
@jwt_required_flexible()
def exportar_pdf_requisicion(id):
    """Exportar requisición a PDF con diseño premium corporativo"""

    try:

        req = Requisicion.query.get(id)

        if not req:

            return jsonify({"error": "Requisición no encontrada"}), 404

        from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

        from reportlab.pdfgen.canvas import Canvas

        from reportlab.lib.utils import ImageReader

        from reportlab.lib import colors as rl_colors

        import os

        pdf_buffer = BytesIO()

        pagesize = letter

        width, height = pagesize

        c = Canvas(pdf_buffer, pagesize=pagesize)

        # Colores corporativos premium

        DARK_BLUE = colors.HexColor("#1a3a52")

        ACCENT_BLUE = colors.HexColor("#2980b9")

        LIGHT_BLUE = colors.HexColor("#ecf0f1")

        GOLD = colors.HexColor("#d4a574")

        TEXT_DARK = colors.HexColor("#2c3e50")

        margin = 0.5 * inch

        # ===== ENCABEZADO PREMIUM =====

        # Fondo degradado simulado con rectángulos

        c.setFillColor(DARK_BLUE)

        c.rect(0, height - 1.2 * inch, width, 1.2 * inch, fill=1, stroke=0)

        # Línea decorativa dorada

        c.setStrokeColor(GOLD)

        c.setLineWidth(3)

        c.line(margin, height - 1.25 * inch, width - margin, height - 1.25 * inch)

        # Logo

        try:

            logo_path = "static/images/logo.png"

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

        # Título principal

        c.setFont("Helvetica-Bold", 24)

        c.setFillColor(colors.white)

        c.drawString(
            margin + 1.0 * inch, height - 0.65 * inch, "SOLICITUD DE REQUISICIÓN"
        )

        # Folio en esquina superior derecha

        c.setFont("Helvetica-Bold", 14)

        c.setFillColor(LIGHT_BLUE)

        c.drawRightString(width - margin, height - 0.55 * inch, req.numero)

        # Subrayar el folio

        folio_text_width = c.stringWidth(req.numero, "Helvetica-Bold", 14)

        c.line(
            width - margin - folio_text_width,
            height - 0.60 * inch,
            width - margin,
            height - 0.60 * inch,
        )

        # ===== SECCIÓN 1: INFORMACIÓN DEL SOLICITANTE =====

        y_pos = height - 1.5 * inch

        # Etiqueta de sección con fondo

        c.setFillColor(ACCENT_BLUE)

        section_width = width - 2 * margin

        c.rect(
            margin, y_pos - 0.25 * inch, section_width, 0.25 * inch, fill=1, stroke=0
        )

        c.setFont("Helvetica-Bold", 11)

        c.setFillColor(colors.white)

        c.drawCentredString(
            width / 2, y_pos - 0.18 * inch, "INFORMACIÓN DEL SOLICITANTE"
        )

        # Línea decorativa

        c.setStrokeColor(GOLD)

        c.setLineWidth(1.5)

        c.line(margin, y_pos - 0.3 * inch, width - margin, y_pos - 0.3 * inch)

        y_pos -= 0.5 * inch

        c.setFont("Helvetica", 9.5)

        c.setFillColor(TEXT_DARK)

        # Turno mapping

        turno_nombre = req.turno.nombre if req.turno else "-"

        if turno_nombre == "Mañana":

            turno_nombre = "Matutino"

        elif turno_nombre == "Tarde":

            turno_nombre = "Vespertino"

        elif turno_nombre == "Noche":

            turno_nombre = "Nocturno"

        semana = req.semana if req.semana else "-"

        destino = req.destino if req.destino else "-"

        solicitante = req.solicitante.nombre if req.solicitante else "-"

        fecha = req.fecha_solicitud.strftime("%d/%m/%Y") if req.fecha_solicitud else "-"

        # Datos en dos columnas

        col1_x = margin + 0.15 * inch

        col2_x = width / 2

        # Fila 1

        c.drawString(col1_x, y_pos, "Solicitante:")

        c.setFont("Helvetica-Bold", 9.5)

        c.drawString(col1_x + 1.3 * inch, y_pos, solicitante)

        c.setFont("Helvetica", 9.5)

        c.drawString(col2_x, y_pos, "Semana:")

        c.setFont("Helvetica-Bold", 9.5)

        c.drawString(col2_x + 0.8 * inch, y_pos, str(semana))

        # Fila 2

        y_pos -= 0.25 * inch

        c.setFont("Helvetica", 9.5)

        c.drawString(col1_x, y_pos, "Área:")

        c.setFont("Helvetica-Bold", 9.5)

        c.drawString(col1_x + 1.3 * inch, y_pos, "SERVICIOS GENERALES")

        c.setFont("Helvetica", 9.5)

        c.drawString(col2_x, y_pos, "Fecha:")

        c.setFont("Helvetica-Bold", 9.5)

        c.drawString(col2_x + 0.8 * inch, y_pos, fecha)

        # Fila 3

        y_pos -= 0.25 * inch

        c.setFont("Helvetica", 9.5)

        c.drawString(col1_x, y_pos, "Turno:")

        c.setFont("Helvetica-Bold", 9.5)

        c.drawString(col1_x + 1.3 * inch, y_pos, turno_nombre)

        c.setFont("Helvetica", 9.5)

        c.drawString(col2_x, y_pos, "Destino:")

        c.setFont("Helvetica-Bold", 9.5)

        c.drawString(col2_x + 0.8 * inch, y_pos, destino)

        # ===== SECCIÓN 2: PRODUCTOS SOLICITADOS =====

        y_pos -= 0.5 * inch

        # Etiqueta de sección

        c.setFillColor(ACCENT_BLUE)

        c.rect(
            margin, y_pos - 0.25 * inch, section_width, 0.25 * inch, fill=1, stroke=0
        )

        c.setFont("Helvetica-Bold", 11)

        c.setFillColor(colors.white)

        c.drawCentredString(width / 2, y_pos - 0.18 * inch, "PRODUCTOS SOLICITADOS")

        # Línea decorativa

        c.setStrokeColor(GOLD)

        c.setLineWidth(1.5)

        c.line(margin, y_pos - 0.3 * inch, width - margin, y_pos - 0.3 * inch)

        y_pos -= 0.4 * inch

        # Encabezados de tabla

        c.setFillColor(DARK_BLUE)

        c.rect(
            margin + 0.15 * inch,
            y_pos - 0.22 * inch,
            width - 2 * (margin + 0.15 * inch),
            0.22 * inch,
            fill=1,
            stroke=0,
        )

        c.setFont("Helvetica-Bold", 9)

        c.setFillColor(colors.white)

        col_positions = [
            (margin + 0.25 * inch, "Código"),
            (margin + 1.0 * inch, "Producto"),
            (margin + 2.2 * inch, "Descripción"),
            (margin + 4.3 * inch, "Unidad"),
            (margin + 5.1 * inch, "Cantidad"),
        ]

        for x_pos, header_text in col_positions:

            c.drawString(x_pos, y_pos - 0.15 * inch, header_text)

        # Datos de productos

        y_pos -= 0.3 * inch

        c.setFont("Helvetica", 8.5)

        c.setFillColor(TEXT_DARK)

        row_height = 0.22 * inch

        row_number = 1  # Iniciamos numeración desde el primer producto

        for idx, detalle in enumerate(req.detalles):

            # Fondo alternado con colores suaves

            if idx % 2 == 0:

                c.setFillColor(LIGHT_BLUE)

            else:

                c.setFillColor(colors.white)

            c.rect(
                margin + 0.15 * inch,
                y_pos - row_height,
                width - 2 * (margin + 0.15 * inch),
                row_height,
                fill=1,
                stroke=0,
            )

            # Línea separadora sutil

            c.setStrokeColor(colors.HexColor("#d5dbdb"))

            c.setLineWidth(0.5)

            c.line(
                margin + 0.15 * inch,
                y_pos - row_height,
                width - margin - 0.15 * inch,
                y_pos - row_height,
            )

            c.setFillColor(TEXT_DARK)

            # Número de fila

            c.setFont("Helvetica", 7)

            c.setFillColor(colors.HexColor("#7f8c8d"))

            c.drawString(
                margin + 0.18 * inch, y_pos - row_height + 0.08 * inch, str(row_number)
            )

            c.setFillColor(TEXT_DARK)

            # Código

            if detalle.producto:

                codigo = f"PROD-{str(detalle.producto.id).zfill(3)}"

            else:

                codigo = "-"

            c.setFont("Helvetica", 8.5)

            c.drawString(margin + 0.25 * inch, y_pos - 0.16 * inch, codigo)

            # Producto (truncado si es largo)

            producto = (detalle.producto.nombre if detalle.producto else "-")[:22]

            c.drawString(margin + 1.0 * inch, y_pos - 0.16 * inch, producto)

            # Descripción

            desc = (detalle.producto.descripcion if detalle.producto else "-" or "-")[
                :28
            ]

            c.drawString(margin + 2.2 * inch, y_pos - 0.16 * inch, desc)

            # Unidad

            unidad = "-"

            if detalle.producto and detalle.producto.unidad_medida:

                unidad = detalle.producto.unidad_medida.nombre

            c.drawString(margin + 4.3 * inch, y_pos - 0.16 * inch, unidad)

            # Cantidad

            cantidad = (
                f"{float(detalle.cantidad_solicitada):.0f}"
                if detalle.cantidad_solicitada
                else "0"
            )

            c.drawRightString(margin + 5.4 * inch, y_pos - 0.16 * inch, cantidad)

            row_number += 1

            y_pos -= row_height

        # Agregar filas numeradas en blanco hasta completar 20 filas totales

        remaining_rows = max(0, 20 - len(req.detalles))

        for blank_row in range(remaining_rows):

            # Fondo alternado

            if blank_row % 2 == 0:

                c.setFillColor(LIGHT_BLUE)

            else:

                c.setFillColor(colors.white)

            c.rect(
                margin + 0.15 * inch,
                y_pos - row_height,
                width - 2 * (margin + 0.15 * inch),
                row_height,
                fill=1,
                stroke=0,
            )

            # Línea separadora sutil

            c.setStrokeColor(colors.HexColor("#d5dbdb"))

            c.setLineWidth(0.5)

            c.line(
                margin + 0.15 * inch,
                y_pos - row_height,
                width - margin - 0.15 * inch,
                y_pos - row_height,
            )

            # Número de fila

            c.setFillColor(colors.HexColor("#7f8c8d"))

            c.setFont("Helvetica", 7)

            c.drawString(
                margin + 0.18 * inch, y_pos - row_height + 0.08 * inch, str(row_number)
            )

            row_number += 1

            y_pos -= row_height

        # Línea de cierre de tabla

        c.setStrokeColor(DARK_BLUE)

        c.setLineWidth(1.5)

        c.line(margin + 0.15 * inch, y_pos, width - margin - 0.15 * inch, y_pos)

        # ===== SECCIÓN 3: OBSERVACIONES (SIEMPRE MOSTRAR CON 6 FILAS) =====

        y_pos -= 0.35 * inch

        c.setFillColor(ACCENT_BLUE)

        obs_header_width = width - 2 * margin

        c.rect(
            margin, y_pos - 0.25 * inch, obs_header_width, 0.25 * inch, fill=1, stroke=0
        )

        c.setFont("Helvetica-Bold", 11)

        c.setFillColor(colors.white)

        c.drawCentredString(
            margin + obs_header_width / 2, y_pos - 0.18 * inch, "OBSERVACIONES"
        )

        c.setStrokeColor(GOLD)

        c.setLineWidth(1.5)

        c.line(margin, y_pos - 0.3 * inch, width - margin, y_pos - 0.3 * inch)

        y_pos -= 0.3 * inch

        c.setFont("Helvetica", 8.5)

        c.setFillColor(TEXT_DARK)

        obs_row_height = 0.22 * inch

        # Mostrar texto de observaciones si existe

        if req.observaciones:

            from textwrap import wrap

            obs_lines = wrap(req.observaciones, 90)

            obs_row_count = 0

            for line in obs_lines:

                if obs_row_count < 6:

                    # Fondo alternado

                    if obs_row_count % 2 == 0:

                        c.setFillColor(LIGHT_BLUE)

                    else:

                        c.setFillColor(colors.white)

                    c.rect(
                        margin + 0.15 * inch,
                        y_pos - obs_row_height,
                        width - 2 * (margin + 0.15 * inch),
                        obs_row_height,
                        fill=1,
                        stroke=0,
                    )

                    # Línea separadora

                    c.setStrokeColor(colors.HexColor("#d5dbdb"))

                    c.setLineWidth(0.5)

                    c.line(
                        margin + 0.15 * inch,
                        y_pos - obs_row_height,
                        width - margin - 0.15 * inch,
                        y_pos - obs_row_height,
                    )

                    c.setFillColor(TEXT_DARK)

                    c.drawString(margin + 0.25 * inch, y_pos - 0.12 * inch, line)

                    obs_row_count += 1

                    y_pos -= obs_row_height

        else:

            obs_row_count = 0

        # Agregar filas vacías para completar 6 filas

        while obs_row_count < 6:

            if obs_row_count % 2 == 0:

                c.setFillColor(LIGHT_BLUE)

            else:

                c.setFillColor(colors.white)

            c.rect(
                margin + 0.15 * inch,
                y_pos - obs_row_height,
                width - 2 * (margin + 0.15 * inch),
                obs_row_height,
                fill=1,
                stroke=0,
            )

            # Línea separadora

            c.setStrokeColor(colors.HexColor("#d5dbdb"))

            c.setLineWidth(0.5)

            c.line(
                margin + 0.15 * inch,
                y_pos - obs_row_height,
                width - margin - 0.15 * inch,
                y_pos - obs_row_height,
            )

            obs_row_count += 1

            y_pos -= obs_row_height

        # ===== FOOTER PREMIUM =====

        c.setStrokeColor(GOLD)

        c.setLineWidth(2)

        c.line(margin, 0.4 * inch, width - margin, 0.4 * inch)

        c.setFont("Helvetica", 8)

        c.setFillColor(colors.HexColor("#95a5a6"))

        footer_text = f"Sistema de Gestión de Requisiciones [-] Documento generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}"

        c.drawCentredString(width / 2, 0.25 * inch, footer_text)

        # Número de página

        c.setFont("Helvetica", 7)

        c.drawRightString(width - margin, 0.25 * inch, "Pág. 1")

        c.showPage()

        c.save()

        pdf_buffer.seek(0)

        from flask import make_response

        response = make_response(
            send_file(
                pdf_buffer,
                mimetype="application/pdf",
                as_attachment=True,
                download_name=f"Requisicion_{req.numero}.pdf",
            )
        )

        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"

        response.headers["Pragma"] = "no-cache"

        response.headers["Expires"] = "0"

        return response

    except Exception as e:

        import traceback

        traceback.print_exc()

        return jsonify({"error": str(e)}), 500


# ============================================================================

# BÚSQUEDA AVANZADA - OPCIÓN C

# ============================================================================


@requisiciones_bp.route("/busqueda/requisiciones", methods=["GET"])
@jwt_required()
def busqueda_requisiciones():
    """
    Búsqueda simple de requisiciones por número

    GET /api/requisiciones/busqueda/requisiciones?texto=REQ-001
    """

    try:
        # Obtener parámetro de búsqueda
        texto = request.args.get("texto", "").strip()
        print(f"DEBUG: Búsqueda de texto: '{texto}'")

        pagina = request.args.get("pagina", 1, type=int)
        por_pagina = request.args.get("por_pagina", 20, type=int)

        # Crear query base
        query = Requisicion.query
        print(f"DEBUG: Query inicial creada")

        # Filtrar por texto si se proporciona
        if texto:
            # Buscar en número de requisición (case-insensitive)
            print(f"DEBUG: Aplicando filtro con texto: {texto}")
            query = query.filter(Requisicion.numero.like(f"%{texto}%"))
            print(f"DEBUG: Filtro aplicado")

        # Contar total
        total = query.count()
        print(f"DEBUG: Total encontrado: {total}")

        # Paginar
        requisiciones = query.order_by(Requisicion.id.asc()).paginate(
            page=pagina, per_page=por_pagina, error_out=False
        )
        print(f"DEBUG: Paginación completada")

        # Construir respuesta
        resultado = {
            "success": True,
            "data": [
                {
                    "id": req.id,
                    "numero": req.numero,
                    "numero_requisicion": req.numero,
                    "solicitante": req.solicitante.nombre if req.solicitante else "N/A",
                    "fecha": (
                        req.fecha_solicitud.strftime("%d/%m/%Y")
                        if req.fecha_solicitud
                        else ""
                    ),
                    "estado": req.estado if req.estado else "Pendiente",
                    "cantidad_items": len(req.detalles) if req.detalles else 0,
                }
                for req in requisiciones.items
            ],
            "total": total,
            "pagina": pagina,
            "por_pagina": por_pagina,
            "total_paginas": requisiciones.pages,
        }

        return jsonify(resultado), 200

    except Exception as e:
        import traceback

        print(f"ERROR en busqueda_requisiciones: {str(e)}")
        print(f"Tipo de error: {type(e).__name__}")
        traceback.print_exc()
        return jsonify({"error": str(e), "tipo": type(e).__name__}), 500


@requisiciones_bp.route("/requisiciones/<int:id>/exportar-excel", methods=["GET"])
@jwt_required_flexible()
def exportar_excel_requisicion(id):
    """Exportar requisición a Excel con diseño profesional corporativo"""

    try:

        from openpyxl.drawing.image import Image as XLImage

        from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

        from openpyxl.utils import get_column_letter

        req = Requisicion.query.get(id)

        if not req:

            return jsonify({"error": "Requisición no encontrada"}), 404

        wb = Workbook()

        ws = wb.active

        ws.title = "Requisición"

        # ===== DEFINIR COLORES CORPORATIVOS =====

        DARK_BLUE = "1a3a52"

        ACCENT_BLUE = "2980b9"

        LIGHT_BLUE = "ecf0f1"

        GOLD = "d4a574"

        TEXT_DARK = "2c3e50"

        # ===== ESTILOS =====

        title_font = Font(bold=True, size=18, color="FFFFFF")

        section_header_font = Font(bold=True, size=12, color="FFFFFF")

        label_font = Font(bold=True, size=11, color=TEXT_DARK)

        normal_font = Font(size=10, color=TEXT_DARK)

        table_header_font = Font(bold=True, size=11, color="FFFFFF")

        header_fill = PatternFill(
            start_color=ACCENT_BLUE, end_color=ACCENT_BLUE, fill_type="solid"
        )

        light_fill = PatternFill(
            start_color=LIGHT_BLUE, end_color=LIGHT_BLUE, fill_type="solid"
        )

        dark_header_fill = PatternFill(
            start_color=DARK_BLUE, end_color=DARK_BLUE, fill_type="solid"
        )

        thin_border = Border(
            left=Side(style="thin", color="d5dbdb"),
            right=Side(style="thin", color="d5dbdb"),
            top=Side(style="thin", color="d5dbdb"),
            bottom=Side(style="thin", color="d5dbdb"),
        )

        # ===== ANCHO DE COLUMNAS =====

        ws.column_dimensions["A"].width = 5

        ws.column_dimensions["B"].width = 15

        ws.column_dimensions["C"].width = 20

        ws.column_dimensions["D"].width = 28

        ws.column_dimensions["E"].width = 16

        ws.column_dimensions["F"].width = 13

        fila = 1

        # ===== HEADER PREMIUM CON LOGO =====

        # Agregar logo con mejor proporción

        try:

            logo_path = "static/images/logo.png"

            img = XLImage(logo_path)

            img.width = 50

            img.height = 50

            ws.add_image(img, "A1")

        except:

            pass

        # Título en B1-D1

        ws.merge_cells("B1:D1")

        ws["B1"].fill = dark_header_fill

        ws["B1"].font = title_font

        ws["B1"].value = "SOLICITUD DE REQUISICIÓN"

        ws["B1"].alignment = Alignment(horizontal="center", vertical="center")

        # Número de requisición subrayado en E1-F1

        ws.merge_cells("E1:F1")

        ws["E1"].fill = dark_header_fill

        ws["E1"].font = Font(bold=True, size=12, color="FFFFFF", underline="single")

        ws["E1"].value = req.numero

        ws["E1"].alignment = Alignment(horizontal="right", vertical="center")

        ws.row_dimensions[1].height = 40

        fila = 2

        # ===== SECCIÓN: INFORMACIÓN DEL SOLICITANTE =====

        ws.merge_cells(f"A{fila}:F{fila}")

        ws[f"A{fila}"].fill = header_fill

        ws[f"A{fila}"].font = section_header_font

        ws[f"A{fila}"].value = "INFORMACIÓN DEL SOLICITANTE"

        ws[f"A{fila}"].alignment = Alignment(horizontal="center", vertical="center")

        ws.row_dimensions[fila].height = 22

        fila += 1

        # Datos del solicitante en 2 filas

        turno_nombre = req.turno.nombre if req.turno else "-"

        if turno_nombre == "Mañana":

            turno_nombre = "Matutino"

        elif turno_nombre == "Tarde":

            turno_nombre = "Vespertino"

        elif turno_nombre == "Noche":

            turno_nombre = "Nocturno"

        # Fila 1: Solicitante | Semana | Área

        ws[f"A{fila}"] = "Solicitante:"

        ws[f"A{fila}"].font = label_font

        ws[f"B{fila}"] = req.solicitante.nombre if req.solicitante else "-"

        ws[f"B{fila}"].font = normal_font

        ws[f"C{fila}"] = "Semana:"

        ws[f"C{fila}"].font = label_font

        ws[f"D{fila}"] = str(req.semana) if req.semana else "-"

        ws[f"D{fila}"].font = normal_font

        ws[f"E{fila}"] = "Área:"

        ws[f"E{fila}"].font = label_font

        ws[f"F{fila}"] = "SERVICIOS GENERALES"

        ws[f"F{fila}"].font = normal_font

        ws.row_dimensions[fila].height = 22

        fila += 1

        # Fila 2: Fecha | Turno | Destino

        ws[f"A{fila}"] = "Fecha:"

        ws[f"A{fila}"].font = label_font

        ws[f"B{fila}"] = (
            req.fecha_solicitud.strftime("%d/%m/%Y") if req.fecha_solicitud else "-"
        )

        ws[f"B{fila}"].font = normal_font

        ws[f"C{fila}"] = "Turno:"

        ws[f"C{fila}"].font = label_font

        ws[f"D{fila}"] = turno_nombre

        ws[f"D{fila}"].font = normal_font

        ws[f"E{fila}"] = "Destino:"

        ws[f"E{fila}"].font = label_font

        ws[f"F{fila}"] = req.destino or "-"

        ws[f"F{fila}"].font = normal_font

        ws.row_dimensions[fila].height = 22

        fila += 1

        fila += 1  # Espacio

        # ===== SECCIÓN: PRODUCTOS SOLICITADOS =====

        ws.merge_cells(f"A{fila}:F{fila}")

        ws[f"A{fila}"].fill = header_fill

        ws[f"A{fila}"].font = section_header_font

        ws[f"A{fila}"].value = "PRODUCTOS SOLICITADOS"

        ws[f"A{fila}"].alignment = Alignment(horizontal="center", vertical="center")

        ws.row_dimensions[fila].height = 22

        fila += 1

        # Encabezados de tabla

        headers = ["#", "Código", "Producto", "Descripción", "Unidad", "Cantidad"]

        for col_idx, header in enumerate(headers, 1):

            cell = ws.cell(row=fila, column=col_idx)

            cell.value = header

            cell.font = table_header_font

            cell.fill = dark_header_fill

            cell.alignment = Alignment(horizontal="center", vertical="center")

            cell.border = thin_border

        ws.row_dimensions[fila].height = 20

        fila += 1

        # Datos de productos

        row_number = 1

        for detalle in req.detalles:

            if detalle.producto:

                codigo = f"PROD-{str(detalle.producto.id).zfill(3)}"

            else:

                codigo = "-"

            producto_nombre = (detalle.producto.nombre if detalle.producto else "-")[
                :25
            ]

            descripcion = (detalle.producto.descripcion or "-")[:35]

            unidad = "-"

            if detalle.producto and detalle.producto.unidad_medida:

                unidad = detalle.producto.unidad_medida.nombre

            cantidad = (
                f"{float(detalle.cantidad_solicitada):.0f}"
                if detalle.cantidad_solicitada
                else "0"
            )

            # Color alternado

            bg_color = LIGHT_BLUE if row_number % 2 == 1 else "ffffff"

            fill = PatternFill(
                start_color=bg_color, end_color=bg_color, fill_type="solid"
            )

            ws[f"A{fila}"] = row_number

            ws[f"A{fila}"].font = normal_font

            ws[f"A{fila}"].alignment = Alignment(horizontal="center")

            ws[f"A{fila}"].fill = fill

            ws[f"A{fila}"].border = thin_border

            ws[f"B{fila}"] = codigo

            ws[f"B{fila}"].font = normal_font

            ws[f"B{fila}"].alignment = Alignment(horizontal="center")

            ws[f"B{fila}"].fill = fill

            ws[f"B{fila}"].border = thin_border

            ws[f"C{fila}"] = producto_nombre

            ws[f"C{fila}"].font = normal_font

            ws[f"C{fila}"].fill = fill

            ws[f"C{fila}"].border = thin_border

            ws[f"D{fila}"] = descripcion

            ws[f"D{fila}"].font = normal_font

            ws[f"D{fila}"].fill = fill

            ws[f"D{fila}"].border = thin_border

            ws[f"E{fila}"] = unidad

            ws[f"E{fila}"].font = normal_font

            ws[f"E{fila}"].alignment = Alignment(horizontal="center")

            ws[f"E{fila}"].fill = fill

            ws[f"E{fila}"].border = thin_border

            ws[f"F{fila}"] = cantidad

            ws[f"F{fila}"].font = normal_font

            ws[f"F{fila}"].alignment = Alignment(horizontal="center")

            ws[f"F{fila}"].fill = fill

            ws[f"F{fila}"].border = thin_border

            ws.row_dimensions[fila].height = 22

            row_number += 1

            fila += 1

        # Filas en blanco hasta completar 20

        remaining_rows = max(0, 20 - len(req.detalles))

        for blank_idx in range(remaining_rows):

            bg_color = LIGHT_BLUE if row_number % 2 == 1 else "ffffff"

            fill = PatternFill(
                start_color=bg_color, end_color=bg_color, fill_type="solid"
            )

            for col in range(1, 7):

                cell = ws.cell(row=fila, column=col)

                cell.fill = fill

                cell.border = thin_border

            ws.row_dimensions[fila].height = 22

            row_number += 1

            fila += 1

        fila += 1  # Espacio

        # ===== SECCIÓN: OBSERVACIONES (6 FILAS) =====

        ws.merge_cells(f"A{fila}:F{fila}")

        ws[f"A{fila}"].fill = header_fill

        ws[f"A{fila}"].font = section_header_font

        ws[f"A{fila}"].value = "OBSERVACIONES"

        ws[f"A{fila}"].alignment = Alignment(horizontal="center", vertical="center")

        ws.row_dimensions[fila].height = 22

        fila += 1

        # 6 filas de observaciones

        obs_lines = []

        if req.observaciones:

            obs_lines = req.observaciones.split("\n")

        for obs_idx in range(6):

            bg_color = LIGHT_BLUE if obs_idx % 2 == 0 else "ffffff"

            fill = PatternFill(
                start_color=bg_color, end_color=bg_color, fill_type="solid"
            )

            ws.merge_cells(f"A{fila}:F{fila}")

            if obs_idx < len(obs_lines):

                ws[f"A{fila}"].value = obs_lines[obs_idx]

            ws[f"A{fila}"].font = normal_font

            ws[f"A{fila}"].alignment = Alignment(
                horizontal="left", vertical="top", wrap_text=True
            )

            ws[f"A{fila}"].fill = fill

            ws[f"A{fila}"].border = thin_border

            ws.row_dimensions[fila].height = 22

            fila += 1

        # ===== FOOTER =====

        fila += 1

        footer_text = (
            f"Documento generado el {datetime.now().strftime('%d/%m/%Y a las %H:%M')}"
        )

        ws[f"A{fila}"] = footer_text

        ws[f"A{fila}"].font = Font(size=8, italic=True, color="999999")

        # ===== DIMENSIONES FINALES OPTIMIZADAS CON AJUSTE AUTOMÁTICO =====

        # Ancho de columnas con ajuste automático para mejor presentación

        ws.column_dimensions["A"].width = 5  # # (número de fila)

        ws.column_dimensions["B"].width = 15  # Código (auto ajusta al contenido)

        ws.column_dimensions["C"].width = 22  # Producto (auto ajusta al contenido)

        ws.column_dimensions["D"].width = 36  # Descripción (auto ajusta al contenido)

        ws.column_dimensions["E"].width = 18  # Unidad (auto ajusta al contenido)

        ws.column_dimensions["F"].width = 14  # Cantidad (centrado, pequeño)

        # Altura del header

        ws.row_dimensions[1].height = 40

        # Altura de secciones y datos

        for row_num in range(2, fila + 1):

            ws.row_dimensions[row_num].height = 22  # Consistente con PDF

        # Guardar en buffer

        excel_buffer = BytesIO()

        wb.save(excel_buffer)

        excel_buffer.seek(0)

        from flask import make_response

        response = make_response(
            send_file(
                excel_buffer,
                mimetype=(
                    "application/vnd.openxmlformats"
                    "-officedocument.spreadsheetml.sheet"
                ),
                as_attachment=True,
                download_name=f"Requisicion_{req.numero}.xlsx",
            )
        )

        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"

        response.headers["Pragma"] = "no-cache"

        response.headers["Expires"] = "0"

        return response

    except Exception as e:

        import traceback

        traceback.print_exc()

        return jsonify({"error": str(e)}), 500


# ============================================================================

# EXPORTACIÓN A EXCEL - TAREA 3

# ============================================================================


@requisiciones_bp.route("/exportar/requisiciones", methods=["GET"])
@jwt_required()
def exportar_requisiciones_excel():
    """

    TAREA 3: Exportar requisiciones a Excel

    GET /api/requisiciones/exportar/requisiciones



    Parámetros opcionales:

    - estado: Filtrar por estado (Pendiente, Aprobada, Rechazada, etc)

    - area_id: Filtrar por área

    - usuario_id: Filtrar por usuario



    Retorna: Archivo Excel descargable

    """

    try:

        from src.services.excel_export_service import ExcelExportService

        # Obtener filtros

        estado = request.args.get("estado")

        area_id = request.args.get("area_id", type=int)

        usuario_id = request.args.get("usuario_id", type=int)

        filtros = {}

        if estado:

            filtros["estado"] = estado

        if area_id:

            filtros["area_id"] = area_id

        if usuario_id:

            filtros["usuario_id"] = usuario_id

        # Generar Excel

        archivo = ExcelExportService.exportar_requisiciones(
            filtros if filtros else None
        )

        if not archivo:

            return jsonify({"error": "No se pudo generar el archivo Excel"}), 500

        # Nombre del archivo

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        nombre_archivo = f"requisiciones_{timestamp}.xlsx"

        return send_file(
            archivo,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            as_attachment=True,
            download_name=nombre_archivo,
        )

    except Exception as e:

        import logging

        logging.error(f"Error exportando requisiciones: {str(e)}")

        return jsonify({"error": str(e)}), 500


# ============================================================================

# OPERACIONES EN LOTE - TAREA 4

# ============================================================================


@requisiciones_bp.route("/bulk/cambiar-estado", methods=["POST"])
@jwt_required()
def bulk_cambiar_estado_requisiciones():
    """

    TAREA 4: Cambiar estado de múltiples requisiciones en lote

    POST /api/requisiciones/bulk/cambiar-estado



    Body JSON:

    {

        "ids": [1, 2, 3],

        "nuevo_estado": "Aprobada",

        "observaciones": "Aprobadas en lote" (opcional)

    }



    Retorna:

    {

        "exito": true,

        "mensaje": "Se actualizaron 3 de 3 requisiciones",

        "procesadas": 3,

        "errores": 0,

        "detalles": [

            {"id": 1, "numero": "REQ-001", "estado_anterior": "Pendiente", "estado_nuevo": "Aprobada", "exito": true},

            ...

        ]

    }

    """

    try:

        from src.services.bulk_operations_service import BulkOperationsService

        # Obtener datos

        data = request.get_json() or {}

        ids_requisiciones = data.get("ids", [])

        nuevo_estado = data.get("nuevo_estado")

        observaciones = data.get("observaciones")

        usuario_id = get_jwt_identity()

        if not ids_requisiciones:

            return jsonify({"error": "Falta el parámetro 'ids'"}), 400

        if not nuevo_estado:

            return jsonify({"error": "Falta el parámetro 'nuevo_estado'"}), 400

        if not isinstance(ids_requisiciones, list):

            return jsonify({"error": "'ids' debe ser un array"}), 400

        # Ejecutar cambio en lote

        resultado = BulkOperationsService.cambiar_estado_requisiciones(
            ids_requisiciones=ids_requisiciones,
            nuevo_estado=nuevo_estado,
            usuario_id=usuario_id,
            observaciones=observaciones,
        )

        status_code = 200 if resultado["exito"] else 400

        return jsonify(resultado), status_code

    except Exception as e:

        import logging

        logging.error(f"Error en cambio de estado en lote: {str(e)}")

        return jsonify({"error": str(e)}), 500


@requisiciones_bp.route(
    "/api/requisiciones/<int:requisicion_id>/consumo-fifo", methods=["GET"]
)
@jwt_required()
def obtener_consumo_fifo(requisicion_id):
    """
    Obtiene el detalle del consumo FIFO de una requisición.
    Muestra exactamente qué lotes se consumieron, en qué orden, y cuánto de cada uno.
    """
    try:
        from src.services.servicio_fifo import ServicioFIFO

        requisicion = Requisicion.query.get(requisicion_id)
        if not requisicion:
            return jsonify({"error": "Requisición no encontrada"}), 404

        # Si no está entregada, no hay consumo FIFO registrado
        if requisicion.estado != "Entregada":
            return (
                jsonify(
                    {
                        "requisicion_id": requisicion_id,
                        "estado": requisicion.estado,
                        "consumo_fifo": [],
                        "mensaje": "La requisición no ha sido entregada aún",
                    }
                ),
                200,
            )

        # Obtener resumen FIFO de la requisición
        resumen = ServicioFIFO.obtener_resumen_fifo_requisicion(requisicion_id)

        return (
            jsonify(
                {
                    "requisicion_id": requisicion_id,
                    "numero": requisicion.numero,
                    "estado": requisicion.estado,
                    "fecha_entrega": (
                        requisicion.fecha_entrega.isoformat()
                        if requisicion.fecha_entrega
                        else None
                    ),
                    "consumo_fifo": resumen,
                }
            ),
            200,
        )

    except Exception as e:
        current_app.logger.error(f"Error obteniendo consumo FIFO: {e}")
        return jsonify({"error": str(e)}), 500


@requisiciones_bp.route(
    "/api/productos/<int:producto_id>/lotes-disponibles-fifo", methods=["GET"]
)
@jwt_required()
def obtener_lotes_disponibles_fifo(producto_id):
    """
    Obtiene los lotes disponibles para un producto en orden FIFO.
    Útil para planificación y visualización de disponibilidad.
    """
    try:
        from src.services.servicio_fifo import ServicioFIFO

        producto = Producto.query.get(producto_id)
        if not producto:
            return jsonify({"error": "Producto no encontrado"}), 404

        # Obtener lotes disponibles en orden FIFO
        lotes_disponibles = ServicioFIFO.obtener_disponibilidad_lotes(producto_id)

        return (
            jsonify(
                {
                    "producto_id": producto_id,
                    "producto_nombre": producto.nombre,
                    "producto_sku": producto.sku,
                    "stock_total": float(producto.stock_actual),
                    "lotes_fifo": lotes_disponibles,
                }
            ),
            200,
        )

    except Exception as e:
        current_app.logger.error(f"Error obteniendo lotes FIFO: {e}")
        return jsonify({"error": str(e)}), 500
