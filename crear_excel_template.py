from openpyxl import Workbook

wb = Workbook()
ws = wb.active
ws.title = "Correcciones"

# Headers
ws["A1"] = "ID_ACTUAL"
ws["B1"] = "ID_CORRECTO"

# Ancho de columnas
ws.column_dimensions["A"].width = 15
ws.column_dimensions["B"].width = 15

# Dejar 127 filas vacías (para ID 52 hasta 129)
for i in range(2, 130):
    ws[f"A{i}"] = None
    ws[f"B{i}"] = None

wb.save("Archivos Compartidos/CORRECCIONES_IDS.xlsx")
print("✓ Excel template creado")
