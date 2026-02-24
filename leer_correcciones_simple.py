import openpyxl
import json
from pathlib import Path

# Ruta del archivo Excel
excel_path = Path("Archivos Compartidos/REQUISICIONES_CORRECTAS.xlsx")

# Verificar que el archivo existe
if not excel_path.exists():
    print(f"❌ Error: No se encontró el archivo en {excel_path}")
    exit(1)

print(f"✓ Abriendo archivo: {excel_path}")

# Cargar el workbook
wb = openpyxl.load_workbook(excel_path, data_only=True)
ws = wb.active

# Obtener encabezados
headers = []
for col_idx in range(1, ws.max_column + 1):
    header = ws.cell(1, col_idx).value
    headers.append(header)

print(f"\n📋 Encabezados encontrados ({len(headers)} columnas):")
for idx, header in enumerate(headers, 1):
    print(f"   {idx}: {header}")

# Extraer cambios
cambios = []
preview_count = 0

print("\n📝 Preview de los primeros 10 cambios a aplicar:")
print("-" * 100)

for row_idx in range(2, ws.max_row + 1):
    row_data = {}
    for col_idx in range(1, ws.max_column + 1):
        cell_value = ws.cell(row_idx, col_idx).value
        col_header = headers[col_idx - 1]
        row_data[col_header] = cell_value

    cambios.append(row_data)

    # Mostrar preview de los primeros 10
    if preview_count < 10:
        id_val = row_data.get("ID")
        numero_correcto = row_data.get("Número de Requisición CORRECTO")
        fecha_correcta = row_data.get("Fecha de Solicitud CORRECTO")
        nombre_correcto = row_data.get("Nombre del Solicitante CORRECTO")

        print(f"\nID {id_val}:")
        print(f"  • Número: {numero_correcto}")
        print(f"  • Fecha:  {fecha_correcta}")
        print(f"  • Solicitante: {nombre_correcto}")
        preview_count += 1

print("-" * 100)
print(f"\n✓ Total de registros a procesar: {len(cambios)}")

# Preparar datos para JSON (convertir datetime a string)
cambios_para_json = []
for cambio in cambios:
    cambio_limpio = {}
    for key, value in cambio.items():
        if value is None:
            cambio_limpio[key] = None
        elif hasattr(value, "isoformat"):  # Es un datetime
            cambio_limpio[key] = value.isoformat()
        else:
            cambio_limpio[key] = (
                str(value) if not isinstance(value, (str, int, float, bool)) else value
            )
    cambios_para_json.append(cambio_limpio)

# Guardar en JSON
output_file = "cambios_a_aplicar.json"
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(cambios_para_json, f, indent=2, ensure_ascii=False)

print(f"✓ Datos guardados en: {output_file}")
print(
    "\n⚠️  VERIFICA que los datos arriba sean correctos antes de proceder con la aplicación"
)
