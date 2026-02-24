import openpyxl
import os

ruta = r"Archivos Compartidos\REPORTE_DISCREPANCIAS.xlsx"

if os.path.exists(ruta):
    wb = openpyxl.load_workbook(ruta)
    ws = wb.active

    print(f"=== ESTRUCTURA DEL ARCHIVO EXCEL ===")
    print(f"Encabezados:")
    encabezados = []
    for idx, cell in enumerate(ws[1], 1):
        print(f"  Col {idx}: {cell.value}")
        encabezados.append(cell.value)

    print(f"\n=== TODOS LOS PRODUCTOS ===")
    for row_idx in range(2, ws.max_row + 1):
        row_data = []
        for cell_idx in range(1, len(encabezados) + 1):
            cell = ws.cell(row=row_idx, column=cell_idx)
            row_data.append(cell.value)
        print(f"{row_idx-1}. {row_data}")

    print(f"\n=== RESUMEN ===")
    print(f"Total de productos: {ws.max_row-1}")
else:
    print(f"Archivo NO encontrado: {ruta}")
