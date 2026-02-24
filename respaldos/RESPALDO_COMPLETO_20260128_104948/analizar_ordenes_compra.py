import openpyxl
from collections import defaultdict

wb = openpyxl.load_workbook("Ordenes de Compra.xlsx")
ws = wb.active

# Estructura: Diccionario con producto: cantidad_total
productos_oc = defaultdict(int)
oc_actual = None

for row in ws.iter_rows(min_row=1, max_row=500, min_col=1, max_col=3, values_only=True):
    # Detectar nueva OC
    if row[0] and isinstance(row[0], str) and row[0].startswith("OC-"):
        oc_actual = row[0]
        print(f"\n{'='*80}")
        print(f"ORDEN: {oc_actual}")
        print(f"{'='*80}")
        continue

    # Si encontramos datos de producto
    if oc_actual and row[1] and isinstance(row[1], str) and row[1] != "Producto":
        producto = row[1].strip()
        cantidad = row[2] if row[2] else 0

        if cantidad and isinstance(cantidad, (int, float)):
            print(f"{producto}: {cantidad}")
            productos_oc[producto] += cantidad

print(f"\n\n{'='*80}")
print("RESUMEN CONSOLIDADO - CANTIDADES TOTALES POR PRODUCTO (todas las OC)")
print(f"{'='*80}")

# Ordenar alfabéticamente
for producto in sorted(productos_oc.keys()):
    cantidad = productos_oc[producto]
    print(f"{producto}: {cantidad}")

print(f"\n{'='*80}")
print(f"TOTAL DE PRODUCTOS ÚNICOS: {len(productos_oc)}")
print(f"{'='*80}")
