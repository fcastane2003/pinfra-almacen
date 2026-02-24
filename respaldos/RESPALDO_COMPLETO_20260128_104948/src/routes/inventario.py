"""

API Routes para Módulo de Inventario

"""

from flask import Blueprint, request, jsonify, send_file

from flask_jwt_extended import jwt_required

from sqlalchemy import func, desc

from datetime import datetime, timedelta

from src.models import db

from src.models.inventario import (
    Producto,
    CategoriaProducto,
    MovimientoInventario,
    Lote,
)

from src.utils.auth_decorators import require_role, require_permission, require_auth


inventario_bp = Blueprint("inventario", __name__, url_prefix="/api/inventario")


@inventario_bp.route("/productos", methods=["GET"])
@jwt_required()
def get_productos():
    """Obtener lista de productos con paginación y búsqueda"""

    try:

        page = request.args.get("page", 1, type=int)

        per_page = request.args.get("per_page", 10, type=int)

        categoria_id = request.args.get("categoria_id", None, type=int)

        # Parámetros de búsqueda
        buscar = request.args.get("buscar", "").strip().lower()
        filtro_letra = request.args.get("letra", "").strip().upper()

        query = Producto.query

        # Filtro por categoría
        if categoria_id:
            query = query.filter_by(categoria_id=categoria_id)

        # Filtro por búsqueda (nombre o SKU)
        if buscar:
            query = query.filter(
                db.or_(
                    Producto.nombre.ilike(f"%{buscar}%"),
                    Producto.sku.ilike(f"%{buscar}%"),
                    Producto.descripcion.ilike(f"%{buscar}%"),
                )
            )

        # Filtro por letra inicial del nombre
        if filtro_letra:
            query = query.filter(Producto.nombre.ilike(f"{filtro_letra}%"))

        # Ordenar por SKU
        query = query.order_by(Producto.sku)

        pagination = query.paginate(page=page, per_page=per_page, error_out=False)

        productos = [
            {
                "id": p.id,
                "nombre": p.nombre,
                "sku": p.sku,
                "descripcion": p.descripcion,
                "categoria": p.categoria.nombre if p.categoria else None,
                "categoria_id": p.categoria_id,
                "marca": p.marca.nombre if p.marca else None,
                "unidad_medida": p.unidad_medida.codigo if p.unidad_medida else "Un",
                "stock_actual": float(p.stock_actual),
                "stock_minimo": float(p.stock_minimo),
                "costo_unitario": float(p.costo_unitario) if p.costo_unitario else 0.0,
                "activo": p.activo,
            }
            for p in pagination.items
        ]

        return (
            jsonify(
                {
                    "data": productos,
                    "total": pagination.total,
                    "pages": pagination.pages,
                    "current_page": page,
                }
            ),
            200,
        )

    except Exception as e:

        return jsonify({"error": str(e)}), 500


@inventario_bp.route("/productos/<int:id>", methods=["GET"])
@jwt_required()
def get_producto(id):
    """Obtener detalle de un producto"""

    try:

        producto = Producto.query.get(id)

        if not producto:

            return jsonify({"error": "Producto no encontrado"}), 404

        return (
            jsonify(
                {
                    "id": producto.id,
                    "nombre": producto.nombre,
                    "sku": producto.sku,
                    "descripcion": producto.descripcion,
                    "categoria": (
                        producto.categoria.nombre if producto.categoria else None
                    ),
                    "categoria_id": producto.categoria_id,
                    "marca": producto.marca.nombre if producto.marca else None,
                    "stock_actual": float(producto.stock_actual),
                    "stock_minimo": float(producto.stock_minimo),
                    "costo_unitario": (
                        float(producto.costo_unitario)
                        if producto.costo_unitario
                        else 0.0
                    ),
                    "activo": producto.activo,
                }
            ),
            200,
        )

    except Exception as e:

        return jsonify({"error": str(e)}), 500


@inventario_bp.route("/productos", methods=["POST"])
@require_role("Administrador", "Supervisor", "Almacén")
def create_producto():
    """Crear nuevo producto"""

    try:

        data = request.get_json()

        # Validar SKU único

        if Producto.query.filter_by(sku=data.get("sku")).first():

            return jsonify({"error": "El SKU de producto ya existe"}), 409

        producto = Producto(
            nombre=data.get("nombre"),
            sku=data.get("sku"),
            descripcion=data.get("descripcion", ""),
            categoria_id=data.get("categoria_id"),
            marca_id=data.get("marca_id"),
            stock_actual=data.get("stock_actual", 0),
            stock_minimo=data.get("stock_minimo", 0),
            costo_unitario=data.get("costo_unitario", 0),
        )

        db.session.add(producto)

        db.session.commit()

        return jsonify({"id": producto.id, "mensaje": "Producto creado"}), 201

    except Exception as e:

        db.session.rollback()

        return jsonify({"error": str(e)}), 500


