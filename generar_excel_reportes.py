#!/usr/bin/env python3
"""
Genera 3 reportes en formato Excel separados:
1. REPORTE_1_INVENTARIO_INICIAL.xlsx
2. REPORTE_2_OC_FACTURA_INGRESADAS.xlsx
3. REPORTE_3_REQUISICIONES_ENTREGADAS.xlsx
"""

import sqlite3
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

# Estilos
header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
header_font = Font(bold=True, color="FFFFFF", size=11)
title_fill = PatternFill(start_color="203864", end_color="203864", fill_type="solid")
title_font = Font(bold=True, color="FFFFFF", size=14)
total_fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
total_font = Font(bold=True, size=11)
border = Border(
    left=Side(style="thin"),
    right=Side(style="thin"),
    top=Side(style="thin"),
    bottom=Side(style="thin"),
)


def auto_adjust_columns(ws):
    """Ajusta el ancho de las columnas automáticamente"""
    for column in ws.columns:
        max_length = 0
        column_letter = get_column_letter(column[0].column)
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width


# ============================================================================
# REPORTE 1: INVENTARIO INICIAL
# ============================================================================
print("Generando REPORTE 1: Inventario Inicial...")

wb1 = Workbook()
ws1 = wb1.active
ws1.title = "Inventario Inicial"

# Título
ws1["A1"] = "INVENTARIO INICIAL - COMO INICIAN LOS PRODUCTOS"
ws1["A1"].font = title_font
ws1["A1"].fill = title_fill
ws1.merge_cells("A1:D1")
ws1["A1"].alignment = Alignment(horizontal="center", vertical="center")
ws1.row_dimensions[1].height = 25

# Fecha
ws1["A2"] = f"Fecha de reporte: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}"
ws1["A2"].font = Font(italic=True, size=10)
ws1.row_dimensions[2].height = 15

# Información OC-INICIAL
cursor.execute(
    "SELECT id, numero FROM ordenes_compra WHERE numero LIKE '%Inicial%' OR numero = 'OC-INICIAL' LIMIT 1"
)
oc_inicial = cursor.fetchone()
row = 4
if oc_inicial:
    oc_id, oc_num = oc_inicial
    cursor.execute("SELECT COUNT(*) FROM lotes WHERE orden_compra_id = ?", (oc_id,))
    cant_lotes = cursor.fetchone()[0]
    ws1[f"A{row}"] = f"OC INICIAL: {oc_num}"
    ws1[f"A{row}"].font = Font(bold=True)
    row += 1
    ws1[f"A{row}"] = f"Lotes asociados: {cant_lotes}"
    row += 2

# Encabezados
headers = ["ID", "PRODUCTO", "CANTIDAD INICIAL", "COSTO UNITARIO"]
for col, header in enumerate(headers, 1):
    cell = ws1.cell(row=row, column=col)
    cell.value = header
    cell.font = header_font
    cell.fill = header_fill
    cell.border = border
    cell.alignment = Alignment(horizontal="center", vertical="center")

row += 1

# Datos
cursor.execute(
    """
    SELECT p.id, p.nombre,
           SUM(CAST(l.cantidad_inicial AS FLOAT)) as total,
           AVG(CAST(l.costo_unitario AS FLOAT)) as costo
    FROM productos p
    LEFT JOIN lotes l ON p.id = l.producto_id
    GROUP BY p.id
    ORDER BY p.nombre
"""
)

data1 = cursor.fetchall()
total_ini = 0
for pid, pnom, pcant, pcost in data1:
    if pcant is None:
        pcant = 0
    if pcost is None:
        pcost = 0
    pcant, pcost = float(pcant), float(pcost)
    total_ini += pcant

    ws1.cell(row=row, column=1).value = pid
    ws1.cell(row=row, column=2).value = pnom
    ws1.cell(row=row, column=3).value = pcant
    ws1.cell(row=row, column=4).value = pcost

    for col in range(1, 5):
        cell = ws1.cell(row=row, column=col)
        cell.border = border
        if col in [3, 4]:
            cell.number_format = "#,##0.00"

    row += 1

# Total
ws1.cell(row=row, column=1).value = "TOTAL"
ws1.cell(row=row, column=1).font = total_font
ws1.cell(row=row, column=1).fill = total_fill
ws1.cell(row=row, column=2).fill = total_fill
ws1.cell(row=row, column=3).value = total_ini
ws1.cell(row=row, column=3).font = total_font
ws1.cell(row=row, column=3).fill = total_fill
ws1.cell(row=row, column=3).number_format = "#,##0.00"
ws1.cell(row=row, column=4).fill = total_fill

