import sqlite3
import openpyxl

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("ACTUALIZAR IDS DESDE EXCEL")
print("=" * 60)

# Paso 1: Crear mapping del Excel
print("\nPaso 1: Cargando mapeo del Excel")
wb = openpyxl.load_workbook("Archivos Compartidos/REQUISICIONES_CORRECTAS.xlsx")
ws = wb.active

mapeo = {}  # número -> id_correcto
for row in range(2, 131):
    numero = ws[f"D{row}"].value
    id_correcto = ws[f"B{row}"].value
    if numero and id_correcto:
        mapeo[numero] = id_correcto

print(f"  [OK] {len(mapeo)} registros cargados")

# Paso 2: Crear tabla temporal
print("\nPaso 2: Crear tabla de respaldo")
cursor.execute("DROP TABLE IF EXISTS requisiciones_backup")
cursor.execute("CREATE TABLE requisiciones_backup AS SELECT * FROM requisiciones")
cursor.execute("SELECT COUNT(*) FROM requisiciones_backup")
backup_count = cursor.fetchone()[0]
print(f"  [OK] {backup_count} registros respaldados")

# Paso 3: Borrar requisiciones original
print("\nPaso 3: Limpiar tabla original")
cursor.execute("DELETE FROM requisiciones")
conn.commit()
print("  [OK]")

# Paso 4: Reinsertear con IDs correctos
print("\nPaso 4: Reinsertando con IDs correctos")
columnas = "numero, solicitante_id, supervisor_id, coordinador_id, almacen_id, semana, turno_id, area_id, ubicacion_destino, destino, fecha_solicitud, fecha_aprobacion, fecha_entrega, estado, tipo_entrega, razon_rechazo, observaciones, id, creado_en, actualizado_en"

actualizado = 0
errores = []
for numero, id_correcto in mapeo.items():
    try:
        cursor.execute(
            f"""
            INSERT INTO requisiciones ({columnas})
            SELECT numero, solicitante_id, supervisor_id, coordinador_id, almacen_id, semana, turno_id, area_id, ubicacion_destino, destino, 
                   fecha_solicitud, fecha_aprobacion, fecha_entrega, estado, tipo_entrega, razon_rechazo, observaciones, ?, creado_en, actualizado_en
            FROM requisiciones_backup
            WHERE numero = ?
        """,
            (id_correcto, numero),
        )
        actualizado += 1
    except Exception as e:
        errores.append((numero, str(e)))

conn.commit()
print(f"  [OK] {actualizado} registros insertados")

# Paso 5: Limpiar
print("\nPaso 5: Limpiar tabla temporal")
cursor.execute("DROP TABLE requisiciones_backup")
conn.commit()
print("  [OK]")

# Paso 6: Verificación
print("\nPaso 6: Verificación Final")
cursor.execute("SELECT COUNT(*) FROM requisiciones")
total = cursor.fetchone()[0]
print(f"  Total requisiciones: {total}")
if errores:
    print(f"  Errores: {len(errores)}")
    for numero, error in errores[:3]:
        print(f"    - {numero}: {error}")
else:
    print(f"  Errores: 0")

print("\n  Primeros 3 IDs (ASC):")
cursor.execute("SELECT id, numero FROM requisiciones ORDER BY id ASC LIMIT 3")
for row in cursor.fetchall():
    print(f"    ID {row[0]:3d} → {row[1]}")

print("\n  Últimos 3 IDs (DESC):")
cursor.execute("SELECT id, numero FROM requisiciones ORDER BY id DESC LIMIT 3")
for row in cursor.fetchall():
    print(f"    ID {row[0]:3d} → {row[1]}")

conn.close()
print("\n" + "=" * 60)
if not errores and total == 129:
    print("[OK] ACTUALIZACIÓN COMPLETADA EXITOSAMENTE")
else:
    print("[ERROR] VERIFICAR RESULTADOS ANTES DE CONTINUAR")
