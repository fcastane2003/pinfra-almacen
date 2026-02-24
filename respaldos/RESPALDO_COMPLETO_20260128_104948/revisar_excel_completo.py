import openpyxl

wb = openpyxl.load_workbook("Archivos Compartidos/REQUISICIONES_CORRECTAS.xlsx")
ws = wb.active

print("ESTRUCTURA DEL EXCEL - FILA 1 (ENCABEZADOS):")
print("=" * 80)

for col in range(1, 25):
    cell = ws.cell(1, col)
    col_letter = (
        chr(64 + col) if col <= 26 else chr(64 + col // 26) + chr(64 + col % 26)
    )
    print(f"{col_letter:3s}: {cell.value}")

print("\n\nFILA 2 - PRIMEROS DATOS:")
print("=" * 80)
for col in range(1, 25):
    cell = ws.cell(2, col)
    col_letter = (
        chr(64 + col) if col <= 26 else chr(64 + col // 26) + chr(64 + col % 26)
    )
    print(f"{col_letter:3s}: {cell.value}")
