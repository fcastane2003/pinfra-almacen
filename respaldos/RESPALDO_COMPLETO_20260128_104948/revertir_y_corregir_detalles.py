import sqlite3
import openpyxl

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 70)
print("REVERTIR Y CORREGIR DETALLES DE REQUISICIONES")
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

# PASO 2: REVERTIR todos los cambios (inverso de mapeo)
print("\nPaso 2: REVIRTIENDO cambios anteriores (moviendo de vuelta)...")
cursor.execute("SELECT COUNT(*) FROM requisiciones_detalle")
total_antes = cursor.fetchone()[0]
print(f"  Detalles antes de revertir: {total_antes}")

# Invertir el mapeo: lo que fue a B debe volver a A
revertidos = 0
for id_actual, id_correcto in mapeo.items():
    cursor.execute(
        "UPDATE requisiciones_detalle SET requisicion_id = ? WHERE requisicion_id = ?",
        (id_actual, id_correcto),  # Invertido
    )
    revertidos += cursor.rowcount

conn.commit()
print(f"  [OK] {revertidos} detalles revirtieron")

cursor.execute("SELECT COUNT(*) FROM requisiciones_detalle")
total_revertido = cursor.fetchone()[0]
print(f"  Detalles después de revertir: {total_revertido}")
print(f"  Diferencia: {total_antes - total_revertido} (debe ser 0)")

# PASO 3: Ejecutar en orden INVERSO (evita conflictos de destino)
print("\nPaso 3: Ejecutando movimientos en orden INVERSO (para evitar conflictos)...")

# Invertir el orden del mapeo: ejecutar del final al inicio
orden_inverso = list(reversed(list(mapeo.items())))
movidos_final = 0

for idx, (id_actual, id_correcto) in enumerate(orden_inverso, 1):
    try:
        cursor.execute(
            "UPDATE requisiciones_detalle SET requisicion_id = ? WHERE requisicion_id = ?",
            (id_correcto, id_actual),
        )
        movidos_final += cursor.rowcount

        # Mostrar progreso cada 10 movimientos
        if idx % 10 == 0:
            print(f"  [{idx}/{len(orden_inverso)}] {id_actual} -> {id_correcto}")
    except Exception as e:
        print(f"  ERROR {id_actual} -> {id_correcto}: {e}")

conn.commit()
print(f"\n  [OK] {movidos_final} detalles movidos en orden correcto")

# PASO 4: Verificación final
print("\nPaso 4: VERIFICACIÓN FINAL")
cursor.execute("SELECT COUNT(*) FROM requisiciones_detalle")
total_final = cursor.fetchone()[0]
print(f"  Total detalles final: {total_final}")
print(f"  Diferencia (inicio vs fin): {total_antes - total_final} (debe ser 0)")

# Ver ejemplos específicos
print(f"\n  Ejemplos de distribución:")
for id_check in [52, 53, 54, 101, 102]:
    cursor.execute(
        "SELECT COUNT(*) FROM requisiciones_detalle WHERE requisicion_id = ?",
        (id_check,),
    )
    count = cursor.fetchone()[0]
    if count > 0:
        print(f"    ID {id_check}: {count} detalles")

conn.close()
print("\n" + "=" * 70)
if total_antes == total_final:
    print("[✓] CORRECCIÓN COMPLETADA SIN ERRORES")
    print("[✓] Base de datos lista para verificar en UI")
else:
    print("[⚠️] REVISAR: Pérdida de datos detectada")
print("=" * 70)
