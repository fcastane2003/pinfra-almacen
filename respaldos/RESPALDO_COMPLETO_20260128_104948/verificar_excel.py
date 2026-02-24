from openpyxl import load_workbook

# Cargar el Excel generado
archivo = "REPORTE_VALIDACION_104_PRODUCTOS.xlsx"
wb = load_workbook(archivo)
ws = wb.active

print("\n" + "=" * 80)
print("VALIDACIÓN: Comparación de Inventario Inicial vs Inventario Recibido")
print("=" * 80 + "\n")
print(
    f"{'SKU':<12} {'Nombre':<40} {'Inv.Inicial':>12} {'Inv.Recib.':>12} {'Estado':>10}"
)
print("-" * 90)

# Leer primeras 10 filas de datos (saltando encabezado)
for row_idx in range(2, 12):  # Filas 2-11
    sku = ws.cell(row=row_idx, column=1).value
    nombre = ws.cell(row=row_idx, column=2).value
    inventario_inicial = ws.cell(row=row_idx, column=3).value
    inventario_recibido = ws.cell(row=row_idx, column=4).value

    if sku:
        status = "✅ OK" if inventario_inicial != inventario_recibido else "❌ IGUAL"
        print(
            f"{str(sku):<12} {str(nombre)[:38]:<40} {str(inventario_inicial):>12} {str(inventario_recibido):>12} {status:>10}"
        )

print("\n" + "=" * 80)
print("Resumen: Verificando si Inventario Inicial y Recibido son diferentes...")
print("=" * 80)
