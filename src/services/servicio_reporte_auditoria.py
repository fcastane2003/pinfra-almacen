"""
Servicio para generación de reportes de auditoría de requisiciones

Permite generar reportes en Excel con auditoría de descuentos de inventario
con filtros por rango de número de requisición
"""

from src.models.requisiciones import Requisicion, RequisicionDetalle
from src.models.inventario import MovimientoInventario, Producto
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import pandas as pd
import os


class ServicioReporteAuditoria:
    """Servicio para reportes de auditoría de requisiciones"""

    RUTA_REPORTES = "reportes_generados"

    @staticmethod
    def _asegurar_directorio():
        """Asegura que el directorio de reportes existe"""
        if not os.path.exists(ServicioReporteAuditoria.RUTA_REPORTES):
            os.makedirs(ServicioReporteAuditoria.RUTA_REPORTES)

    @staticmethod
    def generar_reporte_auditoria(numero_inicio=None, numero_fin=None, completar=False):
        """
        Genera reporte de auditoría de requisiciones en Excel

        Args:
            numero_inicio: Número de requisición inicial (opcional)
            numero_fin: Número de requisición final (opcional)
            completar: Si True, genera reporte completo

        Returns:
            dict con información del reporte generado
        """
        try:
            ServicioReporteAuditoria._asegurar_directorio()

            # Obtener requisiciones entregadas
            query = Requisicion.query.filter(Requisicion.estado == "Entregada")

            # Filtrar por rango de ID si se especifica
            if numero_inicio and numero_fin:
                query = query.filter(
                    Requisicion.id >= numero_inicio,
                    Requisicion.id <= numero_fin,
                )
            elif numero_inicio:
                query = query.filter(Requisicion.id >= numero_inicio)
            elif numero_fin:
                query = query.filter(Requisicion.id <= numero_fin)

            requisiciones = query.all()

            if not requisiciones:
                return {
                    "error": "No se encontraron requisiciones con los criterios especificados",
                    "status": "no_data",
                }

            # Preparar datos para el reporte
            datos = []

            for idx, req in enumerate(requisiciones, 1):
                # Obtener detalles de la requisición
                detalles = RequisicionDetalle.query.filter(
                    RequisicionDetalle.requisicion_id == req.id
                ).all()

                for detalle in detalles:
                    producto = Producto.query.get(detalle.producto_id)

                    # Obtener movimientos de inventario para este detalle
                    movimientos = MovimientoInventario.query.filter(
                        MovimientoInventario.referencia_id == req.id,
                        MovimientoInventario.referencia_tipo == "requisicion",
                        MovimientoInventario.producto_id == detalle.producto_id,
                    ).all()

                    cantidad_descontada = sum(
                        m.cantidad for m in movimientos if m.tipo == "SALIDA"
                    )

                    # Determinar estado del descuento
                    if cantidad_descontada == 0:
                        estado_descuento = "Sin descuento"
                        validacion = "FALLO"
                    elif cantidad_descontada == detalle.cantidad_entregada:
                        estado_descuento = "Correcto"
                        validacion = "OK"
                    else:
                        estado_descuento = "Descuento parcial"
                        validacion = "PARCIAL"

                    # Agregar fila al reporte
                    datos.append(
                        {
                            "ID": idx,
                            "Requisicion": req.numero,
                            "Fecha Solicitud": (
                                req.fecha_solicitud.strftime("%Y-%m-%d")
                                if req.fecha_solicitud
                                else ""
                            ),
                            "Fecha Entrega": (
                                req.fecha_entrega.strftime("%Y-%m-%d")
                                if req.fecha_entrega
                                else ""
                            ),
                            "Estado Req": req.estado,
                            "Producto SKU": producto.sku if producto else "",
                            "Producto Nombre": producto.nombre if producto else "",
                            "Cantidad Solicitada": detalle.cantidad_solicitada,
                            "Cantidad Entregada": detalle.cantidad_entregada,
                            "Cantidad Descontada": cantidad_descontada,
                            "Estado Descuento": estado_descuento,
                            "Validacion": validacion,
                            "Observaciones": detalle.observaciones or "",
                        }
                    )

            # Crear DataFrame
            df = pd.DataFrame(datos)

            # Generar nombre del archivo con timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            rango_info = "COMPLETO"
            if numero_inicio and numero_fin:
                rango_info = f"{numero_inicio}_A_{numero_fin}"
            elif numero_inicio:
                rango_info = f"DESDE_{numero_inicio}"
            elif numero_fin:
                rango_info = f"HASTA_{numero_fin}"

            nombre_archivo = (
                f"REPORTE_AUDITORIA_REQUISICIONES_{rango_info}_{timestamp}.xlsx"
            )
            ruta_archivo = os.path.join(
                ServicioReporteAuditoria.RUTA_REPORTES, nombre_archivo
            )

            # Crear workbook con pandas
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Auditoria Requisiciones"

            # Agregar encabezados
            columnas = list(df.columns)
            for col_num, column_title in enumerate(columnas, 1):
                cell = ws.cell(row=1, column=col_num)
                cell.value = column_title

                # Estilos del encabezado
                cell.font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
                cell.fill = PatternFill(
                    start_color="1F4E78", end_color="1F4E78", fill_type="solid"
                )
                cell.alignment = Alignment(
                    horizontal="center", vertical="center", wrap_text=True
                )

            # Agregar datos
            thin_border = Border(
                left=Side(style="thin"),
                right=Side(style="thin"),
                top=Side(style="thin"),
                bottom=Side(style="thin"),
            )

            for row_num, row_data in enumerate(df.values, 2):
                validacion = row_data[11]  # Índice de columna Validación

                # Color según validación
                if validacion == "OK":
                    color_fondo = "C6EFCE"
                elif validacion == "PARCIAL":
                    color_fondo = "FFEB9C"
                else:  # FALLO
                    color_fondo = "FFC7CE"

                for col_num, cell_value in enumerate(row_data, 1):
                    cell = ws.cell(row=row_num, column=col_num)
                    cell.value = cell_value
                    cell.border = thin_border
                    cell.alignment = Alignment(
                        horizontal="left", vertical="center", wrap_text=True
                    )

                    # Aplicar color a la columna de validación
                    if col_num == 12:  # Columna Validación
                        cell.fill = PatternFill(
                            start_color=color_fondo,
                            end_color=color_fondo,
                            fill_type="solid",
                        )

            # Ajustar anchos de columna
            for col_num, column_title in enumerate(columnas, 1):
                ws.column_dimensions[get_column_letter(col_num)].width = 18

            # Congelar la primera fila
            ws.freeze_panes = "A2"

            # Guardar
            wb.save(ruta_archivo)

            # Calcular estadísticas
            ok_count = len(df[df["Validacion"] == "OK"])
            error_count = len(df[df["Validacion"] == "FALLO"])
            partial_count = len(df[df["Validacion"] == "PARCIAL"])

            return {
                "status": "success",
                "archivo": nombre_archivo,
                "ruta": ruta_archivo,
                "tamaño_bytes": os.path.getsize(ruta_archivo),
                "total_lineas": len(df),
                "total_requisiciones": len(requisiciones),
                "estadisticas": {
                    "ok": ok_count,
                    "ok_porcentaje": round(ok_count / len(df) * 100, 1),
                    "parcial": partial_count,
                    "parcial_porcentaje": round(partial_count / len(df) * 100, 1),
                    "fallo": error_count,
                    "fallo_porcentaje": round(error_count / len(df) * 100, 1),
                },
                "filtros": {
                    "numero_inicio": numero_inicio,
                    "numero_fin": numero_fin,
                    "completo": completar,
                },
                "timestamp": timestamp,
            }

        except Exception as e:
            return {"status": "error", "error": str(e)}

    @staticmethod
    def obtener_lista_reportes():
        """Obtiene lista de reportes generados"""
        try:
            ServicioReporteAuditoria._asegurar_directorio()

            reportes = []
            if os.path.exists(ServicioReporteAuditoria.RUTA_REPORTES):
                for archivo in os.listdir(ServicioReporteAuditoria.RUTA_REPORTES):
                    if archivo.endswith(".xlsx"):
                        ruta_completa = os.path.join(
                            ServicioReporteAuditoria.RUTA_REPORTES, archivo
                        )
                        reportes.append(
                            {
                                "nombre": archivo,
                                "tamaño_bytes": os.path.getsize(ruta_completa),
                                "fecha_creacion": datetime.fromtimestamp(
                                    os.path.getctime(ruta_completa)
                                ).strftime("%Y-%m-%d %H:%M:%S"),
                            }
                        )

            reportes.sort(
                key=lambda x: x["fecha_creacion"], reverse=True
            )  # Más recientes primero

            return {"status": "success", "reportes": reportes, "total": len(reportes)}

        except Exception as e:
            return {"status": "error", "error": str(e)}
