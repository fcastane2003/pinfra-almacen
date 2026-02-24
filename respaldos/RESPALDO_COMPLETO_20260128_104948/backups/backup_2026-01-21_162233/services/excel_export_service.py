"""
Servicio para exportar datos a archivos Excel con formato profesional
"""

from datetime import datetime
from decimal import Decimal
from io import BytesIO
import logging

try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False
    logging.warning("openpyxl no está instalado. Instálalo con: pip install openpyxl")

from ..models import (
    OrdenCompra,
    Requisicion,
    Producto,
    Proveedor,
    Factura,
    MovimientoInventario,
)

logger = logging.getLogger(__name__)


class ExcelExportService:
    """Servicio centralizado para exportar datos a Excel con formato profesional"""

    # Colores corporativos (RGB)
    COLOR_HEADER = "1F4E78"  # Azul oscuro
    COLOR_ALT_ROW = "D9E1F2"  # Azul muy claro
    COLOR_TOTAL = "FFC7CE"  # Rosa para totales
    COLOR_SUCCESS = "C6EFCE"  # Verde para estados positivos

    @staticmethod
    def _crear_workbook_base(titulo):
        """Crea un workbook con estilo base"""
        if not OPENPYXL_AVAILABLE:
            return None

        wb = Workbook()
        ws = wb.active
        ws.title = "Datos"

        # Añadir título
        ws["A1"] = titulo
        ws["A1"].font = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
        ws["A1"].fill = PatternFill(
            start_color=ExcelExportService.COLOR_HEADER,
            end_color=ExcelExportService.COLOR_HEADER,
            fill_type="solid",
        )
        ws.merge_cells("A1:H1")
        ws["A1"].alignment = Alignment(horizontal="center", vertical="center")

        # Espaciado
        ws.append([])

        return wb, ws

    @staticmethod
    def _aplicar_estilos_encabezado(ws, num_columnas):
        """Aplica estilos a la fila de encabezado"""
        header_fill = PatternFill(
            start_color=ExcelExportService.COLOR_HEADER,
            end_color=ExcelExportService.COLOR_HEADER,
            fill_type="solid",
        )
        header_font = Font(bold=True, color="FFFFFF", name="Calibri", size=11)
        border = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin"),
        )

        for col in range(1, num_columnas + 1):
            cell = ws.cell(row=3, column=col)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(
                horizontal="center", vertical="center", wrap_text=True
            )
            cell.border = border

    @staticmethod
    def _aplicar_estilos_datos(ws, inicio_fila, fin_fila, num_columnas):
        """Aplica estilos a las filas de datos"""
        border = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin"),
        )

        for fila in range(inicio_fila, fin_fila + 1):
            # Alternar colores
            if (fila - inicio_fila) % 2 == 0:
                fill = PatternFill(
                    start_color=ExcelExportService.COLOR_ALT_ROW,
                    end_color=ExcelExportService.COLOR_ALT_ROW,
                    fill_type="solid",
                )
            else:
                fill = PatternFill(fill_type=None)

            for col in range(1, num_columnas + 1):
                cell = ws.cell(row=fila, column=col)
                cell.fill = fill
                cell.border = border
                cell.alignment = Alignment(horizontal="left", vertical="center")

                # Formato para números y fechas
                if isinstance(cell.value, (int, float, Decimal)):
                    cell.number_format = (
                        "#,##0.00" if isinstance(cell.value, (float, Decimal)) else "0"
                    )
                    cell.alignment = Alignment(horizontal="right", vertical="center")
                elif isinstance(cell.value, datetime):
                    cell.number_format = "YYYY-MM-DD"
                    cell.alignment = Alignment(horizontal="center", vertical="center")

    @staticmethod
    def _ajustar_ancho_columnas(ws, num_columnas):
        """Ajusta automáticamente el ancho de columnas"""
        for col in range(1, num_columnas + 1):
            max_length = 0
            column_letter = get_column_letter(col)

            for row in ws.iter_rows(min_col=col, max_col=col):
                try:
                    if row[0].value:
                        max_length = max(max_length, len(str(row[0].value)))
                except:
                    pass

            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width

    @staticmethod
    def exportar_ordenes_compra(filtros=None):
        """
        Exporta órdenes de compra a Excel

        Args:
            filtros: Dict con filtros opcionales {estado, proveedor_id, fecha_inicio, fecha_fin}

        Returns:
            BytesIO object con el archivo Excel, o None si hay error
        """
        try:
            if not OPENPYXL_AVAILABLE:
                logger.error("openpyxl no disponible")
                return None

            # Obtener datos
            query = OrdenCompra.query

            if filtros:
                if filtros.get("estado"):
                    query = query.filter_by(estado=filtros["estado"])
                if filtros.get("proveedor_id"):
                    query = query.filter_by(proveedor_id=filtros["proveedor_id"])
                if filtros.get("fecha_inicio"):
                    query = query.filter(
                        OrdenCompra.fecha_oc >= filtros["fecha_inicio"]
                    )
                if filtros.get("fecha_fin"):
                    query = query.filter(OrdenCompra.fecha_oc <= filtros["fecha_fin"])

            ordenes = query.order_by(OrdenCompra.fecha_oc.desc()).all()

            # Crear workbook
            wb, ws = ExcelExportService._crear_workbook_base(
                f"ÓRDENES DE COMPRA - {datetime.now().strftime('%d/%m/%Y')}"
            )

            # Encabezados
            encabezados = [
                "Número OC",
                "Fecha",
                "Proveedor",
                "Usuario",
                "Total ($)",
                "Estado",
                "Descripción",
                "Observaciones",
            ]
            ws.append(encabezados)

            # Aplicar estilos encabezado
            ExcelExportService._aplicar_estilos_encabezado(ws, len(encabezados))

            # Datos
            inicio_fila = 4
            for idx, oc in enumerate(ordenes, start=4):
                proveedor_nombre = oc.proveedor.nombre if oc.proveedor else "N/A"
                usuario_nombre = oc.usuario.nombre if oc.usuario else "N/A"

                ws.append(
                    [
                        oc.numero_oc,
                        oc.fecha_oc,
                        proveedor_nombre,
                        usuario_nombre,
                        float(oc.monto_total) if oc.monto_total else 0,
                        oc.estado,
                        oc.descripcion or "",
                        oc.observaciones or "",
                    ]
                )

            # Aplicar estilos datos
            if ordenes:
                ExcelExportService._aplicar_estilos_datos(
                    ws, inicio_fila, len(ordenes) + 3, len(encabezados)
                )

                # Fila de totales
                fila_total = len(ordenes) + 4
                ws.cell(row=fila_total, column=1).value = "TOTAL"
                ws.cell(row=fila_total, column=1).font = Font(bold=True)
                ws.cell(row=fila_total, column=5).value = (
                    f"=SUM(E4:E{len(ordenes) + 3})"
                )
                ws.cell(row=fila_total, column=5).font = Font(bold=True)
                ws.cell(row=fila_total, column=5).fill = PatternFill(
                    start_color=ExcelExportService.COLOR_TOTAL,
                    end_color=ExcelExportService.COLOR_TOTAL,
                    fill_type="solid",
                )

            # Ajustar columnas
            ExcelExportService._ajustar_ancho_columnas(ws, len(encabezados))

            # Guardar a BytesIO
            output = BytesIO()
            wb.save(output)
            output.seek(0)

            logger.info(f"Exportadas {len(ordenes)} órdenes de compra a Excel")
            return output

        except Exception as e:
            logger.error(f"Error exportando órdenes: {str(e)}")
            return None

    @staticmethod
    def exportar_requisiciones(filtros=None):
        """
        Exporta requisiciones a Excel

        Args:
            filtros: Dict con filtros opcionales {estado, area_id, usuario_id}

        Returns:
            BytesIO object con el archivo Excel
        """
        try:
            if not OPENPYXL_AVAILABLE:
                logger.error("openpyxl no disponible")
                return None

            # Obtener datos
            query = Requisicion.query

            if filtros:
                if filtros.get("estado"):
                    query = query.filter_by(estado=filtros["estado"])
                if filtros.get("area_id"):
                    query = query.filter_by(area_id=filtros["area_id"])
                if filtros.get("usuario_id"):
                    query = query.filter_by(usuario_id=filtros["usuario_id"])

            requisiciones = query.order_by(Requisicion.fecha_creacion.desc()).all()

            # Crear workbook
            wb, ws = ExcelExportService._crear_workbook_base(
                f"REQUISICIONES - {datetime.now().strftime('%d/%m/%Y')}"
            )

            # Encabezados
            encabezados = [
                "Número",
                "Fecha",
                "Área",
                "Usuario",
                "Urgencia",
                "Estado",
                "Descripción",
                "Tiene OC",
            ]
            ws.append(encabezados)

            # Aplicar estilos encabezado
            ExcelExportService._aplicar_estilos_encabezado(ws, len(encabezados))

            # Datos
            inicio_fila = 4
            for idx, req in enumerate(requisiciones, start=4):
                area_nombre = req.area.nombre if req.area else "N/A"
                usuario_nombre = req.usuario.nombre if req.usuario else "N/A"
                tiene_oc = "SÍ" if req.orden_compra_id else "NO"

                ws.append(
                    [
                        req.numero_requisicion,
                        req.fecha_creacion,
                        area_nombre,
                        usuario_nombre,
                        req.urgencia,
                        req.estado,
                        req.descripcion or "",
                        tiene_oc,
                    ]
                )

            # Aplicar estilos datos
            if requisiciones:
                ExcelExportService._aplicar_estilos_datos(
                    ws, inicio_fila, len(requisiciones) + 3, len(encabezados)
                )

            # Ajustar columnas
            ExcelExportService._ajustar_ancho_columnas(ws, len(encabezados))

            # Guardar a BytesIO
            output = BytesIO()
            wb.save(output)
            output.seek(0)

            logger.info(f"Exportadas {len(requisiciones)} requisiciones a Excel")
            return output

        except Exception as e:
            logger.error(f"Error exportando requisiciones: {str(e)}")
            return None

    @staticmethod
    def exportar_productos(filtros=None):
        """
        Exporta productos a Excel

        Args:
            filtros: Dict con filtros opcionales {categoria_id, activos_solo}

        Returns:
            BytesIO object con el archivo Excel
        """
        try:
            if not OPENPYXL_AVAILABLE:
                logger.error("openpyxl no disponible")
                return None

            # Obtener datos
            query = Producto.query

            if filtros:
                if filtros.get("categoria_id"):
                    query = query.filter_by(categoria_id=filtros["categoria_id"])
                if filtros.get("activos_solo", False):
                    query = query.filter_by(activo=True)

            productos = query.order_by(Producto.nombre).all()

            # Crear workbook
            wb, ws = ExcelExportService._crear_workbook_base(
                f"INVENTARIO DE PRODUCTOS - {datetime.now().strftime('%d/%m/%Y')}"
            )

            # Encabezados
            encabezados = [
                "Código",
                "Nombre",
                "Categoría",
                "Marca",
                "Stock Actual",
                "Stock Mínimo",
                "Precio Unitario ($)",
                "Activo",
            ]
            ws.append(encabezados)

            # Aplicar estilos encabezado
            ExcelExportService._aplicar_estilos_encabezado(ws, len(encabezados))

            # Datos
            inicio_fila = 4
            valor_inventario_total = Decimal("0")

            for idx, prod in enumerate(productos, start=4):
                categoria_nombre = prod.categoria.nombre if prod.categoria else "N/A"
                marca_nombre = prod.marca if prod.marca else "N/A"
                activo_texto = "SÍ" if prod.activo else "NO"
                precio = float(prod.precio_unitario) if prod.precio_unitario else 0
                valor_inventario_total += Decimal(str(precio)) * Decimal(
                    str(prod.stock_actual or 0)
                )

                ws.append(
                    [
                        prod.codigo_producto,
                        prod.nombre,
                        categoria_nombre,
                        marca_nombre,
                        prod.stock_actual or 0,
                        prod.stock_minimo or 0,
                        precio,
                        activo_texto,
                    ]
                )

            # Aplicar estilos datos
            if productos:
                ExcelExportService._aplicar_estilos_datos(
                    ws, inicio_fila, len(productos) + 3, len(encabezados)
                )

                # Fila de valor total
                fila_total = len(productos) + 4
                ws.cell(row=fila_total, column=1).value = "VALOR TOTAL INVENTARIO"
                ws.cell(row=fila_total, column=1).font = Font(bold=True)
                ws.cell(row=fila_total, column=7).value = float(valor_inventario_total)
                ws.cell(row=fila_total, column=7).font = Font(bold=True)
                ws.cell(row=fila_total, column=7).fill = PatternFill(
                    start_color=ExcelExportService.COLOR_SUCCESS,
                    end_color=ExcelExportService.COLOR_SUCCESS,
                    fill_type="solid",
                )

            # Ajustar columnas
            ExcelExportService._ajustar_ancho_columnas(ws, len(encabezados))

            # Guardar a BytesIO
            output = BytesIO()
            wb.save(output)
            output.seek(0)

            logger.info(f"Exportados {len(productos)} productos a Excel")
            return output

        except Exception as e:
            logger.error(f"Error exportando productos: {str(e)}")
            return None
