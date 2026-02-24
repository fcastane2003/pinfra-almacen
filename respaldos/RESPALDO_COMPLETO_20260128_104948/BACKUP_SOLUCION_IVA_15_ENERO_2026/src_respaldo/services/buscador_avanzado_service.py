"""
Servicio de búsqueda avanzada para todos los módulos.
Proporciona filtrado por: texto, fechas, estado, proveedor, producto, etc.
"""

import logging
from datetime import datetime
from decimal import Decimal
from sqlalchemy import and_, or_, func, cast, String
from src.models import (
    OrdenCompra,
    OrdenCompraDetalle,
    Requisicion,
    RequisicionDetalle,
    Producto,
    Proveedor,
    Usuario,
    Factura,
    FacturaDetalle,
    Lote,
    MovimientoInventario,
)
from src.extensions import db

logger = logging.getLogger(__name__)


class BuscadorAvanzadoService:
    """Servicio centralizado para búsqueda avanzada en todo el sistema."""

    # ==================== BÚSQUEDA DE ÓRDENES DE COMPRA ====================

    @staticmethod
    def buscar_ordenes_compra(
        texto_busqueda=None,
        fecha_inicio=None,
        fecha_fin=None,
        estado=None,
        proveedor_id=None,
        usuario_id=None,
        monto_minimo=None,
        monto_maximo=None,
        pagina=1,
        por_pagina=20,
    ):
        """
        Búsqueda avanzada de órdenes de compra.

        Args:
            texto_busqueda: Buscar en número OC o descripción
            fecha_inicio: Filtro fecha desde
            fecha_fin: Filtro fecha hasta
            estado: Estado específico ('Pendiente', 'Aprobada', 'Entregada')
            proveedor_id: ID del proveedor
            usuario_id: ID del usuario que creó
            monto_minimo: Monto mínimo total
            monto_maximo: Monto máximo total
            pagina: Número de página
            por_pagina: Registros por página
        """
        try:
            query = OrdenCompra.query

            # Búsqueda por texto
            if texto_busqueda:
                texto_lower = f"%{texto_busqueda.lower()}%"
                query = query.filter(
                    or_(
                        func.lower(OrdenCompra.numero_oc).like(texto_lower),
                        (
                            func.lower(OrdenCompra.descripcion).like(texto_lower)
                            if OrdenCompra.descripcion
                            else False
                        ),
                    )
                )

            # Filtro por fechas
            if fecha_inicio:
                fecha_inicio = (
                    datetime.fromisoformat(fecha_inicio)
                    if isinstance(fecha_inicio, str)
                    else fecha_inicio
                )
                query = query.filter(OrdenCompra.fecha_oc >= fecha_inicio)

            if fecha_fin:
                fecha_fin = (
                    datetime.fromisoformat(fecha_fin)
                    if isinstance(fecha_fin, str)
                    else fecha_fin
                )
                query = query.filter(OrdenCompra.fecha_oc <= fecha_fin)

            # Filtro por estado
            if estado:
                query = query.filter(OrdenCompra.estado == estado)

            # Filtro por proveedor
            if proveedor_id:
                query = query.filter(OrdenCompra.proveedor_id == proveedor_id)

            # Filtro por usuario
            if usuario_id:
                query = query.filter(OrdenCompra.usuario_id == usuario_id)

            # Filtro por monto
            if monto_minimo is not None:
                query = query.filter(OrdenCompra.total >= Decimal(str(monto_minimo)))

            if monto_maximo is not None:
                query = query.filter(OrdenCompra.total <= Decimal(str(monto_maximo)))

            # Paginación
            paginated = query.order_by(OrdenCompra.fecha_oc.desc()).paginate(
                page=pagina, per_page=por_pagina, error_out=False
            )

            return {
                "total": paginated.total,
                "paginas": paginated.pages,
                "pagina_actual": pagina,
                "items": [oc.to_dict() for oc in paginated.items],
                "por_pagina": por_pagina,
            }

        except Exception as e:
            logger.error(f"Error en búsqueda de órdenes: {str(e)}")
            return {"error": str(e), "items": []}

    # ==================== BÚSQUEDA DE REQUISICIONES ====================

    @staticmethod
    def buscar_requisiciones(
        texto_busqueda=None,
        fecha_inicio=None,
        fecha_fin=None,
        estado=None,
        area_id=None,
        usuario_id=None,
        urgencia=None,
        tiene_oc=None,
        pagina=1,
        por_pagina=20,
    ):
        """
        Búsqueda avanzada de requisiciones.

        Args:
            texto_busqueda: Buscar en número requisición o descripción
            fecha_inicio: Filtro fecha desde
            fecha_fin: Filtro fecha hasta
            estado: Estado ('Pendiente', 'Aprobada', 'Rechazada', 'En Compra')
            area_id: ID del área solicitante
            usuario_id: ID del usuario solicitante
            urgencia: Nivel urgencia ('Baja', 'Media', 'Alta', 'Crítica')
            tiene_oc: True/False - si tiene OC asociada
            pagina: Número de página
            por_pagina: Registros por página
        """
        try:
            query = Requisicion.query

            # Búsqueda por texto
            if texto_busqueda:
                texto_lower = f"%{texto_busqueda.lower()}%"
                query = query.filter(
                    or_(
                        func.lower(Requisicion.numero_requisicion).like(texto_lower),
                        (
                            func.lower(Requisicion.descripcion).like(texto_lower)
                            if Requisicion.descripcion
                            else False
                        ),
                    )
                )

            # Filtro por fechas
            if fecha_inicio:
                fecha_inicio = (
                    datetime.fromisoformat(fecha_inicio)
                    if isinstance(fecha_inicio, str)
                    else fecha_inicio
                )
                query = query.filter(Requisicion.fecha_requisicion >= fecha_inicio)

            if fecha_fin:
                fecha_fin = (
                    datetime.fromisoformat(fecha_fin)
                    if isinstance(fecha_fin, str)
                    else fecha_fin
                )
                query = query.filter(Requisicion.fecha_requisicion <= fecha_fin)

            # Filtro por estado
            if estado:
                query = query.filter(Requisicion.estado == estado)

            # Filtro por área
            if area_id:
                query = query.filter(Requisicion.area_id == area_id)

            # Filtro por usuario
            if usuario_id:
                query = query.filter(Requisicion.usuario_id == usuario_id)

            # Filtro por urgencia
            if urgencia:
                query = query.filter(Requisicion.urgencia == urgencia)

            # Filtro por OC
            if tiene_oc is not None:
                if tiene_oc:
                    query = query.filter(Requisicion.orden_compra_id.isnot(None))
                else:
                    query = query.filter(Requisicion.orden_compra_id.is_(None))

            # Paginación
            paginated = query.order_by(Requisicion.fecha_requisicion.desc()).paginate(
                page=pagina, per_page=por_pagina, error_out=False
            )

            return {
                "total": paginated.total,
                "paginas": paginated.pages,
                "pagina_actual": pagina,
                "items": [req.to_dict() for req in paginated.items],
                "por_pagina": por_pagina,
            }

        except Exception as e:
            logger.error(f"Error en búsqueda de requisiciones: {str(e)}")
            return {"error": str(e), "items": []}

    # ==================== BÚSQUEDA DE PRODUCTOS ====================

    @staticmethod
    def buscar_productos(
        texto_busqueda=None,
        categoria_id=None,
        marca_id=None,
        stock_minimo=None,
        stock_maximo=None,
        precio_minimo=None,
        precio_maximo=None,
        activos_solo=True,
        pagina=1,
        por_pagina=20,
    ):
        """
        Búsqueda avanzada de productos.

        Args:
            texto_busqueda: Buscar en nombre, código o descripción
            categoria_id: ID de categoría
            marca_id: ID de marca
            stock_minimo: Stock mínimo disponible
            stock_maximo: Stock máximo disponible
            precio_minimo: Precio unitario mínimo
            precio_maximo: Precio unitario máximo
            activos_solo: Solo productos activos
            pagina: Número de página
            por_pagina: Registros por página
        """
        try:
            query = Producto.query

            # Búsqueda por texto
            if texto_busqueda:
                texto_lower = f"%{texto_busqueda.lower()}%"
                query = query.filter(
                    or_(
                        func.lower(Producto.codigo_producto).like(texto_lower),
                        func.lower(Producto.nombre).like(texto_lower),
                        (
                            func.lower(Producto.descripcion).like(texto_lower)
                            if Producto.descripcion
                            else False
                        ),
                    )
                )

            # Filtro por categoría
            if categoria_id:
                query = query.filter(Producto.categoria_id == categoria_id)

            # Filtro por marca
            if marca_id:
                query = query.filter(Producto.marca_id == marca_id)

            # Filtro por stock
            if stock_minimo is not None:
                query = query.filter(Producto.stock >= stock_minimo)

            if stock_maximo is not None:
                query = query.filter(Producto.stock <= stock_maximo)

            # Filtro por precio
            if precio_minimo is not None:
                query = query.filter(
                    Producto.precio_unitario >= Decimal(str(precio_minimo))
                )

            if precio_maximo is not None:
                query = query.filter(
                    Producto.precio_unitario <= Decimal(str(precio_maximo))
                )

            # Solo activos
            if activos_solo:
                query = query.filter(Producto.activo == True)

            # Paginación
            paginated = query.order_by(Producto.nombre.asc()).paginate(
                page=pagina, per_page=por_pagina, error_out=False
            )

            return {
                "total": paginated.total,
                "paginas": paginated.pages,
                "pagina_actual": pagina,
                "items": [prod.to_dict() for prod in paginated.items],
                "por_pagina": por_pagina,
            }

        except Exception as e:
            logger.error(f"Error en búsqueda de productos: {str(e)}")
            return {"error": str(e), "items": []}

    # ==================== BÚSQUEDA DE PROVEEDORES ====================

    @staticmethod
    def buscar_proveedores(
        texto_busqueda=None,
        ciudad=None,
        pais=None,
        evaluacion_minima=None,
        activos_solo=True,
        pagina=1,
        por_pagina=20,
    ):
        """
        Búsqueda avanzada de proveedores.

        Args:
            texto_busqueda: Buscar en nombre, RUT o contacto
            ciudad: Ciudad del proveedor
            pais: País del proveedor
            evaluacion_minima: Evaluación mínima (0-5)
            activos_solo: Solo proveedores activos
            pagina: Número de página
            por_pagina: Registros por página
        """
        try:
            query = Proveedor.query

            # Búsqueda por texto
            if texto_busqueda:
                texto_lower = f"%{texto_busqueda.lower()}%"
                query = query.filter(
                    or_(
                        func.lower(Proveedor.nombre).like(texto_lower),
                        func.lower(Proveedor.rut).like(texto_lower),
                        (
                            func.lower(Proveedor.contacto).like(texto_lower)
                            if Proveedor.contacto
                            else False
                        ),
                    )
                )

            # Filtro por ciudad
            if ciudad:
                query = query.filter(
                    func.lower(Proveedor.ciudad).like(f"%{ciudad.lower()}%")
                )

            # Filtro por país
            if pais:
                query = query.filter(
                    func.lower(Proveedor.pais).like(f"%{pais.lower()}%")
                )

            # Filtro por evaluación
            if evaluacion_minima is not None:
                query = query.filter(Proveedor.evaluacion >= evaluacion_minima)

            # Solo activos
            if activos_solo:
                query = query.filter(Proveedor.activo == True)

            # Paginación
            paginated = query.order_by(Proveedor.nombre.asc()).paginate(
                page=pagina, per_page=por_pagina, error_out=False
            )

            return {
                "total": paginated.total,
                "paginas": paginated.pages,
                "pagina_actual": pagina,
                "items": [prov.to_dict() for prov in paginated.items],
                "por_pagina": por_pagina,
            }

        except Exception as e:
            logger.error(f"Error en búsqueda de proveedores: {str(e)}")
            return {"error": str(e), "items": []}

    # ==================== BÚSQUEDA DE FACTURAS ====================

    @staticmethod
    def buscar_facturas(
        texto_busqueda=None,
        fecha_inicio=None,
        fecha_fin=None,
        estado=None,
        proveedor_id=None,
        monto_minimo=None,
        monto_maximo=None,
        pagina=1,
        por_pagina=20,
    ):
        """
        Búsqueda avanzada de facturas.

        Args:
            texto_busqueda: Buscar en número factura
            fecha_inicio: Filtro fecha desde
            fecha_fin: Filtro fecha hasta
            estado: Estado ('Pendiente', 'Pagada', 'Cancelada')
            proveedor_id: ID del proveedor
            monto_minimo: Monto mínimo
            monto_maximo: Monto máximo
            pagina: Número de página
            por_pagina: Registros por página
        """
        try:
            query = Factura.query

            # Búsqueda por texto
            if texto_busqueda:
                texto_lower = f"%{texto_busqueda.lower()}%"
                query = query.filter(
                    func.lower(Factura.numero_factura).like(texto_lower)
                )

            # Filtro por fechas
            if fecha_inicio:
                fecha_inicio = (
                    datetime.fromisoformat(fecha_inicio)
                    if isinstance(fecha_inicio, str)
                    else fecha_inicio
                )
                query = query.filter(Factura.fecha_factura >= fecha_inicio)

            if fecha_fin:
                fecha_fin = (
                    datetime.fromisoformat(fecha_fin)
                    if isinstance(fecha_fin, str)
                    else fecha_fin
                )
                query = query.filter(Factura.fecha_factura <= fecha_fin)

            # Filtro por estado
            if estado:
                query = query.filter(Factura.estado == estado)

            # Filtro por proveedor
            if proveedor_id:
                query = query.filter(Factura.proveedor_id == proveedor_id)

            # Filtro por monto
            if monto_minimo is not None:
                query = query.filter(
                    Factura.total_factura >= Decimal(str(monto_minimo))
                )

            if monto_maximo is not None:
                query = query.filter(
                    Factura.total_factura <= Decimal(str(monto_maximo))
                )

            # Paginación
            paginated = query.order_by(Factura.fecha_factura.desc()).paginate(
                page=pagina, per_page=por_pagina, error_out=False
            )

            return {
                "total": paginated.total,
                "paginas": paginated.pages,
                "pagina_actual": pagina,
                "items": [fact.to_dict() for fact in paginated.items],
                "por_pagina": por_pagina,
            }

        except Exception as e:
            logger.error(f"Error en búsqueda de facturas: {str(e)}")
            return {"error": str(e), "items": []}

    # ==================== BÚSQUEDA DE MOVIMIENTOS DE INVENTARIO ====================

    @staticmethod
    def buscar_movimientos_inventario(
        texto_busqueda=None,
        fecha_inicio=None,
        fecha_fin=None,
        tipo_movimiento=None,
        producto_id=None,
        usuario_id=None,
        pagina=1,
        por_pagina=20,
    ):
        """
        Búsqueda avanzada de movimientos de inventario.

        Args:
            texto_busqueda: Buscar en descripción
            fecha_inicio: Filtro fecha desde
            fecha_fin: Filtro fecha hasta
            tipo_movimiento: Tipo ('Entrada', 'Salida', 'Ajuste', 'Devolución')
            producto_id: ID del producto
            usuario_id: ID del usuario
            pagina: Número de página
            por_pagina: Registros por página
        """
        try:
            query = MovimientoInventario.query

            # Búsqueda por texto
            if texto_busqueda:
                texto_lower = f"%{texto_busqueda.lower()}%"
                query = query.filter(
                    func.lower(MovimientoInventario.descripcion).like(texto_lower)
                )

            # Filtro por fechas
            if fecha_inicio:
                fecha_inicio = (
                    datetime.fromisoformat(fecha_inicio)
                    if isinstance(fecha_inicio, str)
                    else fecha_inicio
                )
                query = query.filter(
                    MovimientoInventario.fecha_movimiento >= fecha_inicio
                )

            if fecha_fin:
                fecha_fin = (
                    datetime.fromisoformat(fecha_fin)
                    if isinstance(fecha_fin, str)
                    else fecha_fin
                )
                query = query.filter(MovimientoInventario.fecha_movimiento <= fecha_fin)

            # Filtro por tipo
            if tipo_movimiento:
                query = query.filter(
                    MovimientoInventario.tipo_movimiento == tipo_movimiento
                )

            # Filtro por producto
            if producto_id:
                query = query.filter(MovimientoInventario.producto_id == producto_id)

            # Filtro por usuario
            if usuario_id:
                query = query.filter(MovimientoInventario.usuario_id == usuario_id)

            # Paginación
            paginated = query.order_by(
                MovimientoInventario.fecha_movimiento.desc()
            ).paginate(page=pagina, per_page=por_pagina, error_out=False)

            return {
                "total": paginated.total,
                "paginas": paginated.pages,
                "pagina_actual": pagina,
                "items": [mov.to_dict() for mov in paginated.items],
                "por_pagina": por_pagina,
            }

        except Exception as e:
            logger.error(f"Error en búsqueda de movimientos: {str(e)}")
            return {"error": str(e), "items": []}

    # ==================== ESTADÍSTICAS DE BÚSQUEDA ====================

    @staticmethod
    def obtener_opciones_filtro():
        """
        Obtiene todas las opciones disponibles para los filtros.
        Útil para pre-llenar dropdowns en la UI.
        """
        try:
            return {
                "estados_oc": ["Pendiente", "Aprobada", "Entregada", "Cancelada"],
                "estados_requisicion": [
                    "Pendiente",
                    "Aprobada",
                    "Rechazada",
                    "En Compra",
                ],
                "estados_factura": ["Pendiente", "Pagada", "Cancelada", "Rechazada"],
                "urgencias": ["Baja", "Media", "Alta", "Crítica"],
                "tipos_movimiento": [
                    "Entrada",
                    "Salida",
                    "Ajuste",
                    "Devolución",
                    "Vencimiento",
                ],
                "proveedores": [
                    {"id": p.id, "nombre": p.nombre}
                    for p in Proveedor.query.filter_by(activo=True).all()
                ],
                "categorias": [
                    {"id": c.id, "nombre": c.nombre}
                    for c in db.session.query(
                        db.func.distinct(Producto.categoria_id)
                    ).all()
                ],
            }
        except Exception as e:
            logger.error(f"Error obteniendo opciones de filtro: {str(e)}")
            return {}