@inventario_bp.route("/productos/<int:id>", methods=["PUT"])
@require_role("Administrador", "Supervisor", "Almacén")
def update_producto(id):
    """Actualizar producto"""

    try:

        producto = Producto.query.get(id)

        if not producto:

            return jsonify({"error": "Producto no encontrado"}), 404

        data = request.get_json()

        if "nombre" in data:

            producto.nombre = data["nombre"]

        if "descripcion" in data:

            producto.descripcion = data["descripcion"]

        if "categoria_id" in data:

            producto.categoria_id = (
                data["categoria_id"] if data["categoria_id"] else None
            )

        if "stock_actual" in data:

            producto.stock_actual = data["stock_actual"]

        if "stock_minimo" in data:

            producto.stock_minimo = data["stock_minimo"]

        if "costo_unitario" in data:

            producto.costo_unitario = data["costo_unitario"]

        if "activo" in data:

            producto.activo = data["activo"]

        db.session.commit()

        return jsonify({"mensaje": "Producto actualizado"}), 200

    except Exception as e:

        db.session.rollback()

        return jsonify({"error": str(e)}), 500


@inventario_bp.route("/productos/<int:id>", methods=["DELETE"])
@require_role("Administrador", "Supervisor", "Almacén")
def delete_producto(id):
    """Eliminar producto"""

    try:

        from src.models.requisiciones import RequisicionDetalle

        producto = Producto.query.get(id)

        if not producto:

            return jsonify({"error": "Producto no encontrado"}), 404

        # Verificar si el producto está en uso en requisiciones

        detalles_count = RequisicionDetalle.query.filter_by(producto_id=id).count()

        if detalles_count > 0:

            return (
                jsonify(
                    {
                        "error": f"No se puede eliminar el producto porque está siendo usado en {detalles_count} detalle(s) de requisición. Considere desactivarlo en lugar de eliminarlo.",
                        "sugerencia": "Desactive el producto estableciendo activo=false",
                    }
                ),
                409,
            )  # 409 Conflict

        db.session.delete(producto)

        db.session.commit()

        return jsonify({"mensaje": "Producto eliminado"}), 200

    except Exception as e:

        db.session.rollback()

        return jsonify({"error": str(e)}), 500


@inventario_bp.route("/estadisticas", methods=["GET"])
@jwt_required()
def get_estadisticas():
    """Obtener estadísticas del inventario"""

    try:

        from sqlalchemy import func

        total_productos = Producto.query.count()

        stock_bajo = Producto.query.filter(
            Producto.stock_actual <= Producto.stock_minimo
        ).count()

        total_categorias = CategoriaProducto.query.count()

        # Calcular valor total del inventario (usando Python para evitar problemas de precisión)
        productos = Producto.query.all()
        valor_total = sum(
            float(p.stock_actual or 0) * float(p.costo_unitario or 0) for p in productos
        )

        return (
            jsonify(
                {
                    "total_productos": total_productos,
                    "stock_bajo": stock_bajo,
                    "valor_total": valor_total,
                    "total_categorias": total_categorias,
                }
            ),
            200,
        )

    except Exception as e:

        return jsonify({"error": "Error: " + str(e)}, 500)


@inventario_bp.route("/categorias", methods=["GET"])
@jwt_required()
def get_categorias():
    """Obtener lista de categorías"""

    try:

        categorias = CategoriaProducto.query.all()

        return (
            jsonify({"data": [{"id": c.id, "nombre": c.nombre} for c in categorias]}),
            200,
        )

    except Exception as e:

        return jsonify({"error": str(e)}), 500


# ============================================================================

# BÚSQUEDA AVANZADA - OPCIÓN C

# ============================================================================


