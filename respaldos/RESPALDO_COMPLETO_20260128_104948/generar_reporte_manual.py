import sqlite3
import csv
from datetime import datetime

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

# Obtener todas las requisiciones con datos del solicitante
cursor.execute(
    """
SELECT r.id, r.numero, r.fecha_solicitud, u.nombre
FROM requisiciones r
LEFT JOIN usuarios u ON r.solicitante_id = u.id
ORDER BY r.id
"""
)

requisiciones = cursor.fetchall()

# Crear reporte CSV
filename = (
    f'REPORTE_AUDITORIA_REQUISICIONES_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
)

with open(filename, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f, delimiter=",", quotechar='"')

    # Encabezado
    writer.writerow(
        ["ID", "Número de Requisición", "Fecha de Solicitud", "Nombre del Solicitante"]
    )

    # Datos
    for id_req, numero, fecha, solicitante in requisiciones:
        fecha_fmt = fecha.split()[0] if fecha else ""
        writer.writerow([id_req, numero, fecha_fmt, solicitante or ""])

print(f"✅ Reporte generado: {filename}")
print(f"✅ Total de requisiciones: {len(requisiciones)}")
print("\n📋 VISTA PREVIA (primeras 15 filas):")
print("-" * 120)
print(f"{'ID':<5} | {'Número':<26} | {'Fecha':<12} | {'Solicitante':<70}")
print("-" * 120)

for id_req, numero, fecha, solicitante in requisiciones[:15]:
    fecha_fmt = fecha.split()[0] if fecha else ""
    sol_fmt = (solicitante or "")[:70]
    print(f"{id_req:<5} | {numero:<26} | {fecha_fmt:<12} | {sol_fmt:<70}")

print(f"\n... ({len(requisiciones) - 15} más)\n")

print("=" * 120)
print("INSTRUCCIONES:")
print("=" * 120)
print(
    """
1. ✅ El reporte CSV está guardado en la carpeta del proyecto
2. 📝 ABRE el archivo con Excel y revisa las columnas:
   - ID: Identificador interno (NO cambiar)
   - Número de Requisición: REQ-DDMMAA-NNN (verificar corrección)
   - Fecha de Solicitud: YYYY-MM-DD (verificar si es correcta)
   - Nombre del Solicitante: Verificar si el nombre es correcto
3. ✏️ CORRIGE manualmente lo que esté mal en el Excel
4. 💾 GUARDA el archivo con los cambios
5. 📤 Dime cuando esté listo y aplicaré los cambios a la BD

"""
)

cursor.close()
conn.close()
