import openpyxl

wb = openpyxl.load_workbook("Archivos Compartidos/REQUISICIONES_CORRECTAS.xlsx")
ws = wb.active

print("INSPECCIÓN DE DATOS EN EXCEL")
print("=" * 80)

# Revisar primeras 3 filas
print("\nPrimera requisición (fila 2):")
for col_letter in ["A", "B", "D", "E", "F", "G", "H", "N", "Q", "U"]:
    cell = ws[f"{col_letter}2"]
    print(f"  Columna {col_letter}: {cell.value}")

print("\nVerificación de columnas para 5 registros:")
columnas_info = [
    ("B", "ID CORRECTO"),
    ("D", "Número"),
    ("E", "Solicitante"),
    ("N", "Fecha"),
    ("Q", "Estado"),
]

for row in [2, 3, 4, 5, 6]:
    print(f"\n  Fila {row}:")
    for col, name in columnas_info:
        val = ws[f"{col}{row}"].value
        print(f"    {name:20s}: {val}")

wb.close()