@inventario_bp.route("/busqueda/productos", methods=["GET"])
@jwt_required()
def busqueda_productos():
    """

    OPCIÓN C: Búsqueda avanzada de productos

    GET /api/inventario/busqueda/productos?texto=TUBO&categoria_id=1&stock_minimo=10&pagina=1



    Query params:

    - texto: Buscar en nombre, código o descripción

    - categoria_id: ID de categoría

    - marca_id: ID de marca

    - stock_minimo: Stock mínimo disponible

    - stock_maximo: Stock máximo disponible

    - precio_minimo: Precio unitario mínimo

    - precio_maximo: Precio unitario máximo

    - activos_solo: true/false (default true)

    - pagina: Número de página (default 1)

    - por_pagina: Registros por página (default 20)

    """

    try:

        from src.services.buscador_avanzado_service import BuscadorAvanzadoService

        # Obtener parámetros

        texto = request.args.get("texto")

        categoria_id = request.args.get("categoria_id", type=int)

        marca_id = request.args.get("marca_id", type=int)

        stock_minimo = request.args.get("stock_minimo", type=float)

        stock_maximo = request.args.get("stock_maximo", type=float)

        precio_minimo = request.args.get("precio_minimo", type=float)

        precio_maximo = request.args.get("precio_maximo", type=float)

        activos_solo = request.args.get("activos_solo", "true").lower() == "true"

        pagina = request.args.get("pagina", 1, type=int)

        por_pagina = request.args.get("por_pagina", 20, type=int)

        resultado = BuscadorAvanzadoService.buscar_productos(
            texto_busqueda=texto,
            categoria_id=categoria_id,
            marca_id=marca_id,
            stock_minimo=stock_minimo,
            stock_maximo=stock_maximo,
            precio_minimo=precio_minimo,
            precio_maximo=precio_maximo,
            activos_solo=activos_solo,
            pagina=pagina,
            por_pagina=por_pagina,
        )

        return jsonify(resultado), 200

    except Exception as e:

        return jsonify({"error": str(e)}), 500


@inventario_bp.route("/busqueda/movimientos", methods=["GET"])
@jwt_required()
def busqueda_movimientos():
    """

    OPCIÓN C: Búsqueda avanzada de movimientos de inventario

    GET /api/inventario/busqueda/movimientos?tipo_movimiento=Entrada&fecha_inicio=2026-01-01&pagina=1



    Query params:

    - texto: Buscar en descripción

    - fecha_inicio: YYYY-MM-DD

    - fecha_fin: YYYY-MM-DD

    - tipo_movimiento: 'Entrada', 'Salida', 'Ajuste', 'Devolución', 'Vencimiento'

    - producto_id: ID del producto

    - usuario_id: ID del usuario

    - pagina: Número de página (default 1)

    - por_pagina: Registros por página (default 20)

    """

    try:

        from src.services.buscador_avanzado_service import BuscadorAvanzadoService

        # Obtener parámetros

        texto = request.args.get("texto")

        fecha_inicio = request.args.get("fecha_inicio")

        fecha_fin = request.args.get("fecha_fin")

        tipo_movimiento = request.args.get("tipo_movimiento")

        producto_id = request.args.get("producto_id", type=int)

        usuario_id = request.args.get("usuario_id", type=int)

        pagina = request.args.get("pagina", 1, type=int)

        por_pagina = request.args.get("por_pagina", 20, type=int)

        resultado = BuscadorAvanzadoService.buscar_movimientos_inventario(
            texto_busqueda=texto,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            tipo_movimiento=tipo_movimiento,
            producto_id=producto_id,
            usuario_id=usuario_id,
            pagina=pagina,
            por_pagina=por_pagina,
        )

        return jsonify(resultado), 200

    except Exception as e:

        return jsonify({"error": str(e)}), 500


# ============================================================================

# EXPORTACIÓN A EXCEL - TAREA 3

# ============================================================================


@inventario_bp.route("/exportar/productos", methods=["GET"])
@jwt_required()
def exportar_productos_excel():
    """

    TAREA 3: Exportar productos a Excel

    GET /api/inventario/exportar/productos



    Parámetros opcionales:

    - categoria_id: Filtrar por categoría

    - activos_solo: Si es "true", solo productos activos



    Retorna: Archivo Excel descargable con formato profesional

    """

    try:

        from src.services.excel_export_service import ExcelExportService

        from datetime import datetime

        # Obtener filtros

        categoria_id = request.args.get("categoria_id", type=int)

        activos_solo = request.args.get("activos_solo", "").lower() == "true"

        filtros = {}

        if categoria_id:

            filtros["categoria_id"] = categoria_id

        if activos_solo:

            filtros["activos_solo"] = True

        # Generar Excel

        archivo = ExcelExportService.exportar_productos(filtros if filtros else None)

        if not archivo:

            return jsonify({"error": "No se pudo generar el archivo Excel"}), 500

        # Nombre del archivo

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        nombre_archivo = f"inventario_productos_{timestamp}.xlsx"

        return send_file(
            archivo,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            as_attachment=True,
            download_name=nombre_archivo,
        )

    except Exception as e:

        import logging

        logging.error(f"Error exportando productos: {str(e)}")

        return jsonify({"error": str(e)}), 500


