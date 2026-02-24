import sqlite3
import openpyxl

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 70)
print("DESHACER ÚLTIMO CAMBIO - VOLVER AL ESTADO ANTERIOR")
print("=" * 70)

# Leer mapeo del Excel
print("\nPaso 1: Leyendo mapeo de correcciones...")
wb = openpyxl.load_workbook("Archivos Compartidos/CORRECCIONES_IDS.xlsx")
ws = wb.active

mapeo = {}
for row in range(2, 150):
    id_actual = ws[f"A{row}"].value
    id_correcto = ws[f"B{row}"].value

    if id_actual and id_correcto:
        mapeo[id_actual] = id_correcto

print(f"  [OK] {len(mapeo)} correcciones cargadas")

# INVERTIR: lo que fue de A→B, ahora va de B→A
print("\nPaso 2: INVIRTIENDO los cambios (moviendo detalles de vuelta)...")
cursor.execute("SELECT COUNT(*) FROM requisiciones_detalle")
total_antes = cursor.fetchone()[0]
print(f"  Detalles antes de invertir: {total_antes}")

invertidos = 0
for id_actual, id_correcto in mapeo.items():
    cursor.execute(
        "UPDATE requisiciones_detalle SET requisicion_id = ? WHERE requisicion_id = ?",
        (id_actual, id_correcto),  # Invertido: de B de vuelta a A
    )
    invertidos += cursor.rowcount

conn.commit()
print(f"  [OK] {invertidos} detalles invertidos")

cursor.execute("SELECT COUNT(*) FROM requisiciones_detalle")
total_despues = cursor.fetchone()[0]
print(f"  Detalles después de invertir: {total_despues}")
print(f"  Diferencia: {total_antes - total_despues} (debe ser 0)")

# Verificación
print("\nPaso 3: VERIFICACIÓN")
cursor.execute("SELECT COUNT(*) FROM requisiciones_detalle WHERE requisicion_id = 52")
detalles_52 = cursor.fetchone()[0]
cursor.execute("SELECT COUNT(*) FROM requisiciones_detalle WHERE requisicion_id = 53")
detalles_53 = cursor.fetchone()[0]
cursor.execute("SELECT COUNT(*) FROM requisiciones_detalle WHERE requisicion_id = 101")
detalles_101 = cursor.fetchone()[0]

print(f"\n  ID 52: {detalles_52} detalles")
print(f"  ID 53: {detalles_53} detalles")
print(f"  ID 101: {detalles_101} detalles")

conn.close()
print("\n" + "=" * 70)
if total_antes == total_despues:
    print("[✓] CAMBIO DESHECHO - VOLVEMOS AL ESTADO ANTERIOR")
    print("[!] AHORA HACEMOS UNO POR UNO CON CONFIRMACIÓN")
else:
    print("[⚠️] REVISAR: Diferencia detectada")
print("=" * 70)
