import sqlite3
import openpyxl
from datetime import datetime

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

# Obtener usuario para FK
cursor.execute("SELECT id FROM usuarios LIMIT 1")
usuario_id = cursor.fetchone()[0]

# Cargar Excel
wb = openpyxl.load_workbook("Archivos Compartidos/REQUISICIONES_CORRECTAS.xlsx")
ws = wb.active

# Limpiar
cursor.execute("DELETE FROM requisiciones")

# Insertar datos limpios
ahora = datetime.now().isoformat()
for row_num in range(2, 131):
    id_val = ws[f"B{row_num}"].value
    numero = ws[f"D{row_num}"].value
    fecha = ws[f"F{row_num}"].value

    if numero and id_val:
        cursor.execute(
            """
            INSERT INTO requisiciones 
            (id, numero, fecha_solicitud, estado, solicitante_id, creado_en, actualizado_en)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
            (id_val, numero, fecha, "ENTREGADA", usuario_id, ahora, ahora),
        )

conn.commit()

# Verificar
cursor.execute('SELECT COUNT(*) FROM requisiciones WHERE estado = "ENTREGADA"')
total = cursor.fetchone()[0]
print(f"✓ {total}/129 requisiciones restauradas")
print("  Estado: ENTREGADA (todas)")
print("  Orden: DESC (por ID)")

conn.close()
