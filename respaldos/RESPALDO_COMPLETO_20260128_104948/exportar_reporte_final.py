#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Exportar reporte final de requisiciones a Excel
"""

from src.models import db, Requisicion
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from datetime import datetime


def exportar_reporte_final():
    """Exporta todas las requisiciones a Excel con formato"""

    # Obtener requisiciones
    from sqlalchemy import desc

    requisiciones = Requisicion.query.order_by(desc(Requisicion.id)).all()

    # Crear workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Requisiciones"

    # Estilos
    header_fill = PatternFill(
        start_color="4472C4", end_color="4472C4", fill_type="solid"
    )
    header_font = Font(bold=True, color="FFFFFF", size=11)
    border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )
    center_alignment = Alignment(horizontal="center", vertical="center")

    # Encabezados
    headers = [
        "ID",
        "Número de Requisición",
        "Fecha de Solicitud",
        "Nombre del Solicitante",
        "Area",
    ]
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col)
        cell.value = header
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = center_alignment
        cell.border = border

    # Ancho de columnas
    ws.column_dimensions["A"].width = 5
    ws.column_dimensions["B"].width = 20
    ws.column_dimensions["C"].width = 18
    ws.column_dimensions["D"].width = 30
    ws.column_dimensions["E"].width = 20

    # Datos
    for row_idx, req in enumerate(requisiciones, 2):
        solicitante_nombre = req.solicitante.nombre if req.solicitante else "N/A"
        from src.models.usuarios import Area

        area_nombre = "N/A"
        if req.solicitante and req.solicitante.area_id:
            area = Area.query.get(req.solicitante.area_id)
            area_nombre = area.nombre if area else "N/A"

        datos = [
            req.id,
            req.numero,
            req.fecha_solicitud.strftime("%Y-%m-%d") if req.fecha_solicitud else "",
            solicitante_nombre,
            area_nombre,
        ]

        for col, valor in enumerate(datos, 1):
            cell = ws.cell(row=row_idx, column=col)
            cell.value = valor
            cell.border = border
            if col == 1:  # ID
                cell.alignment = center_alignment
            elif col == 3:  # Fecha
                cell.alignment = center_alignment

    # Guardar archivo
    output_file = (
        f"Requisiciones_Reporte_Final_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    )
    wb.save(output_file)

    print("EXITO: Reporte exportado a " + output_file)
    print("INFO: Total requisiciones exportadas: " + str(len(requisiciones)))

    return True


if __name__ == "__main__":
    from app import create_app

    app = create_app()
    with app.app_context():
        resultado = exportar_reporte_final()
        exit(0 if resultado else 1)
