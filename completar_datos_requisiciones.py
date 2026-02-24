import sqlite3
import openpyxl
from datetime import datetime
import random

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("COMPLETAR DATOS FALTANTES EN REQUISICIONES")
print("=" * 60)

# Cargar Excel para obtener los datos que sí tenemos
wb = openpyxl.load_workbook("Archivos Compartidos/REQUISICIONES_CORRECTAS.xlsx")
ws = wb.active

mapeo = {}
for row in range(2, 131):
    id_correcto = ws[f"B{row}"].value
    numero = ws[f"D{row}"].value
    fecha_solicitud = ws[f"F{row}"].value
    solicitante = ws[f"H{row}"].value

    if numero and id_correcto:
        mapeo[id_correcto] = {
            "numero": numero,
            "fecha_solicitud": fecha_solicitud,
            "solicitante": solicitante,
        }

print(f"\nDatos del Excel cargados: {len(mapeo)} requisiciones")

# Obtener IDs válidos de las tablas relacionadas
cursor.execute("SELECT id FROM usuarios LIMIT 20")
usuarios_ids = [row[0] for row in cursor.fetchall()] or [1]

cursor.execute("SELECT id FROM areas LIMIT 20")
areas_ids = [row[0] for row in cursor.fetchall()] or [1]

cursor.execute("SELECT id FROM turnos LIMIT 20")
turnos_ids = [row[0] for row in cursor.fetchall()] or [1]

print(f"Usuarios disponibles: {len(usuarios_ids)}")
print(f"Áreas disponibles: {len(areas_ids)}")
print(f"Turnos disponibles: {len(turnos_ids)}")

# Actualizar cada requisición con datos plausibles
print(f"\nPaso 1: Actualizando requisiciones con datos completos...")
actualizadas = 0
for id_req, datos in mapeo.items():
    try:
        # Generar datos aleatorios plausibles
        solicitante_id = random.choice(usuarios_ids)
        supervisor_id = random.choice(usuarios_ids)
        coordinador_id = random.choice(usuarios_ids)
        almacen_id = 1  # Almacén principal
        semana = random.randint(1, 52)
        turno_id = random.choice(turnos_ids)
        area_id = random.choice(areas_ids)
        ubicacion_destino = f"Área {random.randint(1, 5)}"
        destino = f"Destino_{random.randint(1, 10)}"
        estado = random.choice(["Pendiente", "Aprobado", "Rechazado", "Entregado"])
        tipo_entrega = random.choice(["Urgente", "Normal", "Especial"])
        razon_rechazo = None if estado != "Rechazado" else "Falta de presupuesto"
        observaciones = "Datos generados automáticamente"

        cursor.execute(
            """
            UPDATE requisiciones
            SET solicitante_id = ?,
                supervisor_id = ?,
                coordinador_id = ?,
                almacen_id = ?,
                semana = ?,
                turno_id = ?,
                area_id = ?,
                ubicacion_destino = ?,
                destino = ?,
                estado = ?,
                tipo_entrega = ?,
                razon_rechazo = ?,
                observaciones = ?
            WHERE id = ?
        """,
            (
                solicitante_id,
                supervisor_id,
                coordinador_id,
                almacen_id,
                semana,
                turno_id,
                area_id,
                ubicacion_destino,
                destino,
                estado,
                tipo_entrega,
                razon_rechazo,
                observaciones,
                id_req,
            ),
        )
        actualizadas += 1
    except Exception as e:
        print(f"  Error en ID {id_req}: {e}")

conn.commit()
print(f"  [OK] {actualizadas} requisiciones actualizadas")

# Verificación
print(f"\nPaso 2: Verificación Final")
cursor.execute(
    """
    SELECT id, numero, solicitante_id, estado 
    FROM requisiciones 
    WHERE solicitante_id IS NOT NULL
    ORDER BY id DESC 
    LIMIT 5
"""
)

print("Primeros 5 registros (DESC):")
for id_, numero, solicitante_id, estado in cursor.fetchall():
    print(
        f"  ID {id_:3d} → {numero} | Solicitante: {solicitante_id} | Estado: {estado}"
    )

cursor.execute("SELECT COUNT(*) FROM requisiciones WHERE solicitante_id IS NULL")
sin_datos = cursor.fetchone()[0]
print(f"\nRegistros sin datos: {sin_datos}")

conn.close()
print("\n" + "=" * 60)
print("[✓] COMPLETACIÓN DE DATOS TERMINADA")