for col in range(1, 5):
    ws1.cell(row=row, column=col).border = border

auto_adjust_columns(ws1)
wb1.save("REPORTE_1_INVENTARIO_INICIAL.xlsx")
print("  OK - REPORTE_1_INVENTARIO_INICIAL.xlsx")

# ============================================================================
# REPORTE 2: OC/FACTURA
# ============================================================================
print("Generando REPORTE 2: OC/Factura...")

wb2 = Workbook()
ws2 = wb2.active
ws2.title = "OC Factura"

# Título
ws2["A1"] = "OC/FACTURA - PRODUCTOS INGRESADOS POR COMPRAS"
ws2["A1"].font = title_font
ws2["A1"].fill = title_fill
ws2.merge_cells("A1:D1")
ws2["A1"].alignment = Alignment(horizontal="center", vertical="center")
ws2.row_dimensions[1].height = 25

# Fecha
ws2["A2"] = f"Fecha de reporte: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}"
ws2["A2"].font = Font(italic=True, size=10)
ws2.row_dimensions[2].height = 15

# Contar OC y lotes
cursor.execute("SELECT COUNT(*) FROM ordenes_compra WHERE numero != 'OC-INICIAL'")
cant_oc = cursor.fetchone()[0]
cursor.execute("SELECT COUNT(*) FROM lotes")
cant_lotes_total = cursor.fetchone()[0]

row = 4
ws2[f"A{row}"] = f"Total OC/Facturas: {cant_oc}"
ws2[f"A{row}"].font = Font(bold=True)
row += 1
ws2[f"A{row}"] = f"Total lotes creados: {cant_lotes_total}"
row += 2

# Encabezados
for col, header in enumerate(headers, 1):
    cell = ws2.cell(row=row, column=col)
    cell.value = header
    cell.font = header_font
    cell.fill = header_fill
    cell.border = border
    cell.alignment = Alignment(horizontal="center", vertical="center")

row += 1

# Datos
cursor.execute(
    """
    SELECT p.id, p.nombre,
           SUM(CAST(l.cantidad_inicial AS FLOAT)) as total,
           AVG(CAST(l.costo_unitario AS FLOAT)) as costo
    FROM productos p
    LEFT JOIN lotes l ON p.id = l.producto_id
    WHERE l.id IS NOT NULL
    GROUP BY p.id
    ORDER BY p.nombre
"""
)

data2 = cursor.fetchall()
total_ing = 0
for pid, pnom, pcant, pcost in data2:
    if pcant is None:
        pcant = 0
    if pcost is None:
        pcost = 0
    pcant, pcost = float(pcant), float(pcost)
    total_ing += pcant

    ws2.cell(row=row, column=1).value = pid
    ws2.cell(row=row, column=2).value = pnom
    ws2.cell(row=row, column=3).value = pcant
    ws2.cell(row=row, column=4).value = pcost

    for col in range(1, 5):
        cell = ws2.cell(row=row, column=col)
        cell.border = border
        if col in [3, 4]:
            cell.number_format = "#,##0.00"

    row += 1

# Total
ws2.cell(row=row, column=1).value = "TOTAL"
ws2.cell(row=row, column=1).font = total_font
ws2.cell(row=row, column=1).fill = total_fill
ws2.cell(row=row, column=2).fill = total_fill
ws2.cell(row=row, column=3).value = total_ing
ws2.cell(row=row, column=3).font = total_font
ws2.cell(row=row, column=3).fill = total_fill
ws2.cell(row=row, column=3).number_format = "#,##0.00"
ws2.cell(row=row, column=4).fill = total_fill

for col in range(1, 5):
    ws2.cell(row=row, column=col).border = border

auto_adjust_columns(ws2)
wb2.save("REPORTE_2_OC_FACTURA_INGRESADAS.xlsx")
print("  OK - REPORTE_2_OC_FACTURA_INGRESADAS.xlsx")

# ============================================================================
# REPORTE 3: REQUISICIONES DESCONTADAS
# ============================================================================
print("Generando REPORTE 3: Requisiciones...")

wb3 = Workbook()
ws3 = wb3.active
ws3.title = "Requisiciones"

# Título
ws3["A1"] = "REQUISICIONES ENTREGADAS - PRODUCTOS DESCONTADOS DEL STOCK"
ws3["A1"].font = title_font
ws3["A1"].fill = title_fill
ws3.merge_cells("A1:C1")
ws3["A1"].alignment = Alignment(horizontal="center", vertical="center")
ws3.row_dimensions[1].height = 25

