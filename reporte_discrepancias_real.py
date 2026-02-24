#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from datetime import datetime
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side

os.environ["FLASK_ENV"] = "production"

from app import app, db
from src.models.inventario import Producto

EXCEL_PATH = r"Archivos Compartidos\REPORTE_DISCREPANCIAS.xlsx"
OUTPUT_PATH = (
    f'REPORTE_DISCREPANCIAS_REAL_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
)

print("\n" + "=" * 120)
print("REPORTE DE DISCREPANCIAS - COMPARATIVA REAL VS SISTEMA")
print("=" * 120)

print("\n[1/3] Leyendo datos del Excel original...")
try:
    wb_original = openpyxl.load_workbook(EXCEL_PATH)
    ws_original = wb_original.active

    datos_excel = {}
    for row_idx in range(2, ws_original.max_row + 1):
        sku = ws_original.cell(row=row_idx, column=1).value
        nombre = ws_original.cell(row=row_idx, column=2).value
        inicial = ws_original.cell(row=row_idx, column=3).value
        oc = ws_original.cell(row=row_idx, column=4).value
        req = ws_original.cell(row=row_idx, column=5).value
        stock_anterior = ws_original.cell(row=row_idx, column=6).value
        stock_real = ws_original.cell(row=row_idx, column=7).value

        if sku and nombre:
            try:
                inicial_num = (
                    float(inicial)
                    if inicial and str(inicial).replace(".", "").isdigit()
                    else 0
                )
                oc_num = float(oc) if oc and str(oc).replace(".", "").isdigit() else 0
                req_num = (
                    float(req) if req and str(req).replace(".", "").isdigit() else 0
                )
            except:
                inicial_num = oc_num = req_num = 0

            datos_excel[sku] = {
                "nombre": nombre,
                "inicial": inicial_num,
                "oc": oc_num,
                "req": req_num,
                "stock_anterior": stock_anterior,
                "stock_real": stock_real,
            }

    print("[OK] {} productos leidos del Excel\n".format(len(datos_excel)))
except Exception as e:
    print("[ERROR] {}".format(str(e)))
    sys.exit(1)

print("[2/3] Analizando discrepancias...")

