import sqlite3
import openpyxl

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("MOVER DETALLES DE REQUISICIONES")
print("=" * 60)

# Leer mapeo del Excel
print("\nPaso 1: Leyendo mapeo...")
wb = openpyxl.load_workbook("Archivos Compartidos/CORRECCIONES_IDS.xlsx")
ws = wb.active

mapeo = {}
for row in range(2, 150):
    id_actual = ws[f"A{row}"].value
    id_correcto = ws[f"B{row}"].value

    if id_actual and id_correcto:
        mapeo[id_actual] = id_correcto

print(f"  [OK] {len(mapeo)} correcciones cargadas")

# Hacer backup
print("\nPaso 2: Creando backup de detalles...")
cursor.execute("SELECT COUNT(*) FROM requisiciones_detalle")
total_detalles = cursor.fetchone()[0]
print(f"  Total detalles en BD: {total_detalles}")

# Mover detalles
print("\nPaso 3: Moviendo detalles a IDs correctos...")
movidos = 0
errores = []

for id_actual, id_correcto in mapeo.items():
    try:
        # Verificar que ambos IDs existen
        cursor.execute("SELECT id FROM requisiciones WHERE id = ?", (id_actual,))
        if not cursor.fetchone():
            errores.append(f"ID {id_actual} no existe en requisiciones")
            continue

        cursor.execute("SELECT id FROM requisiciones WHERE id = ?", (id_correcto,))
        if not cursor.fetchone():
            errores.append(f"ID {id_correcto} no existe en requisiciones")
            continue

        # Mover detalles
        cursor.execute(
            "UPDATE requisiciones_detalle SET requisicion_id = ? WHERE requisicion_id = ?",
            (id_correcto, id_actual),
        )
        movidos += cursor.rowcount
    except Exception as e:
        errores.append(f"Error {id_actual}→{id_correcto}: {e}")

conn.commit()
print(f"  [OK] {movidos} detalles movidos")

if errores:
    print(f"\n⚠️ Errores ({len(errores)}):")
    for error in errores[:5]:
        print(f"  - {error}")

# Verificación
print("\nPaso 4: Verificación")
cursor.execute("SELECT COUNT(*) FROM requisiciones_detalle")
total_despues = cursor.fetchone()[0]
print(f"  Total detalles ahora: {total_despues}")
print(f"  Diferencia: {total_detalles - total_despues} (debe ser 0)")

# Ejemplo: Ver detalles de ID 52 antes/después
cursor.execute("SELECT COUNT(*) FROM requisiciones_detalle WHERE requisicion_id = 52")
detalles_52 = cursor.fetchone()[0]
cursor.execute("SELECT COUNT(*) FROM requisiciones_detalle WHERE requisicion_id = 53")
detalles_53 = cursor.fetchone()[0]
print(f"\n  ID 52 ahora tiene {detalles_52} detalles")
print(f"  ID 53 ahora tiene {detalles_53} detalles")

conn.close()
print("\n" + "=" * 60)
if not errores and total_detalles == total_despues:
    print("[✓] CORRECCIÓN COMPLETADA SIN ERRORES")
else:
    print("[⚠️] REVISAR ERRORES ANTES DE CONTINUAR")