# Fecha
ws3["A2"] = f"Fecha de reporte: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}"
ws3["A2"].font = Font(italic=True, size=10)
ws3.row_dimensions[2].height = 15

# Contar requisiciones
cursor.execute(
    """
    SELECT COUNT(DISTINCT id) FROM requisiciones
    WHERE estado IN ('Entregada', 'ENTREGADA', 'Completada', 'COMPLETADA')
"""
)
total_req = cursor.fetchone()[0]

row = 4
ws3[f"A{row}"] = f"Total requisiciones entregadas: {total_req}"
ws3[f"A{row}"].font = Font(bold=True)
row += 2

# Encabezados
headers3 = ["ID", "PRODUCTO", "CANTIDAD DESCONTADA", "# REQUISICIONES"]
for col, header in enumerate(headers3, 1):
    cell = ws3.cell(row=row, column=col)
    cell.value = header
    cell.font = header_font
    cell.fill = header_fill
    cell.border = border
    cell.alignment = Alignment(horizontal="center", vertical="center")

row += 1

# Datos
cursor.execute(
    """
    SELECT p.id, p.nombre,
           SUM(CAST(rd.cantidad_solicitada AS FLOAT)) as total
    FROM productos p
    LEFT JOIN requisiciones_detalle rd ON p.id = rd.producto_id
    LEFT JOIN requisiciones r ON rd.requisicion_id = r.id
    WHERE r.estado IN ('Entregada', 'ENTREGADA', 'Completada', 'COMPLETADA')
    GROUP BY p.id
    ORDER BY total DESC, p.nombre
"""
)

data3 = cursor.fetchall()
total_desc = 0
for pid, pnom, pcant in data3:
    if pcant is None:
        pcant = 0
    pcant = float(pcant)
    total_desc += pcant

    cursor.execute(
        """
        SELECT COUNT(DISTINCT r.id)
        FROM requisiciones r
        JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
        WHERE rd.producto_id = ? AND r.estado IN ('Entregada', 'ENTREGADA', 'Completada', 'COMPLETADA')
    """,
        (pid,),
    )
    req_count = cursor.fetchone()[0]

    ws3.cell(row=row, column=1).value = pid
    ws3.cell(row=row, column=2).value = pnom
    ws3.cell(row=row, column=3).value = pcant
    ws3.cell(row=row, column=4).value = req_count

    for col in range(1, 5):
        cell = ws3.cell(row=row, column=col)
        cell.border = border
        if col == 3:
            cell.number_format = "#,##0.00"

    row += 1

# Total
ws3.cell(row=row, column=1).value = "TOTAL"
ws3.cell(row=row, column=1).font = total_font
ws3.cell(row=row, column=1).fill = total_fill
ws3.cell(row=row, column=2).fill = total_fill
ws3.cell(row=row, column=3).value = total_desc
ws3.cell(row=row, column=3).font = total_font
ws3.cell(row=row, column=3).fill = total_fill
ws3.cell(row=row, column=3).number_format = "#,##0.00"
ws3.cell(row=row, column=4).fill = total_fill

for col in range(1, 5):
    ws3.cell(row=row, column=col).border = border

auto_adjust_columns(ws3)
wb3.save("REPORTE_3_REQUISICIONES_ENTREGADAS.xlsx")
print("  OK - REPORTE_3_REQUISICIONES_ENTREGADAS.xlsx")

# ============================================================================
# REPORTE BONUS: BALANCE GENERAL
# ============================================================================
print("Generando REPORTE BONUS: Balance General...")

wb4 = Workbook()
ws4 = wb4.active
ws4.title = "Balance"

# Título
ws4["A1"] = "BALANCE GENERAL - CONSOLIDADO POR PRODUCTO"
ws4["A1"].font = title_font
ws4["A1"].fill = title_fill
ws4.merge_cells("A1:E1")
ws4["A1"].alignment = Alignment(horizontal="center", vertical="center")
ws4.row_dimensions[1].height = 25

# Fecha
ws4["A2"] = f"Fecha de reporte: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}"
ws4["A2"].font = Font(italic=True, size=10)
ws4.row_dimensions[2].height = 15

row = 4

# Encabezados
headers4 = ["ID", "PRODUCTO", "INICIAL", "ENTREGADO", "DISPONIBLE"]
for col, header in enumerate(headers4, 1):
    cell = ws4.cell(row=row, column=col)
    cell.value = header
    cell.font = header_font
    cell.fill = header_fill
    cell.border = border
    cell.alignment = Alignment(horizontal="center", vertical="center")

row += 1

# Obtener todos los productos
cursor.execute("SELECT id, nombre FROM productos ORDER BY nombre")
productos = cursor.fetchall()