with app.app_context():
    wb_nuevo = openpyxl.Workbook()
    ws = wb_nuevo.active
    ws.title = "Discrepancias Reales"

    # Estilos
    header_fill = PatternFill(
        start_color="1F4E78", end_color="1F4E78", fill_type="solid"
    )
    header_font = Font(color="FFFFFF", bold=True, size=11)
    ok_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
    discrepancia_fill = PatternFill(
        start_color="FFC7CE", end_color="FFC7CE", fill_type="solid"
    )
    pendiente_fill = PatternFill(
        start_color="FFEB9C", end_color="FFEB9C", fill_type="solid"
    )
    center_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
    left_align = Alignment(horizontal="left", vertical="center", wrap_text=True)
    border = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    # Headers
    headers = [
        "SKU",
        "Nombre Producto",
        "Stock Inicial",
        "OC",
        "Req",
        "Stock Esperado\n(Inicial+OC-Req)",
        "Stock Real\n(Fisico)",
        "Discrepancia",
        "Estado",
    ]

    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.value = header
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = center_align
        cell.border = border

    # Datos
    row_idx = 2
    con_discrepancia = 0
    sin_discrepancia = 0
    pendientes = 0

    for sku in sorted(datos_excel.keys()):
        datos = datos_excel[sku]

        # Calcular stock esperado
        stock_esperado = datos["inicial"] + datos["oc"] - datos["req"]
        stock_real = datos["stock_real"]

        # Determinar estado
        if stock_real == "PENDIENTE":
            estado = "PENDIENTE"
            discrepancia = None
            pendientes += 1
            fill = pendiente_fill
        else:
            try:
                stock_real_num = (
                    float(stock_real)
                    if stock_real and str(stock_real).replace(".", "").isdigit()
                    else 0
                )
                discrepancia = abs(stock_esperado - stock_real_num)

                if discrepancia < 0.01:
                    estado = "OK"
                    sin_discrepancia += 1
                    fill = ok_fill
                else:
                    estado = "DISCREPANCIA"
                    con_discrepancia += 1
                    fill = discrepancia_fill
            except:
                estado = "ERROR"
                discrepancia = None
                fill = None

        # Escribir fila
        ws.cell(row=row_idx, column=1).value = sku
        ws.cell(row=row_idx, column=2).value = datos["nombre"]
        ws.cell(row=row_idx, column=3).value = datos["inicial"]
        ws.cell(row=row_idx, column=4).value = datos["oc"]
        ws.cell(row=row_idx, column=5).value = datos["req"]
        ws.cell(row=row_idx, column=6).value = stock_esperado
        ws.cell(row=row_idx, column=7).value = (
            stock_real if stock_real != "PENDIENTE" else "PENDIENTE"
        )
        ws.cell(row=row_idx, column=8).value = (
            round(discrepancia, 2) if discrepancia is not None else None
        )
        ws.cell(row=row_idx, column=9).value = estado

        # Aplicar estilos
        for col_idx in range(1, 10):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.border = border
            if fill:
                cell.fill = fill
            if col_idx == 2:
                cell.alignment = left_align
            else:
                cell.alignment = center_align

        row_idx += 1

    # Anchos de columna
    ws.column_dimensions["A"].width = 12
    ws.column_dimensions["B"].width = 40
    ws.column_dimensions["C"].width = 13
    ws.column_dimensions["D"].width = 8
    ws.column_dimensions["E"].width = 8
    ws.column_dimensions["F"].width = 16
    ws.column_dimensions["G"].width = 16
    ws.column_dimensions["H"].width = 14
    ws.column_dimensions["I"].width = 15

    # Hoja de Resumen
    ws_resumen = wb_nuevo.create_sheet("Resumen")

    resumen_titulo = ws_resumen.cell(row=1, column=1)
    resumen_titulo.value = "RESUMEN DE DISCREPANCIAS"
    resumen_titulo.font = Font(bold=True, size=14, color="FFFFFF")
    resumen_titulo.fill = header_fill
    ws_resumen.merge_cells("A1:B1")

    resumen_datos = [
        ["", ""],
        ["RESULTADOS DEL ANALISIS", ""],
        ["Productos SIN discrepancia (OK)", sin_discrepancia],
        ["Productos CON discrepancia", con_discrepancia],
        ["Productos PENDIENTE (no recibidos)", pendientes],
        ["TOTAL ANALIZADO", len(datos_excel)],
        ["", ""],
        ["CONCLUSIONES", ""],
    ]

    for row_idx, fila in enumerate(resumen_datos, 2):
        cell1 = ws_resumen.cell(row=row_idx, column=1)
        cell2 = ws_resumen.cell(row=row_idx, column=2)
        cell1.value = fila[0]
        cell2.value = fila[1]
        cell1.border = border
        cell2.border = border

        if fila[0] in ["RESULTADOS DEL ANALISIS", "CONCLUSIONES"]:
            cell1.font = Font(bold=True, size=12)
            cell1.fill = PatternFill(
                start_color="D9E1F2", end_color="D9E1F2", fill_type="solid"
            )
            cell2.fill = PatternFill(
                start_color="D9E1F2", end_color="D9E1F2", fill_type="solid"
            )
        elif isinstance(fila[1], int):
            if fila[0] == "Productos SIN discrepancia (OK)":
                cell2.fill = ok_fill
            elif fila[0] == "Productos CON discrepancia":
                cell2.fill = discrepancia_fill
            elif fila[0] == "Productos PENDIENTE (no recibidos)":
                cell2.fill = pendiente_fill

    # Conclusión
    if con_discrepancia > 0:
        conclusion = "EXISTEN {} DISCREPANCIAS A INVESTIGAR".format(con_discrepancia)
    else:
        conclusion = "NO HAY DISCREPANCIAS - Sistema coincide con inventario fisico"

    ws_resumen.cell(row=10, column=1).value = conclusion
    ws_resumen.cell(row=10, column=1).font = Font(bold=True, size=12, color="FFFFFF")
    ws_resumen.cell(row=10, column=1).fill = (
        header_fill if con_discrepancia == 0 else discrepancia_fill
    )
    ws_resumen.merge_cells("A10:B10")

    ws_resumen.column_dimensions["A"].width = 45
    ws_resumen.column_dimensions["B"].width = 20

    print("[3/3] Guardando reporte...")
    wb_nuevo.save(OUTPUT_PATH)

    print("[OK] Reporte guardado: {}\n".format(OUTPUT_PATH))

    print("=" * 120)
    print("ANALISIS COMPLETADO")
    print("=" * 120)
    print("\nRESULTADOS:\n")
    print("  Productos SIN discrepancia:    {}".format(sin_discrepancia))
    print("  Productos CON discrepancia:    {}".format(con_discrepancia))
    print("  Productos PENDIENTE:           {}".format(pendientes))
    print("  TOTAL:                         {}\n".format(len(datos_excel)))

    if con_discrepancia > 0:
        print(
            "ATENCION: Se encontraron {} productos con discrepancias que requieren investigacion.\n".format(
                con_discrepancia
            )
        )
    else:
        print(
            "EXCELENTE: No hay discrepancias - El sistema coincide con el inventario fisico.\n"
        )
