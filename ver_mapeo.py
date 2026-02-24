#!/usr/bin/env python
# -*- coding: utf-8 -*-

import openpyxl

wb = openpyxl.load_workbook("Archivos Compartidos/CORRECCIONES_IDS.xlsx")
ws = wb.active

print("\n=== CORRECCIONES_IDS.xlsx - CONTENIDO ===\n")
print("FILA | COL A (ID_ACTUAL) | COL B (ID_CORRECTO)")
print("-" * 50)

for row in range(2, min(20, ws.max_row + 1)):  # Primeras 18 filas
    id_actual = ws[f"A{row}"].value
    id_correcto = ws[f"B{row}"].value
    if id_actual and id_correcto:
        print(f"{row:3d} | {id_actual:17} | {id_correcto:18}")

print("...")
print(f"\nÚltimas 5 filas (desde fila {ws.max_row - 4}):")
print("-" * 50)

for row in range(max(2, ws.max_row - 4), ws.max_row + 1):
    id_actual = ws[f"A{row}"].value
    id_correcto = ws[f"B{row}"].value
    if id_actual and id_correcto:
        print(f"{row:3d} | {id_actual:17} | {id_correcto:18}")

print(f"\nTotal de filas: {ws.max_row}")
