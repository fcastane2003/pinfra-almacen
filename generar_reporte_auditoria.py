#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para generar reporte de auditoría de requisiciones en Excel
con la estructura de un reporte de validación de productos
"""

import sys

sys.path.insert(0, ".")

from app import app, db
from src.models.requisiciones import Requisicion, RequisicionDetalle
from src.models.inventario import MovimientoInventario, Producto
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import pandas as pd


def generar_reporte_auditoria():
    """Genera reporte de auditoría de requisiciones en Excel"""

    with app.app_context():
        # Obtener requisiciones entregadas
        requisiciones = Requisicion.query.filter(
            Requisicion.estado == "Entregada"
        ).all()

        print(f"Procesando {len(requisiciones)} requisiciones...")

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
                        "Validación": validacion,
                        "Observaciones": detalle.observaciones or "",
                    }
                )

        # Crear DataFrame
        df = pd.DataFrame(datos)

        # Generar nombre del archivo con timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_archivo = (
            f"REPORTE_AUDITORIA_REQUISICIONES_{len(requisiciones)}_{timestamp}.xlsx"
        )

        # Escribir a Excel
        df.to_excel(nombre_archivo, index=False, sheet_name="Auditoria")

        # Aplicar estilos
        wb = openpyxl.load_workbook(nombre_archivo)
        ws = wb.active

        # Colores
        header_fill = PatternFill(
            start_color="1F4E78", end_color="1F4E78", fill_type="solid"
        )
        header_font = Font(bold=True, color="FFFFFF", size=11)

        ok_fill = PatternFill(
            start_color="C6EFCE", end_color="C6EFCE", fill_type="solid"
        )
        error_fill = PatternFill(
            start_color="FFC7CE", end_color="FFC7CE", fill_type="solid"
        )
        partial_fill = PatternFill(
            start_color="FFEB9C", end_color="FFEB9C", fill_type="solid"
        )

        border = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin"),
        )

        # Aplicar estilo a encabezados
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(
                horizontal="center", vertical="center", wrap_text=True
            )
            cell.border = border

        # Ajustar ancho de columnas y aplicar estilos a datos
        for col_num, column_title in enumerate(df.columns, 1):
            column_letter = get_column_letter(col_num)
            ws.column_dimensions[column_letter].width = 18

            for row_num in range(2, len(df) + 2):
                cell = ws[f"{column_letter}{row_num}"]
                cell.border = border
                cell.alignment = Alignment(
                    horizontal="left", vertical="center", wrap_text=True
                )

                # Colorear según validación
                if column_title == "Validación":
                    valor = cell.value
                    if valor == "OK":
                        cell.fill = ok_fill
                    elif valor == "FALLO":
                        cell.fill = error_fill
                    elif valor == "PARCIAL":
                        cell.fill = partial_fill
                    cell.alignment = Alignment(horizontal="center", vertical="center")

        # Congelar la primera fila
        ws.freeze_panes = "A2"

        # Guardar
        wb.save(nombre_archivo)

        print(f"\n[OK] Reporte generado exitosamente: {nombre_archivo}")
        print(f"   Total de líneas: {len(df)}")
        print(f"   Requisiciones auditadas: {len(requisiciones)}")

        # Estadísticas
        ok_count = len(df[df["Validación"] == "OK"])
        error_count = len(df[df["Validación"] == "FALLO"])
        partial_count = len(df[df["Validación"] == "PARCIAL"])

        print(f"\n[STATS] Estadísticas:")
        print(f"   OK: {ok_count} ({ok_count/len(df)*100:.1f}%)")
        print(f"   PARCIAL: {partial_count} ({partial_count/len(df)*100:.1f}%)")
        print(f"   FALLO: {error_count} ({error_count/len(df)*100:.1f}%)")


if __name__ == "__main__":
    generar_reporte_auditoria()
