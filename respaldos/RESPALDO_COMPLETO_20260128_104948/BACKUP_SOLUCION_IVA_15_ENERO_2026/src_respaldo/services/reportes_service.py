"""
Reportes Service - TASK 9
Sistema de Gestión de Almacén PINFRA v2.0

Servicio para generación de reportes en PDF y Excel
Integración con ExcelExportService (TASK 3)
"""

from datetime import datetime, timedelta
from decimal import Decimal
from sqlalchemy import and_, or_
from io import BytesIO
import logging
import json

logger = logging.getLogger(__name__)


class ReportesService:
    """
    Servicio para generación de reportes operacionales

    Soporta:
    - Reportes de Inventario
    - Reportes de Requisiciones
    - Reportes de Compras
    - Reportes de Facturas
    - Reportes por Período
    - Reportes por Área
    - Reportes por Proveedor
    """

    @staticmethod
    def _get_models():
        """Obtener modelos dinámicamente"""
        from src.models import (
            Requisicion,
            OrdenCompra,
            Factura,
            Producto,
            Proveedor,
            MovimientoInventario,
            Usuario,
            Area,
            db,
        )

        return {
            "Requisicion": Requisicion,
            "OrdenCompra": OrdenCompra,
            "Factura": Factura,
            "Producto": Producto,
            "Proveedor": Proveedor,
            "MovimientoInventario": MovimientoInventario,
            "Usuario": Usuario,
            "Area": Area,
            "db": db,
        }

    # ================== REPORTES DE INVENTARIO ==================

    @staticmethod
    def generar_reporte_inventario(area_id=None, filtro_stock="todos"):
        """
        Generar reporte de inventario

        Args:
            area_id: ID del área (opcional)
            filtro_stock: 'todos', 'bajo', 'critico'

        Returns:
            dict con datos del reporte
        """
        try:
            models = ReportesService._get_models()
            Producto = models["Producto"]

            query = Producto.query

            # Filtrar por área si se especifica
            if area_id:
                query = query.filter_by(area_id=area_id)

            # Filtrar por estado de stock
            if filtro_stock == "bajo":
                query = query.filter(Producto.cantidad_actual < Producto.stock_minimo)
            elif filtro_stock == "critico":
                query = query.filter(
                    Producto.cantidad_actual < (Producto.stock_minimo * 0.5)
                )

            productos = query.all()

            datos_reporte = {
                "titulo": "Reporte de Inventario",
                "fecha_generacion": datetime.now().isoformat(),
                "total_productos": len(productos),
                "productos": [],
            }

            total_valor = 0
            total_cantidad = 0

            for prod in productos:
                valor_total = float(prod.cantidad_actual * prod.precio_unitario)
                total_valor += valor_total
                total_cantidad += float(prod.cantidad_actual)

                datos_reporte["productos"].append(
                    {
                        "codigo": prod.codigo,
                        "nombre": prod.nombre,
                        "categoria": prod.categoria.nombre if prod.categoria else "N/A",
                        "cantidad": float(prod.cantidad_actual),
                        "stock_minimo": float(prod.stock_minimo),
                        "precio_unitario": float(prod.precio_unitario),
                        "valor_total": valor_total,
                        "estado": (
                            "Crítico"
                            if prod.cantidad_actual < (prod.stock_minimo * 0.5)
                            else (
                                "Bajo"
                                if prod.cantidad_actual < prod.stock_minimo
                                else "Normal"
                            )
                        ),
                    }
                )

            datos_reporte["total_cantidad"] = total_cantidad
            datos_reporte["total_valor"] = total_valor
            datos_reporte["promedio_valor"] = (
                total_valor / len(productos) if productos else 0
            )

            return datos_reporte

        except Exception as e:
            logger.error(f"Error en generar_reporte_inventario: {e}")
            return {"error": str(e)}

    # ================== REPORTES DE REQUISICIONES ==================

    @staticmethod
    def generar_reporte_requisiciones(
        fecha_inicio=None, fecha_fin=None, estado=None, area_id=None
    ):
        """
        Generar reporte de requisiciones

        Args:
            fecha_inicio: Fecha inicio (YYYY-MM-DD)
            fecha_fin: Fecha fin (YYYY-MM-DD)
            estado: Estado específico
            area_id: ID del área

        Returns:
            dict con datos del reporte
        """
        try:
            models = ReportesService._get_models()
            Requisicion = models["Requisicion"]

            # Valores por defecto (últimos 30 días)
            if not fecha_fin:
                fecha_fin = datetime.now()
            else:
                fecha_fin = datetime.strptime(fecha_fin, "%Y-%m-%d")

            if not fecha_inicio:
                fecha_inicio = fecha_fin - timedelta(days=30)
            else:
                fecha_inicio = datetime.strptime(fecha_inicio, "%Y-%m-%d")

            query = Requisicion.query.filter(
                and_(
                    Requisicion.creado_en >= fecha_inicio,
                    Requisicion.creado_en <= fecha_fin,
                )
            )

            if estado:
                query = query.filter_by(estado=estado)

            if area_id:
                query = query.filter_by(area_id=area_id)

            requisiciones = query.all()

            datos_reporte = {
                "titulo": "Reporte de Requisiciones",
                "fecha_inicio": fecha_inicio.strftime("%Y-%m-%d"),
                "fecha_fin": fecha_fin.strftime("%Y-%m-%d"),
                "fecha_generacion": datetime.now().isoformat(),
                "total": len(requisiciones),
                "requisiciones": [],
            }

            # Agrupar por estado
            por_estado = {}

            for req in requisiciones:
                estado_actual = req.estado
                if estado_actual not in por_estado:
                    por_estado[estado_actual] = 0
                por_estado[estado_actual] += 1

                dias_ciclo = (
                    (req.actualizado_en - req.creado_en).days
                    if req.actualizado_en
                    else 0
                )

                datos_reporte["requisiciones"].append(
                    {
                        "numero": req.numero,
                        "fecha": req.creado_en.strftime("%Y-%m-%d"),
                        "usuario": req.usuario.nombre if req.usuario else "N/A",
                        "area": req.area.nombre if req.area else "N/A",
                        "estado": estado_actual,
                        "total_items": len(req.detalles) if req.detalles else 0,
                        "dias_ciclo": dias_ciclo,
                        "descripcion": (
                            req.descripcion[:50] if req.descripcion else "N/A"
                        ),
                    }
                )

            datos_reporte["por_estado"] = por_estado

            return datos_reporte

        except Exception as e:
            logger.error(f"Error en generar_reporte_requisiciones: {e}")
            return {"error": str(e)}

    # ================== REPORTES DE COMPRAS ==================

    @staticmethod
    def generar_reporte_compras(fecha_inicio=None, fecha_fin=None, proveedor_id=None):
        """
        Generar reporte de órdenes de compra

        Args:
            fecha_inicio: Fecha inicio
            fecha_fin: Fecha fin
            proveedor_id: ID del proveedor

        Returns:
            dict con datos del reporte
        """
        try:
            models = ReportesService._get_models()
            OrdenCompra = models["OrdenCompra"]

            # Valores por defecto
            if not fecha_fin:
                fecha_fin = datetime.now()
            else:
                fecha_fin = datetime.strptime(fecha_fin, "%Y-%m-%d")

            if not fecha_inicio:
                fecha_inicio = fecha_fin - timedelta(days=30)
            else:
                fecha_inicio = datetime.strptime(fecha_inicio, "%Y-%m-%d")

            query = OrdenCompra.query.filter(
                and_(
                    OrdenCompra.creado_en >= fecha_inicio,
                    OrdenCompra.creado_en <= fecha_fin,
                )
            )

            if proveedor_id:
                query = query.filter_by(proveedor_id=proveedor_id)

            ordenes = query.all()

            datos_reporte = {
                "titulo": "Reporte de Órdenes de Compra",
                "fecha_inicio": fecha_inicio.strftime("%Y-%m-%d"),
                "fecha_fin": fecha_fin.strftime("%Y-%m-%d"),
                "fecha_generacion": datetime.now().isoformat(),
                "total_ordenes": len(ordenes),
                "ordenes": [],
            }

            total_monto = 0
            por_estado = {}
            por_proveedor = {}

            for orden in ordenes:
                total_monto += float(orden.monto_total)

                estado = orden.estado
                if estado not in por_estado:
                    por_estado[estado] = 0
                por_estado[estado] += 1

                prov_nombre = orden.proveedor.nombre if orden.proveedor else "N/A"
                if prov_nombre not in por_proveedor:
                    por_proveedor[prov_nombre] = 0
                por_proveedor[prov_nombre] += 1

                datos_reporte["ordenes"].append(
                    {
                        "numero": orden.numero,
                        "fecha": orden.creado_en.strftime("%Y-%m-%d"),
                        "proveedor": prov_nombre,
                        "estado": estado,
                        "monto": float(orden.monto_total),
                        "items": len(orden.detalles) if orden.detalles else 0,
                        "fecha_entrega_esperada": (
                            orden.fecha_entrega_esperada.strftime("%Y-%m-%d")
                            if orden.fecha_entrega_esperada
                            else "N/A"
                        ),
                    }
                )

            datos_reporte["total_monto"] = total_monto
            datos_reporte["promedio_orden"] = (
                total_monto / len(ordenes) if ordenes else 0
            )
            datos_reporte["por_estado"] = por_estado
            datos_reporte["por_proveedor"] = por_proveedor

            return datos_reporte

        except Exception as e:
            logger.error(f"Error en generar_reporte_compras: {e}")
            return {"error": str(e)}

    # ================== REPORTES DE FACTURAS ==================

    @staticmethod
    def generar_reporte_facturas(fecha_inicio=None, fecha_fin=None, estado_pago=None):
        """
        Generar reporte de facturas

        Args:
            fecha_inicio: Fecha inicio
            fecha_fin: Fecha fin
            estado_pago: Estado de pago

        Returns:
            dict con datos del reporte
        """
        try:
            models = ReportesService._get_models()
            Factura = models["Factura"]

            # Valores por defecto
            if not fecha_fin:
                fecha_fin = datetime.now()
            else:
                fecha_fin = datetime.strptime(fecha_fin, "%Y-%m-%d")

            if not fecha_inicio:
                fecha_inicio = fecha_fin - timedelta(days=30)
            else:
                fecha_inicio = datetime.strptime(fecha_inicio, "%Y-%m-%d")

            query = Factura.query.filter(
                and_(Factura.creado_en >= fecha_inicio, Factura.creado_en <= fecha_fin)
            )

            if estado_pago:
                query = query.filter_by(estado_pago=estado_pago)

            facturas = query.all()

            datos_reporte = {
                "titulo": "Reporte de Facturas",
                "fecha_inicio": fecha_inicio.strftime("%Y-%m-%d"),
                "fecha_fin": fecha_fin.strftime("%Y-%m-%d"),
                "fecha_generacion": datetime.now().isoformat(),
                "total_facturas": len(facturas),
                "facturas": [],
            }

            total_monto = 0
            total_pagado = 0
            por_estado = {}

            for factura in facturas:
                total_monto += float(factura.monto_total)
                if factura.estado_pago == "Pagada":
                    total_pagado += float(factura.monto_total)

                estado = factura.estado_pago
                if estado not in por_estado:
                    por_estado[estado] = {"cantidad": 0, "monto": 0}
                por_estado[estado]["cantidad"] += 1
                por_estado[estado]["monto"] += float(factura.monto_total)

                datos_reporte["facturas"].append(
                    {
                        "numero": factura.numero,
                        "fecha": factura.creado_en.strftime("%Y-%m-%d"),
                        "proveedor": (
                            factura.proveedor.nombre if factura.proveedor else "N/A"
                        ),
                        "monto": float(factura.monto_total),
                        "estado_pago": estado,
                        "fecha_vencimiento": (
                            factura.fecha_vencimiento.strftime("%Y-%m-%d")
                            if factura.fecha_vencimiento
                            else "N/A"
                        ),
                        "dias_vencida": (
                            max(0, (datetime.now() - factura.fecha_vencimiento).days)
                            if factura.fecha_vencimiento
                            else 0
                        ),
                    }
                )

            datos_reporte["total_monto"] = total_monto
            datos_reporte["total_pagado"] = total_pagado
            datos_reporte["total_pendiente"] = total_monto - total_pagado
            datos_reporte["por_estado"] = por_estado

            return datos_reporte

        except Exception as e:
            logger.error(f"Error en generar_reporte_facturas: {e}")
            return {"error": str(e)}

    # ================== REPORTES DE MOVIMIENTOS ==================

    @staticmethod
    def generar_reporte_movimientos(
        fecha_inicio=None, fecha_fin=None, producto_id=None, tipo_movimiento=None
    ):
        """
        Generar reporte de movimientos de inventario

        Args:
            fecha_inicio: Fecha inicio
            fecha_fin: Fecha fin
            producto_id: ID del producto
            tipo_movimiento: 'entrada', 'salida', etc.

        Returns:
            dict con datos del reporte
        """
        try:
            models = ReportesService._get_models()
            MovimientoInventario = models["MovimientoInventario"]

            # Valores por defecto
            if not fecha_fin:
                fecha_fin = datetime.now()
            else:
                fecha_fin = datetime.strptime(fecha_fin, "%Y-%m-%d")

            if not fecha_inicio:
                fecha_inicio = fecha_fin - timedelta(days=30)
            else:
                fecha_inicio = datetime.strptime(fecha_inicio, "%Y-%m-%d")

            query = MovimientoInventario.query.filter(
                and_(
                    MovimientoInventario.creado_en >= fecha_inicio,
                    MovimientoInventario.creado_en <= fecha_fin,
                )
            )

            if producto_id:
                query = query.filter_by(producto_id=producto_id)

            if tipo_movimiento:
                query = query.filter_by(tipo=tipo_movimiento)

            movimientos = query.all()

            datos_reporte = {
                "titulo": "Reporte de Movimientos de Inventario",
                "fecha_inicio": fecha_inicio.strftime("%Y-%m-%d"),
                "fecha_fin": fecha_fin.strftime("%Y-%m-%d"),
                "fecha_generacion": datetime.now().isoformat(),
                "total_movimientos": len(movimientos),
                "movimientos": [],
            }

            por_tipo = {}
            total_cantidad = 0

            for mov in movimientos:
                tipo = mov.tipo
                if tipo not in por_tipo:
                    por_tipo[tipo] = 0
                por_tipo[tipo] += 1

                if mov.tipo == "entrada":
                    total_cantidad += float(mov.cantidad)
                else:
                    total_cantidad -= float(mov.cantidad)

                datos_reporte["movimientos"].append(
                    {
                        "fecha": mov.creado_en.strftime("%Y-%m-%d %H:%M"),
                        "producto": mov.producto.nombre if mov.producto else "N/A",
                        "tipo": tipo,
                        "cantidad": float(mov.cantidad),
                        "ubicacion": mov.ubicacion.codigo if mov.ubicacion else "N/A",
                        "usuario": mov.usuario.nombre if mov.usuario else "N/A",
                        "referencia": mov.referencia if mov.referencia else "N/A",
                    }
                )

            datos_reporte["por_tipo"] = por_tipo
            datos_reporte["balance_total"] = total_cantidad

            return datos_reporte

        except Exception as e:
            logger.error(f"Error en generar_reporte_movimientos: {e}")
            return {"error": str(e)}

    # ================== EXPORTAR A EXCEL (integración TASK 3) ==================

    @staticmethod
    def exportar_reporte_excel(tipo_reporte, datos_reporte):
        """
        Exportar reporte a Excel usando ExcelExportService (TASK 3)

        Args:
            tipo_reporte: 'inventario', 'requisiciones', 'compras', etc.
            datos_reporte: dict con datos del reporte

        Returns:
            BytesIO con archivo Excel
        """
        try:
            from src.services.excel_export_service import ExcelExportService

            # Mapeo de tipos de reporte a estructuras Excel
            mapeo = {
                "inventario": ReportesService._preparar_excel_inventario,
                "requisiciones": ReportesService._preparar_excel_requisiciones,
                "compras": ReportesService._preparar_excel_compras,
                "facturas": ReportesService._preparar_excel_facturas,
                "movimientos": ReportesService._preparar_excel_movimientos,
            }

            if tipo_reporte not in mapeo:
                return None

            datos_preparados = mapeo[tipo_reporte](datos_reporte)

            # Usar ExcelExportService para generar
            return ExcelExportService.generar_excel_desde_datos(
                datos_preparados,
                f"Reporte_{tipo_reporte}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            )

        except Exception as e:
            logger.error(f"Error en exportar_reporte_excel: {e}")
            return None

    # ================== MÉTODOS AUXILIARES PARA EXCEL ==================

    @staticmethod
    def _preparar_excel_inventario(datos):
        """Preparar datos de inventario para Excel"""
        columnas = [
            "Código",
            "Nombre",
            "Categoría",
            "Cantidad",
            "Stock Mínimo",
            "Precio",
            "Valor Total",
            "Estado",
        ]
        filas = []

        for prod in datos.get("productos", []):
            filas.append(
                [
                    prod.get("codigo"),
                    prod.get("nombre"),
                    prod.get("categoria"),
                    prod.get("cantidad"),
                    prod.get("stock_minimo"),
                    prod.get("precio_unitario"),
                    prod.get("valor_total"),
                    prod.get("estado"),
                ]
            )

        return {"columnas": columnas, "filas": filas}

    @staticmethod
    def _preparar_excel_requisiciones(datos):
        """Preparar datos de requisiciones para Excel"""
        columnas = [
            "Número",
            "Fecha",
            "Usuario",
            "Área",
            "Estado",
            "Items",
            "Días Ciclo",
            "Descripción",
        ]
        filas = []

        for req in datos.get("requisiciones", []):
            filas.append(
                [
                    req.get("numero"),
                    req.get("fecha"),
                    req.get("usuario"),
                    req.get("area"),
                    req.get("estado"),
                    req.get("total_items"),
                    req.get("dias_ciclo"),
                    req.get("descripcion"),
                ]
            )

        return {"columnas": columnas, "filas": filas}

    @staticmethod
    def _preparar_excel_compras(datos):
        """Preparar datos de compras para Excel"""
        columnas = [
            "Número",
            "Fecha",
            "Proveedor",
            "Estado",
            "Monto",
            "Items",
            "Fecha Entrega",
        ]
        filas = []

        for orden in datos.get("ordenes", []):
            filas.append(
                [
                    orden.get("numero"),
                    orden.get("fecha"),
                    orden.get("proveedor"),
                    orden.get("estado"),
                    orden.get("monto"),
                    orden.get("items"),
                    orden.get("fecha_entrega_esperada"),
                ]
            )

        return {"columnas": columnas, "filas": filas}

    @staticmethod
    def _preparar_excel_facturas(datos):
        """Preparar datos de facturas para Excel"""
        columnas = [
            "Número",
            "Fecha",
            "Proveedor",
            "Monto",
            "Estado Pago",
            "Fecha Vencimiento",
            "Días Vencida",
        ]
        filas = []

        for fact in datos.get("facturas", []):
            filas.append(
                [
                    fact.get("numero"),
                    fact.get("fecha"),
                    fact.get("proveedor"),
                    fact.get("monto"),
                    fact.get("estado_pago"),
                    fact.get("fecha_vencimiento"),
                    fact.get("dias_vencida"),
                ]
            )

        return {"columnas": columnas, "filas": filas}

    @staticmethod
    def _preparar_excel_movimientos(datos):
        """Preparar datos de movimientos para Excel"""
        columnas = [
            "Fecha",
            "Producto",
            "Tipo",
            "Cantidad",
            "Ubicación",
            "Usuario",
            "Referencia",
        ]
        filas = []

        for mov in datos.get("movimientos", []):
            filas.append(
                [
                    mov.get("fecha"),
                    mov.get("producto"),
                    mov.get("tipo"),
                    mov.get("cantidad"),
                    mov.get("ubicacion"),
                    mov.get("usuario"),
                    mov.get("referencia"),
                ]
            )

        return {"columnas": columnas, "filas": filas}

    # ================== ANÁLISIS Y ESTADÍSTICAS ==================

    @staticmethod
    def obtener_estadisticas_reporte(tipo_reporte, datos_reporte):
        """
        Obtener estadísticas resumidas del reporte

        Args:
            tipo_reporte: Tipo de reporte
            datos_reporte: Datos del reporte

        Returns:
            dict con estadísticas
        """
        try:
            if tipo_reporte == "inventario":
                return {
                    "total_productos": datos_reporte.get("total_productos"),
                    "total_valor": datos_reporte.get("total_valor"),
                    "promedio_valor": datos_reporte.get("promedio_valor"),
                    "total_cantidad": datos_reporte.get("total_cantidad"),
                }

            elif tipo_reporte == "requisiciones":
                return {
                    "total_requisiciones": datos_reporte.get("total"),
                    "por_estado": datos_reporte.get("por_estado", {}),
                    "fecha_inicio": datos_reporte.get("fecha_inicio"),
                    "fecha_fin": datos_reporte.get("fecha_fin"),
                }

            elif tipo_reporte == "compras":
                return {
                    "total_ordenes": datos_reporte.get("total_ordenes"),
                    "total_monto": datos_reporte.get("total_monto"),
                    "promedio_orden": datos_reporte.get("promedio_orden"),
                    "por_estado": datos_reporte.get("por_estado", {}),
                    "por_proveedor": datos_reporte.get("por_proveedor", {}),
                }

            elif tipo_reporte == "facturas":
                return {
                    "total_facturas": datos_reporte.get("total_facturas"),
                    "total_monto": datos_reporte.get("total_monto"),
                    "total_pagado": datos_reporte.get("total_pagado"),
                    "total_pendiente": datos_reporte.get("total_pendiente"),
                    "por_estado": datos_reporte.get("por_estado", {}),
                }

            return {}

        except Exception as e:
            logger.error(f"Error en obtener_estadisticas_reporte: {e}")
            return {}
