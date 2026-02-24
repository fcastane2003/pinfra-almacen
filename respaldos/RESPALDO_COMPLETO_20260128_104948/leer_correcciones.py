import openpyxl
import sqlite3
from pathlib import Path

# Ruta del archivo
archivo_excel = r"C:\Users\francisco.castaneda\almacen-pinfra\Archivos Compartidos\REQUISICIONES_CORRECTAS.xlsx"

print("=" * 120)
print("LECTURA DEL ARCHIVO DE CORRECCIONES")
print("=" * 120)

try:
    # Leer Excel
    wb = openpyxl.load_workbook(archivo_excel)
    ws = wb.active

    print(f"\n✅ Archivo abierto: {Path(archivo_excel).name}")
    print(f"✅ Hoja activa: {ws.title}")
    print(f"✅ Total de filas: {ws.max_row}")

    # Leer encabezados
    encabezados = []
    for cell in ws[1]:
        encabezados.append(cell.value)

    print(f"\n📋 ENCABEZADOS DETECTADOS:")
    print("-" * 120)
    for i, enc in enumerate(encabezados, 1):
        print(f"  {i}. {enc}")

    # Leer datos
    print(f"\n📊 DATOS A PROCESAR:")
    print("-" * 120)

    cambios = []

    for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        id_req = row[0]

        # Extraer valores
        num_actual = row[1]
        num_correcto = row[2]

        fecha_actual = row[3]
        fecha_correcto = row[4]

        nombre_actual = row[5]
        nombre_correcto = row[6]

        # Crear diccionario de cambios
        cambio = {
            "id": id_req,
            "numero_correcto": num_correcto,
            "fecha_correcto": fecha_correcto,
            "nombre_correcto": nombre_correcto,
        }
        cambios.append(cambio)

        # Mostrar primeras 10 filas como preview
        if row_idx <= 12:
            print(f"\n🔍 ID {id_req}:")
            if num_actual != num_correcto:
                print(f"   Número: {num_actual} → {num_correcto}")
            if str(fecha_actual) != str(fecha_correcto):
                print(f"   Fecha: {fecha_actual} → {fecha_correcto}")
            if nombre_actual != nombre_correcto:
                print(f"   Solicitante: {nombre_actual} → {nombre_correcto}")

    print(f"\n\n... ({len(cambios) - 10} registros más)\n")

    # Guardar para siguiente paso
    import json

    with open("cambios_a_aplicar.json", "w", encoding="utf-8") as f:
        json.dump(cambios, f, ensure_ascii=False, indent=2)

    print("=" * 120)
    print(f"✅ Total de registros a procesar: {len(cambios)}")
    print("=" * 120)

except FileNotFoundError:
    print(f"\n❌ ERROR: No se encontró el archivo")
    print(f"   Ruta esperada: {archivo_excel}")
except Exception as e:
    print(f"\n❌ ERROR: {str(e)}")