# ============================================================================

# OPERACIONES EN LOTE - TAREA 4

# ============================================================================


@inventario_bp.route("/bulk/movimientos-stock", methods=["POST"])
@jwt_required()
def bulk_movimientos_stock():
    """

    TAREA 4: Realizar múltiples movimientos de stock en lote

    POST /api/inventario/bulk/movimientos-stock



    Body JSON:

    {

        "operaciones": [

            {"producto_id": 1, "cantidad": 10, "tipo": "Entrada"},

            {"producto_id": 2, "cantidad": 5, "tipo": "Salida"},

            ...

        ],

        "observaciones": "Movimientos en lote" (opcional)

    }



    Tipos válidos: Entrada, Salida, Ajuste, Devolución



    Retorna:

    {

        "exito": true,

        "mensaje": "Se procesaron 2 de 2 operaciones",

        "procesadas": 2,

        "errores": 0,

        "detalles": [

            {"producto_id": 1, "codigo": "PROD-001", "tipo": "Entrada", "cantidad": 10,

             "stock_anterior": 100, "stock_posterior": 110, "exito": true},

            ...

        ]

    }

    """

    try:

        from src.services.bulk_operations_service import BulkOperationsService

        # Obtener datos

        data = request.get_json() or {}

        operaciones = data.get("operaciones", [])

        observaciones = data.get("observaciones")

        usuario_id = get_jwt_identity()

        if not operaciones:

            return jsonify({"error": "Falta el parámetro 'operaciones'"}), 400

        if not isinstance(operaciones, list):

            return jsonify({"error": "'operaciones' debe ser un array"}), 400

        # Ejecutar operaciones en lote

        resultado = BulkOperationsService.cambiar_stock_productos(
            operaciones=operaciones,
            usuario_id=usuario_id,
            observaciones=observaciones,
        )

        status_code = 200 if resultado["exito"] else 400

        return jsonify(resultado), status_code

    except Exception as e:

        import logging

        logging.error(f"Error en operaciones de stock: {str(e)}")

        return jsonify({"error": str(e)}), 500


@inventario_bp.route("/productos/<int:id>/trazabilidad", methods=["GET"])
@jwt_required()
def get_trazabilidad_producto(id):
    """Obtener trazabilidad del producto - requisiciones donde se entregó"""

    try:
        from src.models.requisiciones import Requisicion, RequisicionDetalle

        producto = Producto.query.get(id)

        if not producto:
            return jsonify({"error": "Producto no encontrado"}), 404

        # Obtener todas las requisiciones donde se entregó este producto
        requisiciones = (
            db.session.query(
                Requisicion.id,
                Requisicion.numero,
                Requisicion.fecha_entrega,
                Requisicion.fecha_solicitud,
                Requisicion.estado,
                RequisicionDetalle.cantidad_solicitada,
                RequisicionDetalle.cantidad_entregada,
            )
            .join(
                RequisicionDetalle, Requisicion.id == RequisicionDetalle.requisicion_id
            )
            .filter(
                RequisicionDetalle.producto_id == id,
                Requisicion.estado.in_(
                    ["Entregada", "ENTREGADA", "Completada", "COMPLETADA"]
                ),
            )
            .order_by(desc(Requisicion.fecha_entrega))
            .all()
        )

        trazabilidad = []
        total_entregado = 0

        for req in requisiciones:
            cantidad = (
                float(req.cantidad_entregada)
                if req.cantidad_entregada
                else float(req.cantidad_solicitada) if req.cantidad_solicitada else 0
            )

            total_entregado += cantidad

            # Usar fecha_entrega si existe, sino fecha_solicitud
            fecha = req.fecha_entrega if req.fecha_entrega else req.fecha_solicitud

            trazabilidad.append(
                {
                    "requisicion_id": req.id,
                    "numero_requisicion": req.numero,
                    "fecha": fecha.isoformat() if fecha else None,
                    "estado": req.estado,
                    "cantidad_solicitada": (
                        float(req.cantidad_solicitada) if req.cantidad_solicitada else 0
                    ),
                    "cantidad_entregada": cantidad,
                }
            )

        return (
            jsonify(
                {
                    "producto_id": id,
                    "nombre_producto": producto.nombre,
                    "total_entregado": total_entregado,
                    "cantidad_requisiciones": len(trazabilidad),
                    "trazabilidad": trazabilidad,
                }
            ),
            200,
        )

    except Exception as e:
        import logging

        logging.error(f"Error en trazabilidad del producto: {str(e)}")
        return jsonify({"error": str(e)}), 500
