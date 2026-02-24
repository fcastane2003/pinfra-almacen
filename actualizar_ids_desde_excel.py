import openpyxl
import sqlite3

# Leer Excel
wb = openpyxl.load_workbook("Archivos Compartidos/REQUISICIONES_CORRECTAS.xlsx")
ws = wb.active

# Crear mapeo: numero_requisicion → id_correcto
mapeo_ids = {}
for row in range(2, 131):
    numero = ws[f"D{row}"].value
    id_correcto = ws[f"B{row}"].value
    if numero and id_correcto:
        mapeo_ids[numero] = id_correcto

print(f"[OK] Mapeo cargado: {len(mapeo_ids)} registros")
print()

# Conectar a BD
conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

# Paso 1: Usar IDs negativos temporales para evitar conflictos
print("PASO 1: Asignar IDs temporales negativos...")
print("-" * 60)

for numero, id_correcto in mapeo_ids.items():
    try:
        temp_id = -id_correcto
        cursor.execute(
            "UPDATE requisiciones SET id = ? WHERE numero = ?", (temp_id, numero)
        )
    except Exception as e:
        print(f"Error en paso 1 ({numero}): {e}")

conn.commit()
print("[OK] IDs temporales asignados")
print()

# Paso 2: Cambiar de temporales a definitivos
print("PASO 2: Asignar IDs definitivos...")
print("-" * 60)

cambios = 0
for numero, id_correcto in mapeo_ids.items():
    try:
        temp_id = -id_correcto
        cursor.execute(
            "UPDATE requisiciones SET id = ? WHERE id = ?", (id_correcto, temp_id)
        )
        cambios += 1
    except Exception as e:
        print(f"Error en paso 2 ({numero}): {e}")

conn.commit()

# Verificación final
print()
print("VERIFICACIÓN FINAL:")
print("-" * 60)

cursor.execute("SELECT COUNT(*) FROM requisiciones WHERE id < 0")
negativos = cursor.fetchone()[0]
if negativos > 0:
    print(f"[!] ADVERTENCIA: Aún hay {negativos} IDs negativos")
else:
    print("[OK] Todos los IDs son positivos")

print()
print("PRIMEROS 5 (ASC):")
cursor.execute("SELECT id, numero FROM requisiciones ORDER BY id ASC LIMIT 5")
for row in cursor.fetchall():
    print(f"  ID {row[0]:3d} → {row[1]}")

print()
print("ÚLTIMOS 5 (DESC):")
cursor.execute("SELECT id, numero FROM requisiciones ORDER BY id DESC LIMIT 5")
for row in cursor.fetchall():
    print(f"  ID {row[0]:3d} → {row[1]}")

conn.close()

print()
print("=" * 60)
print(f"[OK] Actualización completada: {cambios} registros")
