"""
Análisis detallado de estructura del Excel
"""

import openpyxl
import os

ARCHIVO_EXCEL = r"C:\Users\francisco.castaneda\almacen-pinfra\Archivos Compartidos\Inventario_COMPLETO.xlsx"

try:
    # Cargar el libro
    wb = openpyxl.load_workbook(ARCHIVO_EXCEL)

    print("=" * 100)
    print("ANÁLISIS DE ESTRUCTURA DEL ARCHIVO EXCEL")
    print("=" * 100)
    print()

    print(f"Hojas disponibles en el libro: {wb.sheetnames}")
    print()

    # Iterar por cada hoja
    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        print(f"=" * 100)
        print(f"HOJA: {sheet_name}")
        print(f"=" * 100)
        print(f"Filas: {ws.max_row}, Columnas: {ws.max_column}")
        print()

        # Mostrar primeras filas
        print("Primeras 10 filas y sus valores:")
        print("-" * 100)
        for row_idx in range(1, min(11, ws.max_row + 1)):
            row_data = []
            for col_idx in range(1, min(10, ws.max_column + 1)):
                cell = ws.cell(row_idx, col_idx)
                value = cell.value
                if value is None:
                    value = ""
                row_data.append(f"[{str(value)[:20]}]")
            print(f"Fila {row_idx:3d}: {' '.join(row_data)}")

        print()

except Exception as e:
    print(f"Error: {e}")
    import traceback

    traceback.print_exc()