total_bal_ini = 0
total_bal_ent = 0
total_bal_disp = 0

for pid, pnom in productos:
    cursor.execute(
        """
        SELECT SUM(CAST(l.cantidad_inicial AS FLOAT))
        FROM lotes l WHERE l.producto_id = ?
    """,
        (pid,),
    )
    ini = cursor.fetchone()[0]
    if ini is None:
        ini = 0
    ini = float(ini)

    cursor.execute(
        """
        SELECT SUM(CAST(rd.cantidad_solicitada AS FLOAT))
        FROM requisiciones_detalle rd
        JOIN requisiciones r ON rd.requisicion_id = r.id
        WHERE rd.producto_id = ? AND r.estado IN ('Entregada', 'ENTREGADA', 'Completada', 'COMPLETADA')
    """,
        (pid,),
    )
    ent = cursor.fetchone()[0]
    if ent is None:
        ent = 0
    ent = float(ent)

    disp = ini - ent

    total_bal_ini += ini
    total_bal_ent += ent
    total_bal_disp += disp

    ws4.cell(row=row, column=1).value = pid
    ws4.cell(row=row, column=2).value = pnom
    ws4.cell(row=row, column=3).value = ini
    ws4.cell(row=row, column=4).value = ent
    ws4.cell(row=row, column=5).value = disp

    # Color para disponible negativo
    if disp < 0:
        ws4.cell(row=row, column=5).fill = PatternFill(
            start_color="FF0000", end_color="FF0000", fill_type="solid"
        )
        ws4.cell(row=row, column=5).font = Font(color="FFFFFF", bold=True)

    for col in range(1, 6):
        cell = ws4.cell(row=row, column=col)
        cell.border = border
        if col in [3, 4, 5]:
            cell.number_format = "#,##0.00"

    row += 1

# Total
ws4.cell(row=row, column=1).value = "TOTAL"
ws4.cell(row=row, column=1).font = total_font
ws4.cell(row=row, column=1).fill = total_fill
ws4.cell(row=row, column=2).fill = total_fill
ws4.cell(row=row, column=3).value = total_bal_ini
ws4.cell(row=row, column=3).font = total_font
ws4.cell(row=row, column=3).fill = total_fill
ws4.cell(row=row, column=3).number_format = "#,##0.00"
ws4.cell(row=row, column=4).value = total_bal_ent
ws4.cell(row=row, column=4).font = total_font
ws4.cell(row=row, column=4).fill = total_fill
ws4.cell(row=row, column=4).number_format = "#,##0.00"
ws4.cell(row=row, column=5).value = total_bal_disp
ws4.cell(row=row, column=5).font = total_font
ws4.cell(row=row, column=5).fill = total_fill
ws4.cell(row=row, column=5).number_format = "#,##0.00"

for col in range(1, 6):
    ws4.cell(row=row, column=col).border = border

# Validación
row += 2
balance = total_bal_ini - total_bal_ent - total_bal_disp
ws4[f"A{row}"] = "VALIDACION:"
ws4[f"A{row}"].font = Font(bold=True, size=11)
row += 1
ws4[f"A{row}"] = f"Inicial = Entregado + Disponible"
row += 1
ws4[f"A{row}"] = f"{total_bal_ini:.2f} = {total_bal_ent:.2f} + {total_bal_disp:.2f}"
row += 1
ws4[f"A{row}"] = f"Balance: {balance:.2f}"
if abs(balance) < 0.01:
    ws4[f"A{row}"].font = Font(bold=True, color="008000", size=11)  # Verde
    ws4[f"A{row}"].value = f"Balance: {balance:.2f} - CORRECTO"
else:
    ws4[f"A{row}"].font = Font(bold=True, color="FF0000", size=11)  # Rojo
    ws4[f"A{row}"].value = f"Balance: {balance:.2f} - DISCREPANCIA"

auto_adjust_columns(ws4)
wb4.save("REPORTE_4_BALANCE_GENERAL.xlsx")
print("  OK - REPORTE_4_BALANCE_GENERAL.xlsx")

conn.close()

print("\n" + "=" * 80)
print("RESUMEN DE ARCHIVOS GENERADOS:")
print("=" * 80)
print("  1. REPORTE_1_INVENTARIO_INICIAL.xlsx")
print("  2. REPORTE_2_OC_FACTURA_INGRESADAS.xlsx")
print("  3. REPORTE_3_REQUISICIONES_ENTREGADAS.xlsx")
print("  4. REPORTE_4_BALANCE_GENERAL.xlsx (BONUS)")
print("\nTodos los archivos estan listos para descargar.")
