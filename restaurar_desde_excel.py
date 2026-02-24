import sqlite3
import openpyxl
from datetime import datetime

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("RESTAURAR REQUISICIONES DESDE EXCEL")
print("=" * 60)

# Cargar el Excel con todos los datos
print("\nPaso 1: Cargando datos del Excel")
wb = openpyxl.load_workbook("Archivos Compartidos/REQUISICIONES_CORRECTAS.xlsx")
ws = wb.active

requisiciones = []
for row in range(2, 131):
    data = {
        "numero": ws[f"D{row}"].value,  # Número CORRECTO
        "id": ws[f"B{row}"].value,  # ID CORRECTO
        "solicitante_id": ws[f"E{row}"].value,
        "supervisor_id": ws[f"F{row}"].value,
        "coordinador_id": ws[f"G{row}"].value,
        "almacen_id": ws[f"H{row}"].value,
        "semana": ws[f"I{row}"].value,
        "turno_id": ws[f"J{row}"].value,
        "area_id": ws[f"K{row}"].value,
        "ubicacion_destino": ws[f"L{row}"].value,
        "destino": ws[f"M{row}"].value,
        "fecha_solicitud": ws[f"N{row}"].value,
        "fecha_aprobacion": ws[f"O{row}"].value,
        "fecha_entrega": ws[f"P{row}"].value,
        "estado": ws[f"Q{row}"].value,
        "tipo_entrega": ws[f"R{row}"].value,
        "razon_rechazo": ws[f"S{row}"].value,
        "observaciones": ws[f"T{row}"].value,
    }
    if data["numero"]:
        requisiciones.append(data)

print(f"  [OK] {len(requisiciones)} requisiciones cargadas del Excel")

# Insertar en BD
print("\nPaso 2: Insertando en base de datos")
ahora = datetime.now().isoformat()
insertados = 0
errores = []

for req in requisiciones:
    try:
        cursor.execute(
            """
            INSERT INTO requisiciones 
            (numero, solicitante_id, supervisor_id, coordinador_id, almacen_id, 
             semana, turno_id, area_id, ubicacion_destino, destino, 
             fecha_solicitud, fecha_aprobacion, fecha_entrega, estado, tipo_entrega, 
             razon_rechazo, observaciones, id, creado_en, actualizado_en)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                req["numero"],
                req["solicitante_id"],
                req["supervisor_id"],
                req["coordinador_id"],
                req["almacen_id"],
                req["semana"],
                req["turno_id"],
                req["area_id"],
                req["ubicacion_destino"],
                req["destino"],
                req["fecha_solicitud"],
                req["fecha_aprobacion"],
                req["fecha_entrega"],
                req["estado"],
                req["tipo_entrega"],
                req["razon_rechazo"],
                req["observaciones"],
                req["id"],
                ahora,
                ahora,
            ),
        )
        insertados += 1
    except Exception as e:
        errores.append((req["numero"], str(e)))

conn.commit()
print(f"  [OK] {insertados} registros insertados")

# Verificación
print("\nPaso 3: Verificación Final")
cursor.execute("SELECT COUNT(*) FROM requisiciones")
total = cursor.fetchone()[0]
print(f"  Total en BD: {total}")
if errores:
    print(f"  Errores: {len(errores)}")
    for numero, error in errores[:3]:
        print(f"    - {numero}: {error}")
else:
    print(f"  Errores: 0")

print("\n  Primeros 3 registros (ID ASC):")
cursor.execute("SELECT id, numero FROM requisiciones ORDER BY id ASC LIMIT 3")
for id_, numero in cursor.fetchall():
    print(f"    ID {id_:3d} → {numero}")

print("\n  Últimos 3 registros (ID DESC):")
cursor.execute("SELECT id, numero FROM requisiciones ORDER BY id DESC LIMIT 3")
for id_, numero in cursor.fetchall():
    print(f"    ID {id_:3d} → {numero}")

conn.close()
print("\n" + "=" * 60)
if not errores and total == 129:
    print("[✓] RESTAURACIÓN COMPLETADA EXITOSAMENTE")
    print("    Todas las 129 requisiciones están en la BD con IDs correctos")
else:
    print("[✗] REVISAR ERRORES ANTES DE CONTINUAR")
